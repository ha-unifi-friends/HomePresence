"""Built-in patterns: guests in the house, strangers around the house, house occupied / empty.

Every pattern gives a number plus the reasons. Counts are **lower bounds**: "at least N", never a guess upwards.
"""

from __future__ import annotations

from .areas import momentary, occupied, people_objects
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
    TrackedObject,
)


def _possibly_inside(p: PersonResult) -> bool:
    """A household member who might be inside – also when we cannot see them (child without phone)."""
    return p.inside or p.state == UNKNOWN


def _known_faces(setup: Setup) -> set[str]:
    return {f for p in setup.persons for f in p.faces}


def guests(
    setup: Setup,
    signals: dict[str, Signal],
    persons: dict[str, PersonResult],
    areas: dict[str, AreaResult],
    objects: list[TrackedObject],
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
        aid
        for s in signals.values()
        if s.kind in (Kind.PRESENCE, Kind.CAMERA)
        and s.entity_id not in setup.ignored
        and (aid := setup.signal_area(s))
        and not setup.is_outside(aid)
        and momentary(s, now, setup)
    }
    unexplained = busy - located
    n = max(0, len(unexplained) - unlocated)
    if n:
        res.estimates["rooms"] = n
        res.reasons.append(f"{len(unexplained)} rooms occupied, {unlocated} household members without room")

    # 3 · people counted by inside cameras vs. household members who can be inside; faces Frigate knows by name
    seen = sum(a.count for a in areas.values() if not a.outside)
    known = _known_faces(setup)
    inside_people = [o for o in people_objects(objects) if setup.object_area(o) and not setup.object_outside(o)]
    res.faces = sorted({o.face for o in inside_people if o.face and o.face not in known})
    n = max(seen - possible, len(res.faces))
    if n > 0:
        res.estimates["cameras"] = n
        res.reasons.append(f"cameras inside see {seen} people, household possible inside: {possible}")
        if res.faces:
            res.reasons.append("faces known to Frigate: " + ", ".join(res.faces))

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
            if s.kind in (Kind.MOTION, Kind.PRESENCE, Kind.CAMERA)
            and s.entity_id not in setup.ignored
            and (aid := setup.signal_area(s))
            and not setup.is_outside(aid)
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
    objects: list[TrackedObject],
    previous: StrangerResult | None,
    now: float,
) -> StrangerResult:
    """Persons outside the house that nobody can explain: no known face, nobody expected (arriving)."""
    res = StrangerResult()
    t = setup.timings
    known = _known_faces(setup)
    unknown = [
        o
        for o in people_objects(objects)
        if setup.object_outside(o) and o.face not in known and now - o.first_seen >= t.stranger_grace
    ]
    n_frigate = len(unknown)

    # without the MQTT event stream: person counts of outside cameras / zones
    per_area: dict[str, int] = {}
    for s in signals.values():
        if s.kind is Kind.CAMERA and s.available and (aid := setup.signal_area(s)) and setup.is_outside(aid):
            per_area[aid] = max(per_area.get(aid, 0), s.count)
    known_outside = sum(1 for p in persons.values() if p.area and setup.is_outside(p.area))
    n_counts = max(0, sum(per_area.values()) - known_outside)

    expected = sum(1 for p in persons.values() if p.state == ARRIVING)
    n = max(0, max(n_frigate, n_counts) - expected)
    res.count = n
    if n:
        res.cameras = sorted({o.camera for o in unknown})
        res.zones = sorted({z for o in unknown for z in o.zones})
        first = min((o.first_seen for o in unknown), default=now)
        res.since = previous.since if previous and previous.since else first
        res.longest_s = round(now - first) if unknown else 0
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
        res.reasons.append("cannot see: " + ", ".join(unknown) if unknown else "people on the way")
    return res
