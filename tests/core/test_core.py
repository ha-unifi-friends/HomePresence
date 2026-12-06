"""Scenario tests of the pure core (no Home Assistant needed)."""

from __future__ import annotations

from custom_components.homepresence.core import Engine, Kind, Person, Setup, Signal, Timings, classify
from custom_components.homepresence.core.frigate import FrigateTracker
from custom_components.homepresence.core.learning import NOISY_HITS, RELIABILITY_EVERY, RELIABILITY_MIN
from custom_components.homepresence.core.model import ARRIVING, AWAY, HOME, LEAVING, UNKNOWN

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
BEN = Person("ben", "Ben", trackers=("device_tracker.ben_gps",), plates=("TG 123 456",))
MIA = Person("mia", "Mia")  # child without phone
MIA_FACE = Person("mia", "Mia", faces=("Mia",))  # child without phone, face known to Frigate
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
    assert r.persons["anna"].home_probability == 99
    assert r.persons["anna"].probability == 79  # at home for sure, the room itself is Bermuda's best guess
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
    assert r.persons["ben"].state == ARRIVING  # door open: on the threshold (arrival grace)
    closed = sig("binary_sensor.haustuer", Kind.DOOR, "off", at=100, area="eingang")
    r = run(e, 101, gps("device_tracker.ben_gps", "home"), closed)
    assert r.persons["ben"].state == HOME


def test_arriving_times_out_to_home():
    e = Engine(setup())
    run(e, 0, gps("device_tracker.ben_gps", "not_home", ll=north(3000)))
    run(e, 60, gps("device_tracker.ben_gps", "home"))
    r = run(e, 60 + 601, gps("device_tracker.ben_gps", "home"))
    assert r.persons["ben"].state == HOME
    assert r.persons["ben"].probability == 89  # GPS alone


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


def test_presence_without_floors_is_explained_by_anyone_located():
    """Without floors the whole house is one zone: Anna located in the kitchen explains presence elsewhere."""
    e = Engine(setup())
    signals = [
        sig("sensor.anna_area", Kind.ROOM, "Küche"),
        sig("device_tracker.anna_wifi", Kind.ROUTER, "home"),
        gps("device_tracker.ben_gps", "Arbeit", ll=north(5000)),
        sig("binary_sensor.wz_mmwave", Kind.PRESENCE, "on", at=0, area="wohnzimmer"),
    ]
    g = run(e, 1000, *signals).guests
    assert (g.count, g.possible) == (0, 0)
    assert any("house" in r and "Anna" in r for r in g.possible_reasons)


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
    assert [(s.kind, s.entity_id) for s in r.suggestions if s.kind == "noisy"] == [("noisy", "binary_sensor.katze")]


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


# ------------------------------------------------------------------------------------------ probability
def test_probability_wifi_and_gps_home():
    e = Engine(setup())
    r = run(e, 100, sig("device_tracker.anna_wifi", Kind.ROUTER, "home"), gps("device_tracker.anna_gps", "home"))
    assert r.persons["anna"].probability == 99
    assert r.persons["anna"].confidence == "high"


def test_probability_away_far():
    e = Engine(setup())
    r = run(e, 100, gps("device_tracker.ben_gps", "not_home", ll=north(20000)))
    assert r.persons["ben"].state == AWAY
    assert r.persons["ben"].probability == 98
    assert r.persons["ben"].home_probability == 2


def test_probability_conflict_is_uncertain():
    e = Engine(setup())
    r = run(
        e,
        100,
        sig("device_tracker.anna_wifi", Kind.ROUTER, "home"),
        gps("device_tracker.anna_gps", "not_home", ll=north(3000)),
    )
    p = r.persons["anna"]
    assert p.state == HOME
    assert 50 <= p.probability <= 70  # Wi-Fi says home, GPS says away
    assert p.confidence == "low"
    assert any("anna_wifi" in x for x in p.evidence)


def test_inaccurate_gps_counts_less():
    e = Engine(setup())
    fix = Signal(
        "device_tracker.ben_gps", Kind.GPS, "home", 0, attrs={"latitude": 47.5, "longitude": 9.0, "gps_accuracy": 400}
    )
    assert run(e, 100, fix).persons["ben"].probability == 75


def test_unknown_person_has_no_probability():
    e = Engine(setup(persons=(ANNA, MIA)))
    p = run(e, 100).persons["mia"]
    assert p.probability is None and p.home_probability is None


# ------------------------------------------------------------------------------------------ frigate
def test_zone_named_like_area_wins_over_camera_area():
    e = Engine(setup())
    e.frigate.handle(
        {
            "type": "new",
            "after": {
                "id": "1",
                "label": "person",
                "camera": "wohnzimmer_cam",
                "current_zones": ["kueche"],
                "sub_label": ["Anna", 0.95],
            },
        },
        95,
    )
    assert run(e, 100).persons["anna"].state == "kueche"


def test_face_score_sets_probability():
    e = Engine(setup())
    e.frigate.handle(
        {
            "type": "new",
            "after": {"id": "1", "label": "person", "camera": "wohnzimmer_cam", "sub_label": ["Anna", 0.9]},
        },
        95,
    )
    p = run(e, 100).persons["anna"]
    assert p.state == "wohnzimmer"
    assert p.probability == 84  # 0.98 at home × 0.95 · 0.9 room


def test_tracked_object_update_face():
    e = Engine(setup())
    e.frigate.handle({"type": "new", "after": {"id": "1", "label": "person", "camera": "wohnzimmer_cam"}}, 90)
    e.frigate.handle_update({"type": "face", "id": "1", "name": "Anna", "score": 0.97, "camera": "wohnzimmer_cam"}, 95)
    assert run(e, 100).persons["anna"].state == "wohnzimmer"


def test_own_car_plate_is_arriving_then_door_is_home():
    e = Engine(setup())
    far = gps("device_tracker.ben_gps", "not_home", ll=north(3000))  # GPS lags behind
    run(e, 0, far)
    e.frigate.handle(
        {
            "type": "new",
            "after": {"id": "c1", "label": "car", "camera": "einfahrt", "recognized_license_plate": "TG123456"},
        },
        100,
    )
    r = run(e, 101, far)
    assert r.persons["ben"].state == ARRIVING
    assert r.persons["ben"].probability == 85
    door = sig("binary_sensor.haustuer", Kind.DOOR, "on", at=130, area="eingang")
    r = run(e, 131, far, door)
    assert r.persons["ben"].state == ARRIVING  # door open, not closed yet (arrival grace)
    r = run(e, 141, far, sig("binary_sensor.haustuer", Kind.DOOR, "off", at=140, area="eingang"))
    assert r.persons["ben"].state == HOME
    r = run(e, 400, far, sig("binary_sensor.haustuer", Kind.DOOR, "off", at=140, area="eingang"))
    assert r.persons["ben"].state == HOME  # entry kept although GPS still says away


def test_lpr_update_with_known_plate_name():
    e = Engine(setup(persons=(Person("ben", "Ben", plates=("Bens Auto",)),)))
    e.frigate.handle_update(
        {"type": "lpr", "id": "c1", "name": "Bens Auto", "plate": "TG123456", "score": 0.9, "camera": "einfahrt"}, 100
    )
    assert run(e, 101).persons["ben"].state == ARRIVING


def test_child_seen_by_face_stays_home_and_fades():
    e = Engine(setup(persons=(ANNA, MIA_FACE)))
    e.frigate.handle(
        {"type": "new", "after": {"id": "1", "label": "person", "camera": "wohnzimmer_cam", "sub_label": ["Mia", 0.9]}},
        0,
    )
    assert run(e, 1).persons["mia"].state == "wohnzimmer"
    e.frigate.handle({"type": "end", "after": {"id": "1", "label": "person", "end_time": 10}}, 10)
    r1 = run(e, 600).persons["mia"]
    r2 = run(e, 5400).persons["mia"]
    assert r1.state == HOME and r2.state == HOME
    assert r1.probability > r2.probability > 50
    assert run(e, 8000).persons["mia"].state == UNKNOWN


def test_frigate_known_face_not_in_household_is_named_guest():
    e = Engine(setup())
    e.frigate.handle(
        {
            "type": "new",
            "after": {"id": "1", "label": "person", "camera": "wohnzimmer_cam", "sub_label": ["Gotti", 0.9]},
        },
        95,
    )
    g = run(e, 100, sig("device_tracker.anna_wifi", Kind.ROUTER, "home")).guests
    assert g.faces == ["Gotti"]
    assert g.count >= 1


def test_stranger_loitering_and_zones():
    e = Engine(setup())
    e.frigate.handle(
        {
            "type": "new",
            "after": {
                "id": "x",
                "label": "person",
                "camera": "einfahrt",
                "current_zones": ["haustuer"],
                "start_time": 100,
            },
        },
        100,
    )
    r = run(e, 160)
    assert r.strangers.zones == ["haustuer"]
    assert r.strangers.longest_s == 60


def test_outside_zone_on_inside_camera():
    e = Engine(setup(outside_zones=frozenset({"strasse"})))
    e.frigate.handle(
        {
            "type": "new",
            "after": {
                "id": "x",
                "label": "person",
                "camera": "wohnzimmer_cam",
                "current_zones": ["strasse"],
                "start_time": 0,
            },
        },
        0,
    )
    assert run(e, 30).strangers.count == 1


def test_zone_counter_without_area_uses_its_name():
    e = Engine(setup())
    r = run(e, 100, sig("sensor.garten_person_count", Kind.CAMERA, "1"))
    assert r.areas["garten"].count == 1
    assert r.strangers.count == 1


# ------------------------------------------------------------------------------------------ reliability
def test_reliability_is_learned_from_facts():
    """A Wi-Fi tracker that often says 'away' while a face proves Anna at home gets a weaker 'away' ratio."""
    e = Engine(setup())
    face = {
        "type": "update",
        "after": {"id": "1", "label": "person", "camera": "wohnzimmer_cam", "sub_label": ["Anna", 0.95]},
    }
    t = 0.0
    for i in range(RELIABILITY_MIN + 2):  # at home, face proves it, Wi-Fi says away every second time
        t += RELIABILITY_EVERY + 1
        e.frigate.handle(face, t)
        run(e, t, sig("device_tracker.anna_wifi", Kind.ROUTER, "home" if i % 2 else "not_home"))
    e.frigate.handle({"type": "end", "after": {"id": "1", "label": "person", "end_time": t}}, t)
    for _ in range(RELIABILITY_MIN + 2):  # away by GPS far away, Wi-Fi says away
        t += RELIABILITY_EVERY + 1
        run(
            e,
            t,
            sig("device_tracker.anna_wifi", Kind.ROUTER, "not_home"),
            gps("device_tracker.anna_gps", "not_home", ll=north(10000)),
        )
    lr_away = e.learner.likelihood("device_tracker.anna_wifi", Kind.ROUTER, False)
    lr_home = e.learner.likelihood("device_tracker.anna_wifi", Kind.ROUTER, True)
    assert lr_away is not None and lr_away > 0.25  # "away" from this Wi-Fi means less than the default
    assert lr_home is not None and lr_home > 5
    data = e.learner.dump()
    e2 = Engine(setup())
    e2.learner.load(data)
    assert e2.learner.likelihood("device_tracker.anna_wifi", Kind.ROUTER, False) == lr_away


# ------------------------------------------------------------------------------------ stale and duplicate trackers
def test_frozen_second_tracker_counts_less():
    """A laptop's Companion-App tracker that froze at a restart must not push the person to 99 %."""
    p = Person("ss30", "SS", trackers=("device_tracker.phone", "device_tracker.macbook"))
    e = Engine(setup(persons=(p,)))
    now = 200_000.0
    phone = Signal(
        "device_tracker.phone", Kind.GPS, "home", 0, attrs={"latitude": 47.5, "longitude": 9.0}, updated=now - 600
    )
    mac = Signal(
        "device_tracker.macbook",
        Kind.GPS,
        "home",
        0,
        attrs={"latitude": 47.5, "longitude": 9.0},
        updated=now - 30 * 3600,
    )
    r = run(e, now, phone, mac).persons["ss30"]
    assert r.state == HOME
    assert r.probability < 93  # alone the phone gives 89 %; the frozen laptop adds only a little
    assert any("macbook" in x and "weight" in x for x in r.evidence)


def test_three_fresh_gps_trackers_are_not_three_witnesses():
    p = Person("x", "X", trackers=("device_tracker.a", "device_tracker.b", "device_tracker.c"))
    e = Engine(setup(persons=(p,)))
    sigs = [
        Signal(f"device_tracker.{n}", Kind.GPS, "home", 0, attrs={"latitude": 47.5, "longitude": 9.0}, updated=99.0)
        for n in "abc"
    ]
    assert run(e, 100, *sigs).persons["x"].probability == 96  # 8 × 8^¼ × 8^¼ ≈ 23; without the rule 8³ = 512 → 99 %


def test_stale_gps_far_away_does_not_decide_against_fresh_phone():
    p = Person("x", "X", trackers=("device_tracker.phone", "device_tracker.old"))
    e = Engine(setup(persons=(p,)))
    now = 200_000.0
    phone = Signal(
        "device_tracker.phone",
        Kind.GPS,
        "not_home",
        0,
        attrs={"latitude": north(8000)[0], "longitude": 9.0},
        updated=now - 60,
    )
    old = Signal(
        "device_tracker.old", Kind.GPS, "home", 0, attrs={"latitude": 47.5, "longitude": 9.0}, updated=now - 40 * 3600
    )
    r = run(e, now, phone, old).persons["x"]
    assert r.state == AWAY


# ------------------------------------------------------------------------------------------ set-up hints
def test_hints_for_missing_area_gps_only_and_stale_tracker():
    p = Person("ss30", "SS", trackers=("device_tracker.phone", "device_tracker.macbook"))
    e = Engine(setup(persons=(p,)))
    now = 200_000.0
    r = run(
        e,
        now,
        Signal("device_tracker.phone", Kind.GPS, "home", 0, updated=now - 60),
        Signal("device_tracker.macbook", Kind.GPS, "home", 0, updated=now - 30 * 3600),
        sig("binary_sensor.bm_kuche_motion", Kind.MOTION, "off", at=0),  # no area
        sig("binary_sensor.bw_stube", Kind.MOTION, "off", at=0, area="wohnzimmer"),
    )
    kinds = {(s.kind, s.entity_id) for s in r.suggestions}
    assert ("no_area", "binary_sensor.bm_kuche_motion") in kinds
    assert ("no_local_tracker", "person.ss30") in kinds
    assert ("stale_tracker", "device_tracker.macbook") in kinds
    assert not any(s.entity_id == "binary_sensor.bw_stube" for s in r.suggestions)
    e.learner.dismiss("no_area", "binary_sensor.bm_kuche_motion")
    r = run(e, now + 1, sig("binary_sensor.bm_kuche_motion", Kind.MOTION, "off", at=0))
    assert not any(s.kind == "no_area" for s in r.suggestions)


# ------------------------------------------------------------------- Bluetooth: Bermuda and scanner room
PHONE_BLE = "device_tracker.phone_ble"
BERMUDA_TRACKER = "device_tracker.phone_bermuda_tracker"


def ble(eid, state="home", source=None, reported=100.0):
    return Signal(
        eid, Kind.BLE, state, 0, attrs={"source": source} if source else {}, updated=reported, reported=reported
    )


def scanner_setup(rooms=()):
    p = Person("ss30", "SS", trackers=(PHONE_BLE,), rooms=rooms)
    return setup(persons=(p,), scanner_areas={"AA:BB:CC:00:00:01": "wohnzimmer", "AA:BB:CC:00:00:02": "garten"})


def test_room_from_fresh_scanner_source():
    e = Engine(scanner_setup())
    r = run(e, 150, ble(PHONE_BLE, source="aa:bb:cc:00:00:01", reported=100))
    p = r.persons["ss30"]
    assert p.state == "wohnzimmer"
    assert p.sources == [f"{PHONE_BLE}@scanner"]
    assert p.probability == round(0.91 * 0.6 * 100)  # Bluetooth alone: 91 % at home × 0.6 for the scanner room


def test_old_scanner_source_gives_no_room():
    e = Engine(scanner_setup())
    p = run(e, 100 + 121, ble(PHONE_BLE, source="AA:BB:CC:00:00:01", reported=100)).persons["ss30"]
    assert p.state == HOME  # a stale scanner is worse than no room


def test_unknown_scanner_gives_no_room():
    e = Engine(scanner_setup())
    assert run(e, 110, ble(PHONE_BLE, source="11:22:33:44:55:66", reported=100)).persons["ss30"].state == HOME


def test_bermuda_room_sensor_wins_over_scanner_source():
    e = Engine(scanner_setup(rooms=("sensor.phone_area",)))
    r = run(
        e,
        110,
        ble(PHONE_BLE, source="AA:BB:CC:00:00:01", reported=100),
        sig("sensor.phone_area", Kind.ROOM, "Küche"),
    )
    assert r.persons["ss30"].state == "kueche"
    e = Engine(scanner_setup(rooms=("sensor.phone_area",)))
    r = run(
        e, 110, ble(PHONE_BLE, source="AA:BB:CC:00:00:01", reported=100), sig("sensor.phone_area", Kind.ROOM, "unknown")
    )
    assert r.persons["ss30"].state == HOME  # Bermuda says "no room" – the scanner source is not used instead


def test_bermuda_tracker_and_private_ble_of_one_phone_are_one_witness():
    p = Person("ss30", "SS", trackers=(PHONE_BLE, BERMUDA_TRACKER))
    e = Engine(setup(persons=(p,)))
    one = run(Engine(setup(persons=(Person("ss30", "SS", trackers=(PHONE_BLE,)),))), 110, ble(PHONE_BLE)).persons[
        "ss30"
    ]
    both = run(e, 110, ble(PHONE_BLE), ble(BERMUDA_TRACKER)).persons["ss30"]
    assert one.probability == 91
    assert both.probability == 95  # 10 × 10^¼ ≈ 18 → 95 % instead of 10 × 10 = 100 → 99 %


def test_linked_bermuda_tracker_is_not_suggested_as_belonging_to_the_person():
    p = Person("ben", "Ben", trackers=("device_tracker.ben_gps",), linked=(BERMUDA_TRACKER,))
    e = Engine(setup(persons=(p,)))
    t = 0.0
    run(e, t, gps("device_tracker.ben_gps", "home"), ble(BERMUDA_TRACKER, reported=t))
    for _ in range(6):
        t += 3600
        run(
            e,
            t,
            gps("device_tracker.ben_gps", "not_home", ll=north(5000)),
            ble(BERMUDA_TRACKER, "not_home", reported=t),
        )
        t += 3600
        run(e, t, gps("device_tracker.ben_gps", "home"), ble(BERMUDA_TRACKER, reported=t))
    assert not [s for s in e.learner.suggestions(e.setup, t) if s.kind == "belongs_to"]


# ------------------------------------------------------------------------------------ guests: sure vs. possible
FLOORS = {"wohnzimmer": "eg", "kueche": "eg", "eingang": "eg", "gaestezimmer": "og", "gang_og": "og", "bureau": "og"}


def floor_setup(persons=(ANNA, BEN)):
    return Setup(
        persons=tuple(persons),
        areas={
            **AREAS,
            "gaestezimmer": "Gästezimmer",
            "gang_og": "Gang OG",
            "bureau": "Bureau",
            "werkstatt": "Werkstatt",
        },
        outside_areas=frozenset({"garten"}),
        home=HOME_LL,
        area_floors=FLOORS,
        floors={"eg": "EG", "og": "OG"},
    )


def test_guest_scenario_bermuda_room_and_mmwave_same_floor():
    """Observed: SS in the office (no scanner), Bermuda says guest room, mmWave in the hall (same floor) on for long."""
    ss = Person("ss30", "SS", trackers=("device_tracker.ss_ble",), rooms=("sensor.ss_area",))
    geisi = Person("geisi", "Geisi", trackers=("device_tracker.geisi_gps",))
    e = Engine(floor_setup(persons=(ss, geisi)))
    g = run(
        e,
        10_000,
        Signal("device_tracker.ss_ble", Kind.BLE, "home", 0, updated=9_990, reported=9_990),
        sig("sensor.ss_area", Kind.ROOM, "Gästezimmer"),
        gps("device_tracker.geisi_gps", "home"),
        sig("binary_sensor.gang_mmwave", Kind.PRESENCE, "on", at=0, area="gang_og"),
    ).guests
    assert (g.count, g.possible) == (0, 0)
    assert any(r.startswith("OG:") and "SS" in r and "no guest" in r for r in g.possible_reasons)


def test_household_downstairs_presence_upstairs_is_only_possible():
    e = Engine(floor_setup(persons=(ANNA,)))
    g = run(
        e,
        10_000,
        sig("sensor.anna_area", Kind.ROOM, "Küche"),
        sig("device_tracker.anna_wifi", Kind.ROUTER, "home"),
        sig("binary_sensor.gang_mmwave", Kind.PRESENCE, "on", at=10_000 - 301, area="gang_og"),
    ).guests
    assert g.count == 0  # not sure – only possible
    assert g.possible == 1
    assert g.estimates["rooms"] == 1


def test_short_presence_upstairs_is_not_possible():
    e = Engine(floor_setup(persons=(ANNA,)))
    g = run(
        e,
        10_000,
        sig("sensor.anna_area", Kind.ROOM, "Küche"),
        sig("device_tracker.anna_wifi", Kind.ROUTER, "home"),
        sig("binary_sensor.gang_mmwave", Kind.PRESENCE, "on", at=10_000 - 120, area="gang_og"),
    ).guests
    assert g.possible == 0


def test_household_member_upstairs_recently_explains_the_floor():
    e = Engine(floor_setup(persons=(ANNA,)))
    run(e, 9_700, sig("sensor.anna_area", Kind.ROOM, "Bureau"), sig("device_tracker.anna_wifi", Kind.ROUTER, "home"))
    g = run(
        e,
        10_000,  # 5 min later Anna has no room any more (no scanner reaches her)
        sig("sensor.anna_area", Kind.ROOM, "unknown"),
        sig("device_tracker.anna_wifi", Kind.ROUTER, "home"),
        sig("binary_sensor.gang_mmwave", Kind.PRESENCE, "on", at=0, area="gang_og"),
    ).guests
    assert g.possible == 0
    assert any("5 min ago" in r for r in g.possible_reasons)


def test_activity_while_everybody_surely_away_with_door():
    e = Engine(floor_setup())
    far = [
        gps("device_tracker.anna_gps", "not_home", ll=north(5000)),
        gps("device_tracker.ben_gps", "not_home", ll=north(5000)),
    ]
    g = run(
        e,
        1000,
        *far,
        sig("binary_sensor.haustuer", Kind.DOOR, "off", at=990, area="eingang"),
        sig("binary_sensor.wz_pir", Kind.MOTION, "on", at=995, area="wohnzimmer"),
    ).guests
    assert g.count >= 1
    assert "activity_while_away" in g.estimates


def test_no_activity_guest_while_somebody_arrives():
    e = Engine(floor_setup())
    run(
        e,
        0,
        gps("device_tracker.ben_gps", "not_home", ll=north(900)),
        gps("device_tracker.anna_gps", "not_home", ll=north(5000)),
    )
    r = run(
        e,
        30,
        gps("device_tracker.ben_gps", "not_home", ll=north(500)),  # Ben is arriving
        gps("device_tracker.anna_gps", "not_home", ll=north(5000)),
        sig("binary_sensor.wz_pir", Kind.MOTION, "on", at=29, area="wohnzimmer"),
    )
    assert r.persons["ben"].state == ARRIVING
    assert r.guests.count == 0


def test_area_without_floor_is_whole_house_zone():
    e = Engine(floor_setup(persons=(ANNA,)))
    g = run(
        e,
        10_000,
        sig("sensor.anna_area", Kind.ROOM, "Küche"),  # EG
        sig("device_tracker.anna_wifi", Kind.ROUTER, "home"),
        sig("binary_sensor.garage_mmwave", Kind.PRESENCE, "on", at=0, area="werkstatt"),  # area without floor
    ).guests
    assert g.possible == 0
    assert any(r.startswith("house:") for r in g.possible_reasons)


# ------------------------------------------------------------------------------------ transparency
def test_area_reason_with_motion_hold():
    e = Engine(setup())
    r = run(e, 1000, sig("binary_sensor.einfahrt_pir", Kind.MOTION, "off", at=880, area="garten"))
    a = r.areas["garten"]
    assert a.occupied
    assert a.reason == "motion 2 min ago: binary_sensor.einfahrt_pir – holds in 3 min"
    assert a.until == 880 + 300


def test_area_reason_when_free_and_with_person():
    e = Engine(setup())
    r = run(
        e,
        2000,
        sig("binary_sensor.k_pir", Kind.MOTION, "off", at=1000, area="kueche"),
        sig("sensor.anna_area", Kind.ROOM, "Wohnzimmer"),
    )
    assert r.areas["kueche"].reason == "free – last motion 17 min ago (binary_sensor.k_pir)"
    assert r.areas["wohnzimmer"].reason == "Anna located here (sensor.anna_area)"
    assert r.areas["wohnzimmer"].until is None


def test_person_reason_names_sources_with_age():
    e = Engine(setup())
    wifi = Signal("device_tracker.anna_wifi", Kind.ROUTER, "home", 0, updated=1000, reported=1940)
    p = run(e, 2000, wifi).persons["anna"]
    assert p.reason == "at home: device_tracker.anna_wifi (60 s ago)"
    assert p.evidence == ["device_tracker.anna_wifi: home ×20 (60 s ago)"]


# ------------------------------------------------------------------------------------------ UniFi Protect
def iso_at(ts: float) -> str:
    from datetime import UTC, datetime  # noqa: PLC0415

    return datetime.fromtimestamp(ts, UTC).isoformat()


def test_classify_unifi_protect():
    p = "unifiprotect"
    assert classify("binary_sensor.cam_person_erkannt", platform=p, key="person_detected") is Kind.CAMERA
    assert classify("binary_sensor.cam_vehicle_detected", platform=p, key="vehicle_detected") is None
    assert classify("binary_sensor.cam_doorbell", device_class="occupancy", platform=p, key="doorbell") is None
    assert classify("binary_sensor.cam_motion", device_class="motion", platform=p) is Kind.MOTION
    assert classify("event.cam_fahrzeug", platform=p, key="vehicle") is Kind.PLATE
    assert classify("event.cam_doorbell", platform=p, key="doorbell") is None
    assert classify("event.x_vehicle", platform="other", key="vehicle") is None


def protect_person(state, at, area="eingang"):
    return sig("binary_sensor.cam_person_detected", Kind.CAMERA, state, at=at, area=area)


def test_protect_person_detected_holds_the_area_after_it_ends():
    e = Engine(setup())
    r = run(e, 100, protect_person("on", 100))
    assert r.areas["eingang"].occupied and r.areas["eingang"].count == 1
    r = run(e, 130, protect_person("off", 120))
    assert r.areas["eingang"].occupied  # Protect ends its event while the person is still standing there
    r = run(e, 200, protect_person("off", 120))
    assert not r.areas["eingang"].occupied


def test_protect_reconnect_does_not_free_or_occupy_an_area():
    e = Engine(setup())
    assert not run(e, 100, protect_person("off", 100)).areas["eingang"].occupied  # off after a restart: nobody
    run(e, 200, protect_person("on", 150))
    r = run(e, 205, protect_person("unavailable", 203))  # a few seconds of reconnect
    assert r.areas["eingang"].occupied
    r = run(e, 300, protect_person("unavailable", 203))
    assert not r.areas["eingang"].occupied  # gone for longer than the hold: says nothing any more


def protect_vehicle(at, plate="TG123456", now=None, **extra):
    attrs = {"event_type": "detected", "event_id": "ev1", "license_plate": plate, "confidence": 88, **extra}
    return Signal("event.einfahrt_vehicle", Kind.PLATE, iso_at(at), now if now is not None else at, None, attrs)


def test_protect_plate_of_own_car_is_arriving():
    e = Engine(setup())
    far = gps("device_tracker.ben_gps", "not_home", ll=north(3000))
    run(e, 1000, far)
    r = run(e, 1010, far, protect_vehicle(1005))
    assert r.persons["ben"].state == ARRIVING
    assert r.persons["ben"].probability == 88
    assert "TG" not in r.persons["ben"].reason  # the plate itself never goes into reasons
    r = run(e, 1400, far, protect_vehicle(1005))
    assert r.persons["ben"].state == AWAY  # older than plate_ttl


def test_protect_plate_from_ocr_alternative_and_one_character_off():
    far = gps("device_tracker.ben_gps", "not_home", ll=north(3000))

    def state(plate, **extra):
        e = Engine(setup())
        run(e, 1000, far)
        return run(e, 1010, far, protect_vehicle(1005, plate=plate, **extra)).persons["ben"].state

    def top(name, confidence):
        return {"attributes": {"topKCandidate": [{"name": name, "confidence": confidence}]}}

    assert state("TG1234S6") == ARRIVING  # one character off (S for 5)
    assert state("TG1234567") == ARRIVING  # one extra character
    assert state("TGI23456") == ARRIVING  # I and 1 look alike
    assert state("TG7234S6") == AWAY  # two characters off
    assert state("TG7234S6", **top("TG123456", 0.9)) == ARRIVING  # a sure OCR alternative
    assert state("TG7234S6", **top("TG123456", 0.7)) == AWAY  # an unsure one
    assert state("TG7234S6", **top("TG123457", 0.9)) == AWAY  # alternatives must match exactly


def test_protect_plate_after_restart_uses_the_event_time():
    e = Engine(setup())
    far = gps("device_tracker.ben_gps", "not_home", ll=north(3000))
    run(e, 50_000, far)
    old = protect_vehicle(10_000, now=50_000)  # restored state: last_changed is the restart, the event is old
    assert run(e, 50_010, far, old).persons["ben"].state == AWAY


def test_hint_for_camera_without_area():
    e = Engine(setup())
    r = run(e, 100, protect_person("off", 0, area=None), sig("sensor.garten_person_count", Kind.CAMERA, "0"))
    hinted = {s.entity_id for s in r.suggestions if s.kind == "no_area"}
    assert "binary_sensor.cam_person_detected" in hinted
    assert "sensor.garten_person_count" not in hinted  # Frigate zone counter named like an area


# ------------------------------------------------------------------------------------------ Nuki keypad
def test_nuki_finger_with_code_id_is_home_and_expires():
    nora = Person("nora", "Nora", trackers=("device_tracker.nora_gps",), lock_users=("7",))
    e = Engine(setup(persons=(nora,), lock_names={"3A1B": "lock.haustuer"}))
    far = gps("device_tracker.nora_gps", "not_home", ll=north(3000))
    run(e, 1000, far)
    assert not e.nuki.handle("3a1b", "2,6,0,0,0", 1001)  # auto lock: nobody
    assert not e.nuki.handle("3a1b", "1,0,42,0,2", 1001)  # finger not assigned: nobody known
    assert e.nuki.handle("3a1b", "1,0,42,7,2", 1002)
    r = run(e, 1003, far)
    assert r.persons["nora"].state == HOME
    assert "lock.haustuer (fingerprint)" in r.persons["nora"].reason
    assert run(e, 1002 + 200, far).persons["nora"].state == AWAY  # older than lock_ttl, GPS still away


def test_nuki_code_id_for_one_lock_only():
    nora = Person("nora", "Nora", trackers=("device_tracker.nora_gps",), lock_users=("3A1B:7",))
    far = gps("device_tracker.nora_gps", "not_home", ll=north(3000))
    e = Engine(setup(persons=(nora,)))
    e.nuki.handle("99ff", "1,0,42,7,1", 1000)  # code 7 of another lock is somebody else
    assert run(e, 1001, far).persons["nora"].state == AWAY
    e.nuki.handle("3a1b", "3,0,42,7,1", 1002)  # unlatch with the PIN on the right lock
    assert run(e, 1003, far).persons["nora"].state == HOME


# ------------------------------------------------------------------------------------------ arrival grace
PIA = Person("pia", "Pia", trackers=("device_tracker.pia_ble",), rooms=("sensor.pia_area",))


def pia(state, room, at):
    return (
        Signal("device_tracker.pia_ble", Kind.BLE, state, at, updated=at, reported=at),
        sig("sensor.pia_area", Kind.ROOM, room, at=at),
    )


def outside_cam(state, at):
    return sig("binary_sensor.garden_cam_person_detected", Kind.CAMERA, state, at=at, area="garten")


def front_door(state, at):
    return sig("binary_sensor.front_door", Kind.DOOR, state, at=at, area="eingang")


def test_homecoming_bluetooth_through_the_wall_is_no_stranger():
    e = Engine(setup(persons=(PIA,)))
    r = run(e, 1000, *pia("not_home", "not_home", 900), front_door("off", 0), outside_cam("off", 0))
    assert r.persons["pia"].state == AWAY

    # the phone is heard inside before the person is: arriving, the room only as a candidate
    r = run(e, 1100, *pia("home", "Küche", 1100), front_door("off", 0), outside_cam("off", 0))
    p = r.persons["pia"]
    assert p.state == ARRIVING and p.area is None
    assert p.candidate_area == "kueche" and p.grace_until == 1400
    assert p.last_area is None and not r.areas["kueche"].people

    # the room jumps, the outside camera sees the person coming home: no stranger
    r = run(e, 1160, *pia("home", "Wohnzimmer", 1160), front_door("off", 0), outside_cam("on", 1150))
    assert r.persons["pia"].state == ARRIVING
    assert r.strangers.count == 0
    assert "1 matched to known people who may be there: Pia (arriving)" in r.strangers.reasons[0]

    r = run(e, 1200, *pia("home", "Wohnzimmer", 1160), front_door("on", 1195), outside_cam("off", 1180))
    assert r.persons["pia"].state == ARRIVING  # door open, not closed yet

    # door closed: inside, in the room; the camera still holds its detection – she just came in
    r = run(e, 1210, *pia("home", "Wohnzimmer", 1160), front_door("off", 1205), outside_cam("off", 1180))
    assert r.persons["pia"].state == "wohnzimmer" and r.persons["pia"].grace_until is None
    assert r.strangers.count == 0


def test_real_stranger_while_nobody_arrives():
    e = Engine(setup(persons=(PIA,)))
    run(e, 1000, *pia("home", "Küche", 1000), front_door("off", 0), outside_cam("off", 0))
    r = run(e, 1100, *pia("home", "Küche", 1000), front_door("off", 0), outside_cam("on", 1090))
    assert r.persons["pia"].state == "kueche"
    assert r.strangers.count == 1
    assert r.strangers.cameras == ["binary_sensor.garden_cam_person_detected"]


def test_arrival_grace_ends_without_door():
    e = Engine(setup(persons=(PIA,)))
    run(e, 1000, *pia("not_home", "not_home", 900), front_door("off", 0), outside_cam("off", 0))
    assert run(e, 1100, *pia("home", "Küche", 1100), front_door("off", 0)).persons["pia"].state == ARRIVING
    r = run(e, 1401, *pia("home", "Küche", 1390), front_door("off", 0), outside_cam("on", 1395))
    assert r.persons["pia"].state == "kueche" and r.persons["pia"].grace_until is None
    assert r.strangers.count == 1  # back to normal: she is inside, somebody else is outside


def test_restored_home_state_starts_no_arrival_grace():
    e = Engine(setup(persons=(PIA,)))
    e.locator.load({"pia": {"state": "home", "since": 0}})  # Home Assistant restarted
    r = run(e, 1000, *pia("home", "Küche", 1000), front_door("off", 0), outside_cam("on", 990))
    assert r.persons["pia"].state == "kueche" and r.persons["pia"].grace_until is None
    assert r.strangers.count == 1


def test_arrival_grace_can_be_switched_off():
    e = Engine(setup(persons=(PIA,), timings=Timings(arrival_grace=0)))
    run(e, 1000, *pia("not_home", "not_home", 900))
    assert run(e, 1100, *pia("home", "Küche", 1100)).persons["pia"].state == "kueche"


def test_bluetooth_room_must_settle_before_it_changes():
    e = Engine(setup(persons=(PIA,)))
    assert run(e, 100, *pia("home", "Küche", 100)).persons["pia"].state == "kueche"
    p = run(e, 200, *pia("home", "Wohnzimmer", 200)).persons["pia"]
    assert p.state == "kueche" and p.candidate_area == "wohnzimmer"
    assert run(e, 230, *pia("home", "Küche", 230)).persons["pia"].state == "kueche"  # jumped back: forgotten
    assert run(e, 240, *pia("home", "Wohnzimmer", 240)).persons["pia"].state == "kueche"
    assert run(e, 301, *pia("home", "Wohnzimmer", 240)).persons["pia"].state == "wohnzimmer"  # stable 60 s
