"""Which areas are occupied, by whom, and how many people do cameras see there – and why, in plain language."""

from __future__ import annotations

from .model import AreaResult, Kind, PersonResult, Setup, Signal, TrackedObject, ago, within


def occupied(s: Signal, now: float, setup: Setup) -> bool:
    """Somebody is there or was there a moment ago (motion hold time)."""
    if s.kind is Kind.MOTION:
        return s.on or (s.available and now - s.changed <= setup.timings.motion_hold)
    if s.kind in (Kind.PRESENCE, Kind.CAMERA):
        return s.on
    return False


def people_objects(objects: list[TrackedObject]) -> list[TrackedObject]:
    return [o for o in objects if o.label == "person"]


def _detail(s: Signal, now: float, setup: Setup) -> tuple[str, float | None]:
    """What a signal says about its area, and – for a motion hold – when that ends."""
    if s.kind is Kind.MOTION:
        if s.on:
            return f"motion now: {s.entity_id} (since {ago(now - s.changed).removesuffix(' ago')})", None
        end = s.changed + setup.timings.motion_hold
        return f"motion {ago(now - s.changed)}: {s.entity_id} – holds {within(end - now)}", end
    if s.kind is Kind.PRESENCE:
        return f"presence: {s.entity_id} (on for {ago(now - s.changed).removesuffix(' ago')})", None
    return f"camera sees {s.count}: {s.entity_id}", None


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
    last_motion: dict[str, Signal] = {}
    holds: dict[str, list[float | None]] = {}

    def area(aid: str) -> AreaResult:
        if aid not in out:
            out[aid] = AreaResult(area=aid, name=aid, outside=aid in setup.outside_areas)
        return out[aid]

    for s in signals.values():
        if s.kind not in (Kind.MOTION, Kind.PRESENCE, Kind.CAMERA) or (aid := setup.signal_area(s)) is None:
            continue
        if s.available:
            area(aid).known = True
        if s.kind is Kind.MOTION and s.available and (aid not in last_motion or s.changed > last_motion[aid].changed):
            last_motion[aid] = s
        if occupied(s, now, setup):
            a = area(aid)
            a.occupied = True
            a.sources.append(s.entity_id)
            text, end = _detail(s, now, setup)
            if s.entity_id in setup.ignored:
                text += " (ignored for house and guests)"
            a.details.append(text)
            holds.setdefault(aid, []).append(end)
        if s.kind is Kind.CAMERA:
            a = area(aid)
            a.count = max(a.count, s.count)

    per_area: dict[str, list[TrackedObject]] = {}
    for o in people_objects(objects):
        if aid := setup.object_area(o):
            per_area.setdefault(aid, []).append(o)
    for aid, objs in per_area.items():
        a = area(aid)
        a.count = max(a.count, len(objs))
        a.occupied = a.known = True
        a.sources.append("frigate")
        cams = ", ".join(sorted({o.camera for o in objs}))
        a.details.append(f"Frigate: {len(objs)} person(s) on {cams}")
        holds.setdefault(aid, []).append(None)

    for p in persons.values():
        if p.area:
            a = area(p.area)
            a.occupied = a.known = True
            a.people.append(p.id)
            a.details.insert(0, f"{p.name} located here ({p.sources[0] if p.sources else 'room'})")
            holds.setdefault(p.area, []).append(None)

    for aid, s in last_motion.items():
        out[aid].last_motion = now if s.on else s.changed
    for aid, a in out.items():
        if a.occupied:
            ends = holds.get(aid, [])
            a.until = max(e for e in ends if e is not None) if ends and None not in ends else None  # type: ignore[type-var]
            a.reason = a.details[0] if a.details else "occupied"
            if len(a.details) > 1:
                a.reason += f" (+{len(a.details) - 1} more)"
        elif aid in last_motion:
            a.reason = f"free – last motion {ago(now - last_motion[aid].changed)} ({last_motion[aid].entity_id})"
        else:
            a.reason = "free – nothing reports here"
    return out
