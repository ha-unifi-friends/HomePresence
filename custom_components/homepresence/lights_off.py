"""Lights off where nobody is: registry data → core plan → `light.turn_off` (or only the plan, for a dry run).

Lights are `light.*` entities – a switch shown as a light (Change device type of a switch) is one too. An entity's
area is its own or its device's. Only lights that are on and whose area HomePresence knows to be empty go off.
"""

from __future__ import annotations

import time
from typing import Any

from homeassistant.const import ATTR_ENTITY_ID, STATE_ON
from homeassistant.core import HomeAssistant
from homeassistant.helpers import area_registry as ar
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er

from .core.lights import AreaInfo, Light, LightsOffPlan, plan_lights_off
from .core.model import Result

DEFAULT_GRACE_MIN = 5


def area_infos(hass: HomeAssistant) -> dict[str, AreaInfo]:
    return {a.id: AreaInfo(a.name, a.floor_id, frozenset(a.labels)) for a in ar.async_get(hass).async_list_areas()}


def lights(hass: HomeAssistant) -> list[Light]:
    ents, devs = er.async_get(hass), dr.async_get(hass)
    out = []
    for state in hass.states.async_all("light"):
        if isinstance(state.attributes.get(ATTR_ENTITY_ID), list):
            continue  # a light group: its members may sit in other (occupied) areas – they count on their own
        entry = ents.async_get(state.entity_id)
        area, labels = None, frozenset()
        if entry is not None:
            labels = frozenset(entry.labels)
            area = entry.area_id
            if entry.device_id and (dev := devs.async_get(entry.device_id)):
                labels |= frozenset(dev.labels)
                area = area or dev.area_id
        out.append(Light(state.entity_id, area, state.state == STATE_ON, labels))
    return out


def make_plan(hass: HomeAssistant, result: Result, params: dict[str, Any]) -> LightsOffPlan:
    return plan_lights_off(
        result.areas,
        area_infos(hass),
        lights(hass),
        time.time(),
        grace_s=float(params.get("grace_minutes", DEFAULT_GRACE_MIN)) * 60,
        floor=params.get("floor_id"),
        exclude_areas=params.get("exclude_areas") or (),
        exclude_labels=params.get("exclude_labels") or (),
        include_outdoor=bool(params.get("include_outdoor", False)),
        only=params.get("entity_id"),
    )


async def async_lights_off(hass: HomeAssistant, result: Result, params: dict[str, Any]) -> dict[str, Any]:
    plan = make_plan(hass, result, params)
    if plan.lights and not params.get("dry_run"):
        await hass.services.async_call("light", "turn_off", {ATTR_ENTITY_ID: plan.lights}, blocking=True)
    return {
        "off": [{"area_id": a, "lights": ls} for a, ls in plan.off.items()],
        "skipped": [{"area_id": a, "reason": r} for a, r in plan.skipped.items()],
        "count": len(plan.lights),
        "dry_run": bool(params.get("dry_run")),
    }
