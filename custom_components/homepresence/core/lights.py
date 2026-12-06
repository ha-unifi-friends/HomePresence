"""Lights off where nobody is: which lights may go off – conservative, every skipped area with its reason.

An area is only switched off when HomePresence *knows* it is empty: a working sensor reports there, nobody is located
there, no motion in the last `grace` seconds, no keep-on label. Unknown areas, outdoor areas (unless asked for) and
lights without an area are never touched.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field

from .model import AreaResult

KEEP_ON_LABEL = "presence_keep_on"
NO_FLOOR = "_none"  # floor_id for "areas without a floor"

# why an area keeps its lights
OCCUPIED = "occupied"
MOTION = "motion"
UNKNOWN_AREA = "unknown"
OUTDOOR = "outdoor"
EXCLUDED = "excluded"
LABEL = "label"


@dataclass(frozen=True, slots=True)
class AreaInfo:
    """What Home Assistant knows about an area (registry data the core cannot read itself)."""

    name: str
    floor: str | None = None
    labels: frozenset[str] = frozenset()


@dataclass(frozen=True, slots=True)
class Light:
    entity_id: str
    area: str | None
    on: bool
    labels: frozenset[str] = frozenset()


@dataclass(slots=True)
class LightsOffPlan:
    off: dict[str, list[str]] = field(default_factory=dict)  # area → lights that go off
    skipped: dict[str, str] = field(default_factory=dict)  # area with lights on → why they stay on

    @property
    def lights(self) -> list[str]:
        return [e for lights in self.off.values() for e in lights]


def plan_lights_off(
    areas: Mapping[str, AreaResult],
    info: Mapping[str, AreaInfo],
    lights: Iterable[Light],
    now: float,
    *,
    grace_s: float = 300,
    floor: str | None = None,
    exclude_areas: Iterable[str] = (),
    exclude_labels: Iterable[str] = (),
    include_outdoor: bool = False,
    only: Iterable[str] | None = None,
) -> LightsOffPlan:
    """`only`: never switch more than these lights (e.g. the ones a user confirmed)."""
    skip_labels = frozenset(exclude_labels) | {KEEP_ON_LABEL}
    excluded = frozenset(exclude_areas)
    allowed = None if only is None else frozenset(only)
    per_area: dict[str, list[Light]] = {}
    for light in lights:
        if allowed is not None and light.entity_id not in allowed:
            continue
        if light.on and light.area is not None:
            per_area.setdefault(light.area, []).append(light)
    plan = LightsOffPlan()
    for aid in sorted(per_area):
        meta = info.get(aid, AreaInfo(name=aid))
        if floor is not None and meta.floor != (None if floor == NO_FLOOR else floor):
            continue  # another floor: not part of this request
        res = areas.get(aid)
        reason = None
        if aid in excluded:
            reason = EXCLUDED
        elif meta.labels & skip_labels:
            reason = LABEL
        elif res is not None and res.outside and not include_outdoor:
            reason = OUTDOOR
        elif res is None or not res.known:
            reason = UNKNOWN_AREA
        elif res.occupied:
            reason = OCCUPIED
        elif res.last_motion is not None and now - res.last_motion < grace_s:
            reason = MOTION
        if reason:
            plan.skipped[aid] = reason
            continue
        off = [lt.entity_id for lt in per_area[aid] if not (lt.labels & skip_labels)]
        if off:
            plan.off[aid] = sorted(off)
        else:
            plan.skipped[aid] = LABEL
    return plan
