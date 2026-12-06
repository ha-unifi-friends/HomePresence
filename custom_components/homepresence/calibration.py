"""Calibration: record how the scanners hear a device standing at one spot (a fingerprint sample).

During `duration` seconds the RSSI of every scanner is read once a second; a sample keeps the median and the
count per scanner, scanners heard fewer than MIN_VALUES times are dropped.
"""

from __future__ import annotations

import asyncio
import statistics
import uuid
from collections.abc import Callable
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.util import dt as dt_util

from .ble import address_of, heard
from .discovery import all_devices

POLL_S = 1.0
MIN_VALUES = 5
DEFAULT_DURATION_S = 30


def device_entities(hass: HomeAssistant, device_id: str) -> list[str]:
    """The entities of a device and of its twins (e.g. Bermuda's device of the same Private BLE phone)."""
    devs = dr.async_get(hass)
    dev = devs.async_get(device_id)
    if dev is None:
        return []
    keys = {tuple(x) for x in dev.identifiers} | {tuple(x) for x in dev.connections}
    ids = {device_id} | {
        d.id
        for d in all_devices(hass)
        if keys & ({tuple(x) for x in d.identifiers} | {tuple(x) for x in d.connections})
    }
    ents = er.async_get(hass)
    return [e.entity_id for d in sorted(ids) for e in er.async_entries_for_device(ents, d)]


def summarise(values: dict[str, list[float]]) -> dict[str, dict[str, Any]]:
    return {
        src: {"median": round(statistics.median(v), 1), "n": len(v)}
        for src, v in sorted(values.items())
        if len(v) >= MIN_VALUES
    }


async def async_record(
    hass: HomeAssistant,
    device_id: str,
    duration_s: int,
    progress: Callable[[dict[str, Any]], None],
    poll_s: float = POLL_S,
) -> dict[str, dict[str, Any]]:
    """Poll the scanners for `duration_s` seconds; returns scanner → {median, n} (may be empty)."""
    entities = device_entities(hass, device_id)
    values: dict[str, list[float]] = {}
    last: dict[str, float] = {}
    steps = max(1, round(duration_s / poll_s))
    for step in range(steps):
        # a phone rotates its address: look it up again every time
        for src, (value, seen) in heard(hass, address_of(hass, entities)).items():
            if seen is not None and last.get(src) == seen:
                continue  # the same advertisement as a second ago
            if seen is not None:
                last[src] = seen
            values.setdefault(src, []).append(value)
        progress({"elapsed": round((step + 1) * poll_s, 1), "duration": duration_s, "scanners": len(values)})
        if step + 1 < steps:
            await asyncio.sleep(poll_s)
    return summarise(values)


def new_sample(
    device_id: str, floor_id: str, area_id: str, x: float, y: float, duration_s: int, values: dict[str, Any]
) -> dict[str, Any]:
    return {
        "id": uuid.uuid4().hex[:12],
        "ts": dt_util.utcnow().isoformat(timespec="seconds"),
        "device": device_id,
        "floor_id": floor_id,
        "area_id": area_id,
        "x": x,
        "y": y,
        "duration_s": duration_s,
        "rssi": values,
    }
