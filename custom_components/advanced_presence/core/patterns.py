"""Built-in patterns: guests in the house, strangers around the house, house occupied / empty.

Every pattern gives a number plus the reasons. Counts are **lower bounds**: "at least N", never a guess upwards.
"""

from __future__ import annotations

from .areas import momentary, occupied
from .model import (
    ARRIVING,
    AWAY,
    UNKNOWN,
    AreaResult,
    GuestResult,
    HouseResult,
    Kind,
    PersonResult,
    Setup,
    Signal,
    StrangerResult,
    TrackedPerson,
)


def _possibly_inside(p: PersonResult) -> bool:
    """A household member who might be inside – also when we cannot see them (child without phone)."""
    return p.inside or p.state == UNKNOWN


def guests(
    setup: Setup,
    signals: dict[str, Signal],
    persons: dict[str, PersonResult],
    areas: dict[str, AreaResult],
    tracked: list[TrackedPerson],
    guest_mode: bool,
    now: float,
) -> GuestResult:
    res = GuestResult()
    household = [p for p in persons.values() if p.household]
    possible = sum(1 for p in household if _possibly_inside(p))
    unlocated = sum(1 for p in household if _possibly_inside(p) and not p.area)
    located = {p.area for p in persons.values() if p.area}

    # 1 · named visitors (regular visitors with their own sources)
    res.visitors = [p.id for p in persons.values() if not p.household and p.inside]
    if res.visitors:
        res.estimates["visitors"] = len(res.visitors)
        res.reasons.append("known visitors: " + ", ".join(persons[v].name for v in res.visitors))

    # 2 · steady presence in rooms nobody of the household is located in (mmWave / cameras – not PIR pulses)
    busy = {
        s.area
        for s in signals.values()
        if s.area
        and not setup.is_outside(s.area)
        and s.entity_id not in setup.ignored
        and s.kind in (Kind.PRESENCE, Kind.CAMERA)
        and momentary(s, now, setup)
    }
    unexplained = busy - located
    n = max(0, len(unexplained) - unlocated)
    if n:
        res.estimates["rooms"] = n
        res.reasons.append(f"{len(unexplained)} rooms occupied, {unlocated} household members without room")

    # 3 · people counted by inside cameras vs. household members who can be inside
    seen = sum(a.count for a in areas.values() if not a.outside)
    known_faces = {f for p in setup.persons for f in p.faces}
    other_faces = sum(
        1
        for t in tracked
        if not setup.is_outside(setup.camera_areas.get(t.camera))
        and setup.camera_areas.get(t.camera)
        and t.face not in known_faces
        and t.face is not None
    )
    n = max(seen - possible, other_faces)
    if n > 0:
        res.estimates["cameras"] = n
        res.reasons.append(f"cameras inside see {seen} people, household possible inside: {possible}")

    # 4 · devices on the guest Wi-Fi
    devices = sum(s.count for s in signals.values() if s.kind is Kind.GUEST_DEVICES and s.available)
    if devices:
        res.estimates["guest_wifi"] = devices
        res.reasons.append(f"{devices} devices on the guest Wi-Fi")

    # 5 · activity inside while the whole household is away
    if household and all(p.state == AWAY for p in household):
        active = [
            s.entity_id
            for s in signals.values()
            if s.area
            and not setup.is_outside(s.area)
            and s.entity_id not in setup.ignored
            and s.kind in (Kind.MOTION, Kind.PRESENCE, Kind.CAMERA)
            and occupied(s, now, setup)
        ]
        if active:
            res.estimates["activity_while_away"] = 1
            res.reasons.append("activity inside while the household is away: " + ", ".join(active[:3]))

    if guest_mode:
        res.estimates["guest_mode"] = 1
        res.reasons.append("guest mode is on")

    res.count = max(res.estimates.values(), default=0)
    return res


def strangers(
    setup: Setup,
    signals: dict[str, Signal],
    persons: dict[str, PersonResult],
    tracked: list[TrackedPerson],
    previous: StrangerResult | None,
    now: float,
) -> StrangerResult:
    """Persons outside the house that nobody can explain: no known face, nobody expected (arriving)."""
    res = StrangerResult()
    t = setup.timings
    known_faces = {f for p in setup.persons for f in p.faces}

    def outside(tp: TrackedPerson) -> bool:
        return setup.is_outside(setup.camera_areas.get(tp.camera)) or bool(set(tp.zones) & setup.outside_zones)

    unknown = [
        tp for tp in tracked if outside(tp) and tp.face not in known_faces and now - tp.first_seen >= t.stranger_grace
    ]
    n_frigate = len(unknown)

    # without the MQTT event stream: person counts of outside cameras
    n_counts = 0
    for aid in setup.outside_areas:
        n_counts += max(
            (s.count for s in signals.values() if s.kind is Kind.CAMERA and s.area == aid and s.available), default=0
        )
    known_outside = sum(1 for p in persons.values() if p.area and setup.is_outside(p.area))
    n_counts = max(0, n_counts - known_outside)

    expected = sum(1 for p in persons.values() if p.state == ARRIVING)
    n = max(0, max(n_frigate, n_counts) - expected)
    res.count = n
    if n:
        res.cameras = sorted({tp.camera for tp in unknown})
        first = min((tp.first_seen for tp in unknown), default=now)
        res.since = previous.since if previous and previous.since else first
        res.reasons.append(f"{n} unknown people outside")
        if expected:
            res.reasons.append(f"{expected} known people arriving were not counted")
    return res


def house(setup: Setup, persons: dict[str, PersonResult], areas: dict[str, AreaResult], g: GuestResult) -> HouseResult:
    res = HouseResult()
    household = [p for p in persons.values() if p.household]
    res.household_home = sum(1 for p in household if p.inside)
    res.arriving = [p.id for p in persons.values() if p.state == ARRIVING]
    inside_activity = [
        a.name
        for a in areas.values()
        if not a.outside and (a.people or any(src not in setup.ignored for src in a.sources))
    ]

    if res.household_home:
        res.state = "occupied"
        res.reasons.append(f"{res.household_home} of {len(household)} at home")
    elif g.count:
        res.state = "occupied"
        res.reasons.append(f"at least {g.count} guests")
    elif inside_activity:
        res.state = "occupied"
        res.reasons.append("activity in " + ", ".join(inside_activity[:3]))
    elif household and all(p.state == AWAY for p in household):
        res.state = "empty"
        res.reasons.append("everybody away, no activity inside")
    else:
        res.state = UNKNOWN
        unknown = [p.name for p in household if p.state == UNKNOWN]
        if unknown:
            res.reasons.append("cannot see: " + ", ".join(unknown))
        else:
            res.reasons.append("people on the way")
    return res
