"""Which areas are occupied, by whom, and how many people do cameras see there."""

from __future__ import annotations

from .model import AreaResult, Kind, PersonResult, Setup, Signal, TrackedObject


def momentary(s: Signal, now: float, setup: Setup) -> bool:
    """Somebody is there *right now* (no hold time) – used for counting."""
    if s.kind is Kind.PRESENCE:
        return s.on and now - s.changed >= setup.timings.presence_settle
    if s.kind is Kind.CAMERA:
        return s.count > 0
    return False


def occupied(s: Signal, now: float, setup: Setup) -> bool:
    """Somebody is there or was there a moment ago (motion hold time)."""
    if s.kind is Kind.MOTION:
        return s.on or (s.available and now - s.changed <= setup.timings.motion_hold)
    if s.kind in (Kind.PRESENCE, Kind.CAMERA):
        return s.on
    return False


def people_objects(objects: list[TrackedObject]) -> list[TrackedObject]:
    return [o for o in objects if o.label == "person"]


def evaluate_areas(
    setup: Setup,
    signals: dict[str, Signal],
    persons: dict[str, PersonResult],
    objects: list[TrackedObject],
    now: float,
) -> dict[str, AreaResult]:
    out = {
        aid: AreaResult(area=aid, name=name, outside=aid in setup.outside_areas) for aid, name in setup.areas.items()
    }

    def area(aid: str) -> AreaResult:
        if aid not in out:
            out[aid] = AreaResult(area=aid, name=aid, outside=aid in setup.outside_areas)
        return out[aid]

    for s in signals.values():
        if s.kind not in (Kind.MOTION, Kind.PRESENCE, Kind.CAMERA) or (aid := setup.signal_area(s)) is None:
            continue
        if occupied(s, now, setup):
            a = area(aid)
            a.occupied = True
            a.sources.append(s.entity_id)
        if s.kind is Kind.CAMERA:
            a = area(aid)
            a.count = max(a.count, s.count)

    per_area: dict[str, int] = {}
    for o in people_objects(objects):
        if aid := setup.object_area(o):
            per_area[aid] = per_area.get(aid, 0) + 1
    for aid, n in per_area.items():
        a = area(aid)
        a.count = max(a.count, n)
        a.occupied = True
        a.sources.append("frigate")

    for p in persons.values():
        if p.area:
            a = area(p.area)
            a.occupied = True
            a.people.append(p.id)
    return out
