"""Scenario tests of the pure core (no Home Assistant needed)."""

from __future__ import annotations

from custom_components.advanced_presence.core import Engine, Kind, Person, Setup, Signal, classify
from custom_components.advanced_presence.core.frigate import FrigateTracker
from custom_components.advanced_presence.core.learning import NOISY_HITS
from custom_components.advanced_presence.core.model import ARRIVING, AWAY, HOME, LEAVING, UNKNOWN

HOME_LL = (47.5, 9.0)
AREAS = {"wohnzimmer": "Wohnzimmer", "kueche": "Küche", "eingang": "Eingang", "garten": "Garten"}

ANNA = Person(
    "anna",
    "Anna",
    trackers=("device_tracker.anna_gps", "device_tracker.anna_wifi"),
    rooms=("sensor.anna_area",),
    faces=("Anna",),
    lock_users=("Anna",),
)
BEN = Person("ben", "Ben", trackers=("device_tracker.ben_gps",))
MIA = Person("mia", "Mia")  # child without phone
OMA = Person("oma", "Oma", household=False, trackers=("device_tracker.oma_wifi",))


def setup(persons=(ANNA, BEN), **kw) -> Setup:
    return Setup(
        persons=tuple(persons),
        areas=AREAS,
        outside_areas=frozenset({"garten"}),
        camera_areas={"wohnzimmer_cam": "wohnzimmer", "einfahrt": "garten"},
        home=HOME_LL,
        **kw,
    )


def gps(eid, state, at=0.0, ll=HOME_LL):
    return Signal(eid, Kind.GPS, state, at, attrs={"latitude": ll[0], "longitude": ll[1]})


def sig(eid, kind, state, at=0.0, area=None, **attrs):
    return Signal(eid, kind, state, at, area, attrs)


def run(engine, now, *signals, guest_mode=False):
    return engine.evaluate({s.entity_id: s for s in signals}, now, guest_mode)


def north(m):  # a point m metres north of home
    return (HOME_LL[0] + m / 111_195, HOME_LL[1])


# ------------------------------------------------------------------------------------------ classify
def test_classify_standards():
    assert classify("device_tracker.x", attrs={"source_type": "gps"}) is Kind.GPS
    assert classify("device_tracker.x", attrs={"source_type": "router"}) is Kind.ROUTER
    assert classify("device_tracker.x", attrs={"source_type": "bluetooth_le"}) is Kind.BLE
    assert classify("binary_sensor.x", device_class="motion") is Kind.MOTION
    assert classify("binary_sensor.x", device_class="occupancy") is Kind.PRESENCE
    assert classify("binary_sensor.cam_person_occupancy", device_class="occupancy", platform="frigate") is Kind.CAMERA
    assert classify("binary_sensor.cam_car_occupancy", device_class="occupancy", platform="frigate") is None
    assert classify("binary_sensor.x", device_class="door") is Kind.DOOR
    assert classify("sensor.phone_area", platform="bermuda") is Kind.ROOM
    assert classify("sensor.cam_person_count", platform="frigate") is Kind.CAMERA
    assert classify("sensor.temperature") is None
    assert classify("light.x") is None


# ------------------------------------------------------------------------------------------ persons
def test_room_from_bermuda_sensor_by_area_name():
    e = Engine(setup())
    r = run(e, 100, sig("sensor.anna_area", Kind.ROOM, "Küche"), sig("device_tracker.anna_wifi", Kind.ROUTER, "home"))
    assert r.persons["anna"].state == "kueche"
    assert r.persons["anna"].confidence == "high"
    assert r.areas["kueche"].people == ["anna"]


def test_wifi_home_without_room_is_home():
    e = Engine(setup())
    r = run(e, 100, sig("device_tracker.anna_wifi", Kind.ROUTER, "home"), gps("device_tracker.anna_gps", "home"))
    assert r.persons["anna"].state == HOME


def test_away_with_zone():
    e = Engine(setup())
    r = run(e, 100, gps("device_tracker.ben_gps", "Arbeit", ll=north(5000)))
    assert r.persons["ben"].state == AWAY
    assert r.persons["ben"].zone == "Arbeit"


def test_person_without_sources_is_unknown():
    e = Engine(setup(persons=(ANNA, MIA)))
    r = run(e, 100)
    assert r.persons["mia"].state == UNKNOWN


def test_arriving_by_gps_until_door_opens():
    e = Engine(setup())
    run(e, 0, gps("device_tracker.ben_gps", "not_home", ll=north(3000)))
    r = run(e, 60, gps("device_tracker.ben_gps", "home"))
    assert r.persons["ben"].state == ARRIVING
    door = sig("binary_sensor.haustuer", Kind.DOOR, "on", at=90, area="eingang")
    r = run(e, 95, gps("device_tracker.ben_gps", "home"), door)
    assert r.persons["ben"].state == HOME


def test_arriving_times_out_to_home():
    e = Engine(setup())
    run(e, 0, gps("device_tracker.ben_gps", "not_home", ll=north(3000)))
    run(e, 60, gps("device_tracker.ben_gps", "home"))
    r = run(e, 60 + 601, gps("device_tracker.ben_gps", "home"))
    assert r.persons["ben"].state == HOME
    assert r.persons["ben"].confidence == "low"


def test_approaching_within_radius_is_arriving_and_holds():
    e = Engine(setup())
    run(e, 0, gps("device_tracker.ben_gps", "not_home", ll=north(900)))
    r = run(e, 30, gps("device_tracker.ben_gps", "not_home", ll=north(600)))
    assert r.persons["ben"].state == ARRIVING
    r = run(e, 60, gps("device_tracker.ben_gps", "not_home", ll=north(600)))  # no new fix yet
    assert r.persons["ben"].state == ARRIVING
    r = run(e, 90, gps("device_tracker.ben_gps", "not_home", ll=north(950)))  # turned around
    assert r.persons["ben"].state == AWAY


def test_far_away_moving_closer_is_not_arriving():
    e = Engine(setup())
    run(e, 0, gps("device_tracker.ben_gps", "not_home", ll=north(9000)))
    r = run(e, 30, gps("device_tracker.ben_gps", "not_home", ll=north(5000)))
    assert r.persons["ben"].state == AWAY


def test_leaving_while_wifi_lags():
    e = Engine(setup())
    wifi = sig("device_tracker.anna_wifi", Kind.ROUTER, "home")
    run(e, 0, sig("sensor.anna_area", Kind.ROOM, "Eingang"), wifi, gps("device_tracker.anna_gps", "home"))
    door = sig("binary_sensor.haustuer", Kind.DOOR, "off", at=10, area="eingang")
    r = run(
        e,
        60,
        sig("sensor.anna_area", Kind.ROOM, "unknown"),
        wifi,
        door,
        gps("device_tracker.anna_gps", "not_home", ll=north(400)),
    )
    assert r.persons["anna"].state == LEAVING
    r = run(
        e,
        300,
        sig("sensor.anna_area", Kind.ROOM, "unknown"),
        sig("device_tracker.anna_wifi", Kind.ROUTER, "not_home"),
        door,
        gps("device_tracker.anna_gps", "not_home", ll=north(2000)),
    )
    assert r.persons["anna"].state == AWAY


def test_unlock_with_own_code_is_home():
    e = Engine(setup())
    lock = sig("lock.haustuer", Kind.LOCK, "unlocked", at=95, area="eingang", changed_by="Anna")
    r = run(e, 100, lock)
    assert r.persons["anna"].state == HOME
    assert "lock.haustuer" in r.persons["anna"].sources


def test_face_inside_places_person():
    e = Engine(setup())
    e.frigate.handle(
        {
            "type": "new",
            "after": {
                "id": "1",
                "label": "person",
                "camera": "wohnzimmer_cam",
                "sub_label": ["Anna", 0.93],
                "start_time": 90,
            },
        },
        95,
    )
    r = run(e, 100)
    assert r.persons["anna"].state == "wohnzimmer"


def test_face_outside_is_arriving():
    e = Engine(setup())
    run(e, 0, gps("device_tracker.anna_gps", "not_home", ll=north(3000)))
    e.frigate.handle(
        {
            "type": "new",
            "after": {"id": "1", "label": "person", "camera": "einfahrt", "sub_label": ["Anna", 0.9], "start_time": 90},
        },
        95,
    )
    r = run(e, 100, gps("device_tracker.anna_gps", "not_home", ll=north(3000)))
    assert r.persons["anna"].state == ARRIVING


# ------------------------------------------------------------------------------------------ guests
def test_named_visitor_counts_as_guest():
    e = Engine(setup(persons=(ANNA, OMA)))
    r = run(e, 100, sig("device_tracker.oma_wifi", Kind.ROUTER, "home"))
    assert r.guests.count == 1
    assert r.guests.visitors == ["oma"]


def test_guest_wifi_devices():
    e = Engine(setup())
    r = run(e, 100, sig("sensor.gast_wlan", Kind.GUEST_DEVICES, "3"))
    assert r.guests.count == 3


def test_presence_in_unexplained_rooms():
    e = Engine(setup())
    signals = [
        sig("sensor.anna_area", Kind.ROOM, "Küche"),
        sig("device_tracker.anna_wifi", Kind.ROUTER, "home"),
        gps("device_tracker.ben_gps", "Arbeit", ll=north(5000)),
        sig("binary_sensor.wz_mmwave", Kind.PRESENCE, "on", at=0, area="wohnzimmer"),
        sig("binary_sensor.eingang_mmwave", Kind.PRESENCE, "on", at=0, area="eingang"),
    ]
    r = run(e, 100, *signals)
    assert r.guests.count == 2  # Anna in the kitchen, Ben away – two other rooms occupied


def test_child_without_phone_explains_one_room():
    e = Engine(setup(persons=(ANNA, MIA)))
    r = run(
        e,
        100,
        sig("sensor.anna_area", Kind.ROOM, "Küche"),
        sig("binary_sensor.wz_mmwave", Kind.PRESENCE, "on", at=0, area="wohnzimmer"),
    )
    assert r.guests.count == 0


def test_pir_pulses_do_not_count_guests():
    e = Engine(setup())
    r = run(
        e,
        100,
        sig("device_tracker.anna_wifi", Kind.ROUTER, "home"),
        sig("binary_sensor.wz_pir", Kind.MOTION, "on", at=99, area="wohnzimmer"),
        sig("binary_sensor.k_pir", Kind.MOTION, "on", at=99, area="kueche"),
    )
    assert r.guests.count == 0


def test_inside_camera_counts_more_people_than_household():
    e = Engine(setup())
    r = run(
        e,
        100,
        sig("device_tracker.anna_wifi", Kind.ROUTER, "home"),
        gps("device_tracker.ben_gps", "home"),
        sig("sensor.wohnzimmer_cam_person_count", Kind.CAMERA, "4", area="wohnzimmer"),
    )
    assert r.guests.count == 2


def test_activity_while_everybody_away():
    e = Engine(setup())
    r = run(
        e,
        100,
        gps("device_tracker.anna_gps", "not_home", ll=north(5000)),
        gps("device_tracker.ben_gps", "not_home", ll=north(5000)),
        sig("binary_sensor.wz_pir", Kind.MOTION, "on", at=99, area="wohnzimmer"),
    )
    assert r.guests.count == 1
    assert r.house.state == "occupied"


def test_guest_mode():
    e = Engine(setup())
    assert run(e, 100, guest_mode=True).guests.count == 1


# ------------------------------------------------------------------------------------------ strangers
def test_unknown_person_outside_is_stranger_after_grace():
    e = Engine(setup())
    e.frigate.handle(
        {"type": "new", "after": {"id": "x", "label": "person", "camera": "einfahrt", "start_time": 100}}, 100
    )
    assert run(e, 105).strangers.count == 0  # face recognition still has a chance
    r = run(e, 115)
    assert r.strangers.count == 1
    assert r.strangers.cameras == ["einfahrt"]


def test_known_face_outside_is_not_stranger():
    e = Engine(setup())
    e.frigate.handle(
        {
            "type": "new",
            "after": {
                "id": "x",
                "label": "person",
                "camera": "einfahrt",
                "sub_label": ["Anna", 0.9],
                "start_time": 100,
            },
        },
        100,
    )
    assert run(e, 130).strangers.count == 0


def test_arriving_person_explains_unknown_face():
    e = Engine(setup())
    run(e, 0, gps("device_tracker.ben_gps", "not_home", ll=north(3000)))
    run(e, 60, gps("device_tracker.ben_gps", "home"))
    e.frigate.handle(
        {"type": "new", "after": {"id": "x", "label": "person", "camera": "einfahrt", "start_time": 60}}, 60
    )
    r = run(e, 90, gps("device_tracker.ben_gps", "home"))
    assert r.persons["ben"].state == ARRIVING
    assert r.strangers.count == 0


def test_stranger_from_outside_count_sensor_without_mqtt():
    e = Engine(setup())
    r = run(e, 100, sig("sensor.einfahrt_person_count", Kind.CAMERA, "2", area="garten"))
    assert r.strangers.count == 2


def test_frigate_end_removes_object():
    f = FrigateTracker()
    f.handle({"type": "new", "after": {"id": "x", "label": "person", "camera": "c"}}, 0)
    f.handle({"type": "end", "after": {"id": "x", "label": "person", "camera": "c", "end_time": 5}}, 5)
    assert f.active(6) == []


# ------------------------------------------------------------------------------------------ house
def test_house_empty_only_when_all_away():
    e = Engine(setup(persons=(ANNA, BEN, MIA)))
    away = [
        gps("device_tracker.anna_gps", "not_home", ll=north(5000)),
        gps("device_tracker.ben_gps", "not_home", ll=north(5000)),
    ]
    assert run(e, 100, *away).house.state == UNKNOWN  # Mia cannot be seen
    e = Engine(setup())
    assert run(e, 100, *away).house.state == "empty"


# ------------------------------------------------------------------------------------------ learning
def test_noisy_sensor_is_suggested_and_then_ignored():
    e = Engine(setup())
    away = [
        gps("device_tracker.anna_gps", "not_home", ll=north(5000)),
        gps("device_tracker.ben_gps", "not_home", ll=north(5000)),
    ]
    t = 0.0
    run(e, t, *away)
    t = 2000.0
    for _ in range(NOISY_HITS):
        t += 600
        run(e, t, *away, sig("binary_sensor.katze", Kind.MOTION, "on", at=t, area="kueche"))
        t += 2000
        run(e, t, *away, sig("binary_sensor.katze", Kind.MOTION, "off", at=t - 1900, area="kueche"))
    r = run(e, t + 10, *away)
    assert [(s.kind, s.entity_id) for s in r.suggestions] == [("noisy", "binary_sensor.katze")]


def test_device_belongs_to_person():
    e = Engine(setup())
    phone = "device_tracker.unbekanntes_geraet"
    t = 0.0
    run(e, t, gps("device_tracker.ben_gps", "home"), sig(phone, Kind.ROUTER, "home"))
    for _ in range(6):
        t += 3600
        run(e, t, gps("device_tracker.ben_gps", "not_home", ll=north(5000)), sig(phone, Kind.ROUTER, "not_home"))
        t += 3600
        run(e, t, gps("device_tracker.ben_gps", "home"), sig(phone, Kind.ROUTER, "home"))
        run(e, t + 700, gps("device_tracker.ben_gps", "home"), sig(phone, Kind.ROUTER, "home"))
    sug = [s for s in e.learner.suggestions(e.setup, t) if s.kind == "belongs_to"]
    assert sug and sug[0].entity_id == phone and sug[0].person == "ben"


def test_learning_roundtrip():
    e = Engine(setup())
    e.learner.noise["binary_sensor.x"] = 4
    e.learner.dismiss("stationary", "device_tracker.tv")
    data = e.learner.dump()
    e2 = Engine(setup())
    e2.learner.load(data)
    assert e2.learner.noise == {"binary_sensor.x": 4}
    assert "stationary:device_tracker.tv" in e2.learner.dismissed


def test_ignored_sensor_does_not_keep_house_occupied():
    e = Engine(setup(ignored=frozenset({"binary_sensor.katze"})))
    away = [
        gps("device_tracker.anna_gps", "not_home", ll=north(5000)),
        gps("device_tracker.ben_gps", "not_home", ll=north(5000)),
    ]
    r = run(e, 100, *away, sig("binary_sensor.katze", Kind.MOTION, "on", at=99, area="kueche"))
    assert r.house.state == "empty"
    assert r.guests.count == 0
    assert r.areas["kueche"].occupied  # the room itself still shows the activity
