"""Lights off where nobody is, and the room by Bluetooth fingerprint – generic fixtures only."""

from __future__ import annotations

from custom_components.homepresence.core import Engine, Kind, Setup, Signal
from custom_components.homepresence.core.fingerprint import (
    MISSING_DBM,
    FingerprintRooms,
    Sample,
    classify,
    distance,
)
from custom_components.homepresence.core.lights import (
    KEEP_ON_LABEL,
    MOTION,
    OCCUPIED,
    OUTDOOR,
    UNKNOWN_AREA,
    AreaInfo,
    Light,
    plan_lights_off,
)
from custom_components.homepresence.core.model import AreaResult

AREAS = {"area_a": "Area A", "area_b": "Area B", "area_c": "Area C", "garden": "Garden"}


def _setup() -> Setup:
    return Setup(persons=(), areas=AREAS, outside_areas=frozenset({"garden"}), home=(0.0, 0.0))


def _sig(eid, kind, state, at, area):
    return Signal(eid, kind, state, at, area, {})


# ------------------------------------------------------------------------------------------ areas
def test_area_known_and_last_motion():
    e = Engine(_setup())
    signals = [
        _sig("binary_sensor.motion_a", Kind.MOTION, "off", 100.0, "area_a"),
        _sig("binary_sensor.motion_b", Kind.MOTION, "on", 900.0, "area_b"),
        _sig("binary_sensor.motion_c", Kind.MOTION, "unavailable", 0.0, "area_c"),
    ]
    r = e.evaluate({s.entity_id: s for s in signals}, 1000.0, False)
    assert r.areas["area_a"].known and r.areas["area_a"].last_motion == 100.0
    assert r.areas["area_b"].known and r.areas["area_b"].last_motion == 1000.0  # still on: motion now
    assert not r.areas["area_c"].known  # a broken sensor tells nothing
    assert not r.areas["garden"].known and r.areas["garden"].last_motion is None


# ------------------------------------------------------------------------------------------ lights off
def _area(aid, *, known=True, occupied=False, motion=None, outside=False):
    return AreaResult(area=aid, name=aid, outside=outside, occupied=occupied, known=known, last_motion=motion)


def test_lights_off_only_where_known_empty():
    now = 10_000.0
    areas = {
        "area_a": _area("area_a", motion=now - 3600),
        "area_b": _area("area_b", occupied=True),
        "area_c": _area("area_c", known=False),
        "area_d": _area("area_d", motion=now - 60),
        "garden": _area("garden", outside=True),
    }
    lights = [
        Light("light.a1", "area_a", True),
        Light("light.a2", "area_a", True, frozenset({KEEP_ON_LABEL})),
        Light("light.a3", "area_a", False),
        Light("light.b", "area_b", True),
        Light("light.c", "area_c", True),
        Light("light.d", "area_d", True),
        Light("light.g", "garden", True),
        Light("light.none", None, True),
        Light("light.e", "area_e", True),  # area without any result: unknown
    ]
    plan = plan_lights_off(areas, {}, lights, now)
    assert plan.off == {"area_a": ["light.a1"]}
    assert plan.skipped == {
        "area_b": OCCUPIED,
        "area_c": UNKNOWN_AREA,
        "area_d": MOTION,
        "area_e": UNKNOWN_AREA,
        "garden": OUTDOOR,
    }
    assert plan_lights_off(areas, {}, lights, now, include_outdoor=True).off["garden"] == ["light.g"]
    assert "area_d" in plan_lights_off(areas, {}, lights, now, grace_s=30).off


def test_lights_off_floor_labels_and_exclusions():
    areas = {"area_a": _area("area_a"), "area_b": _area("area_b")}
    info = {
        "area_a": AreaInfo("Area A", floor="floor_1"),
        "area_b": AreaInfo("Area B", floor="floor_2", labels=frozenset({"night"})),
    }
    lights = [Light("light.a", "area_a", True), Light("light.b", "area_b", True)]
    assert plan_lights_off(areas, info, lights, 0, floor="floor_1").off == {"area_a": ["light.a"]}
    assert plan_lights_off(areas, info, lights, 0, floor="floor_1").skipped == {}
    plan = plan_lights_off(areas, info, lights, 0, exclude_areas=["area_a"], exclude_labels=["night"])
    assert plan.off == {} and plan.skipped == {"area_a": "excluded", "area_b": "label"}


# ------------------------------------------------------------------------------------------ fingerprint
A1 = Sample("s1", "area_a", {"scanner_1": -50, "scanner_2": -80})
A2 = Sample("s2", "area_a", {"scanner_1": -55, "scanner_2": -78})
B1 = Sample("s3", "area_b", {"scanner_1": -80, "scanner_2": -50})
B2 = Sample("s4", "area_b", {"scanner_1": -78, "scanner_2": -55, "scanner_3": -90})
SAMPLES = [A1, A2, B1, B2]


def test_distance_missing_scanner_is_minus_100():
    assert distance({"scanner_1": -50}, {"scanner_1": -50}) == 0
    expected = ((MISSING_DBM + 50) ** 2 + (MISSING_DBM + 60) ** 2) ** 0.5
    assert distance({"scanner_1": -50}, {"scanner_2": -60}) == expected
    assert distance({}, {}) is None  # scanners missing in both are ignored


def test_knn_picks_the_nearer_room_with_confidence():
    g = classify({"scanner_1": -52, "scanner_2": -79}, SAMPLES)
    assert g.area == "area_a" and g.confidence > 0.8
    assert [n.sample for n in g.neighbours][:2] == ["s1", "s2"]
    g = classify({"scanner_1": -79, "scanner_2": -52, "scanner_3": -91}, SAMPLES)
    assert g.area == "area_b"
    assert classify({}, SAMPLES).area is None
    assert classify({"scanner_1": -50}, []).area is None


def test_hysteresis_needs_two_results_or_a_sure_one():
    rooms = FingerprintRooms(confirm=2, sure=0.99, step_s=5)
    in_a = {"scanner_1": -52, "scanner_2": -79}
    in_b = {"scanner_1": -79, "scanner_2": -52}
    far = {"scanner_1": -99, "scanner_2": -99}  # heard, but like no sample: says nothing
    assert rooms.update("phone", in_a, SAMPLES, 0).area == "area_a"  # first result counts at once
    g = rooms.update("phone", in_b, SAMPLES, 10)
    assert g.area == "area_a" and g.pending == "area_b" and g.confidence == 0
    assert rooms.update("phone", in_a, SAMPLES, 20).area == "area_a"  # back: the jump is forgotten
    rooms.update("phone", in_b, SAMPLES, 30)
    assert rooms.update("phone", in_b, SAMPLES, 31).area == "area_a"  # a second later: no new confirmation
    rooms.update("phone", far, SAMPLES, 40)  # an unsure result breaks the row
    rooms.update("phone", in_b, SAMPLES, 50)
    assert rooms.update("phone", far, SAMPLES, 60).area == "area_a"
    rooms.update("phone", in_b, SAMPLES, 70)
    assert rooms.update("phone", in_b, SAMPLES, 75).area == "area_b"
    sure = FingerprintRooms(confirm=5, sure=0.5)
    sure.update("phone", in_a, SAMPLES)
    assert sure.update("phone", in_b, SAMPLES).area == "area_b"  # very sure: at once


def test_far_from_every_sample_is_no_room():
    only_a = [A1, A2]
    assert classify({"scanner_1": -51, "scanner_2": -79}, only_a).area == "area_a"
    assert classify({"scanner_3": -98}, only_a).area is None  # one calibrated room must not catch everything


def test_bermuda_decides_for_areas_without_samples():
    rooms = FingerprintRooms()
    g = rooms.update("phone", {"scanner_1": -52, "scanner_2": -79}, SAMPLES)
    assert g.room("area_a") == "area_a"
    assert g.room("area_b") == "area_a"  # Bermuda in a calibrated area: the fingerprint knows better
    assert g.room("area_c") is None  # Bermuda in an area nobody calibrated: kNN cannot know it
    assert g.room(None) == "area_a"


def test_fingerprint_room_wins_in_calibrated_areas_only():
    from custom_components.homepresence.core import Person

    person = Person("p1", "Person 1", trackers=("device_tracker.p1",), rooms=("sensor.p1_area",))
    setup = Setup(persons=(person,), areas=AREAS, home=(0.0, 0.0))
    e = Engine(setup)
    rooms = FingerprintRooms()
    e.fingerprints = {"p1": rooms.update("p1", {"scanner_1": -52, "scanner_2": -79}, SAMPLES)}  # area_a

    def at(bermuda_area, now):
        signals = [
            Signal("device_tracker.p1", Kind.ROUTER, "home", 0.0),
            Signal("sensor.p1_area", Kind.ROOM, AREAS[bermuda_area], 0.0, None, {"area_id": bermuda_area}),
        ]
        return e.evaluate({s.entity_id: s for s in signals}, now, False).persons["p1"]

    p = at("area_b", 100.0)
    assert p.state == "area_a" and p.sources[0] == "fingerprint"
    assert "fingerprint" in p.reason
    at("area_c", 200.0)  # Bermuda's own settle time first
    assert at("area_c", 300.0).state == "area_c"  # Bermuda in an uncalibrated area: Bermuda decides


def test_fingerprint_never_against_bermuda_away():
    from custom_components.homepresence.core import Person

    person = Person("p1", "Person 1", trackers=("device_tracker.p1",), rooms=("sensor.p1_area",))
    e = Engine(Setup(persons=(person,), areas=AREAS, home=(0.0, 0.0)))
    e.fingerprints = {"p1": FingerprintRooms().update("p1", {"scanner_1": -52, "scanner_2": -79}, SAMPLES)}
    signals = [
        Signal("device_tracker.p1", Kind.ROUTER, "not_home", 0.0),
        Signal("sensor.p1_area", Kind.ROOM, "not_home", 0.0),
    ]
    p = e.evaluate({s.entity_id: s for s in signals}, 100.0, False).persons["p1"]
    assert p.area is None and "fingerprint" not in p.sources


def test_lights_off_only_confirmed_and_no_floor():
    areas = {"area_a": _area("area_a"), "area_b": _area("area_b")}
    info = {"area_a": AreaInfo("Area A", floor="floor_1"), "area_b": AreaInfo("Area B")}
    lights = [Light("light.a1", "area_a", True), Light("light.a2", "area_a", True), Light("light.b", "area_b", True)]
    assert plan_lights_off(areas, info, lights, 0, only=["light.a1"]).lights == ["light.a1"]
    assert plan_lights_off(areas, info, lights, 0, floor="_none").lights == ["light.b"]
