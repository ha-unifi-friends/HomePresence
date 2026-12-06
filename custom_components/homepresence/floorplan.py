"""Floor plan: outline, area rectangles, away zone and pins per HA floor – stored in `.storage/homepresence.map`.

Coordinates are metres, origin top left, one plan per HA floor (`floor_id`; areas without a floor go to `_none`).
Later phases add BLE samples and estimated scanner positions to the same store.

```
{"version": 1,
 "floors": {"<floor_id>": {"outline": [[x, y], …],
                           "background": {"url": "/local/…" | null, "x": 0, "y": 0, "scale": 1.0, "opacity": 0.4},
                           "areas": [{"area_id": "…", "outdoor": false, "rects": [{"x", "y", "w", "h"}]}],
                           "virtual_zones": [{"type": "away", "rects": [{"x", "y", "w", "h"}]}],
                           "pins": {"<entity_id>": {"x", "y"[, "wall", "offset", "angle"]}}}},
 "scanners": {}, "samples": []}
```

`background.scale` = metres per 100 image pixels (1.0: a 1000 px wide image is 10 m wide).

A pin may sit on a wall (windows, doors, locks): `wall` names the edge – `outline:<i>` (from corner i to the next) or
`area:<area_id>:<rect index>:<n|e|s|w>` – `offset` is the distance from the edge's start in metres and `angle` its
direction (0 = horizontal, 90 = vertical). The card places it from the wall, so it moves along when the wall moves;
`x`/`y` are the last position, used when the wall no longer exists.
"""

from __future__ import annotations

import copy
from typing import Any

import voluptuous as vol
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.storage import Store

from .const import DOMAIN

STORAGE_KEY = f"{DOMAIN}.map"
STORAGE_VERSION = 1
DATA_VERSION = 1
NO_FLOOR = "_none"  # areas without an HA floor
MAX_M = 500.0  # nothing in a house plan is farther than this from the origin
VIRTUAL_ZONES = ("away",)

_metres = vol.All(vol.Coerce(float), vol.Range(min=-MAX_M, max=MAX_M), lambda v: round(v, 2))
_size = vol.All(vol.Coerce(float), vol.Range(min=0.05, max=MAX_M), lambda v: round(v, 2))
_point = vol.All(vol.ExactSequence([_metres, _metres]), list)
POINT = vol.Schema({vol.Required("x"): _metres, vol.Required("y"): _metres})
RECT = POINT.extend({vol.Required("w"): _size, vol.Required("h"): _size})
WALL = vol.All(cv.string, vol.Match(r"^(outline:\d+|area:[^:]+:\d+:[nesw])$"))
PIN = POINT.extend(
    {
        vol.Optional("wall"): WALL,
        vol.Optional("offset"): vol.All(vol.Coerce(float), vol.Range(min=0, max=MAX_M), lambda v: round(v, 2)),
        vol.Optional("angle"): vol.All(vol.Coerce(float), vol.Range(min=-360, max=360), lambda v: round(v, 1)),
    }
)
_rects = vol.All([RECT], vol.Length(max=50))


def _local_url(value: Any) -> str | None:
    """A background image is a file Home Assistant serves itself (`/local/…`) – nothing from elsewhere."""
    if value in (None, ""):
        return None
    url = cv.string(value)
    if not url.startswith("/local/") or ".." in url:
        raise vol.Invalid("background url must start with /local/")
    return url


BACKGROUND = vol.Schema(
    {
        vol.Optional("url", default=None): _local_url,
        vol.Optional("x", default=0.0): _metres,
        vol.Optional("y", default=0.0): _metres,
        vol.Optional("scale", default=1.0): vol.All(vol.Coerce(float), vol.Range(min=0.001, max=1000)),
        vol.Optional("opacity", default=0.4): vol.All(vol.Coerce(float), vol.Range(min=0, max=1)),
    }
)
AREA = vol.Schema(
    {
        vol.Required("area_id"): cv.string,
        vol.Optional("outdoor", default=False): cv.boolean,
        vol.Required("rects"): _rects,
    }
)
ZONE = vol.Schema({vol.Required("type"): vol.In(VIRTUAL_ZONES), vol.Required("rects"): _rects})
FLOOR = vol.Schema(
    {
        vol.Optional("outline", default=list): vol.All([_point], vol.Length(max=200)),
        vol.Optional("background", default=dict): BACKGROUND,
        vol.Optional("areas", default=list): vol.All([AREA], vol.Length(max=200)),
        vol.Optional("virtual_zones", default=list): vol.All([ZONE], vol.Length(max=10)),
        vol.Optional("pins", default=dict): vol.Schema({cv.entity_id: PIN}),
    }
)


def valid_floor(floor: Any) -> dict[str, Any]:
    """One floor, validated and with every field present. Rects of the same area are merged into one entry."""
    data = FLOOR(floor)
    merged: dict[str, dict[str, Any]] = {}
    for a in data["areas"]:
        if not a["rects"]:
            continue
        entry = merged.setdefault(a["area_id"], {"area_id": a["area_id"], "outdoor": a["outdoor"], "rects": []})
        entry["rects"] += a["rects"]
    data["areas"] = list(merged.values())
    data["virtual_zones"] = [z for z in data["virtual_zones"] if z["rects"]]
    return data


def empty_map() -> dict[str, Any]:
    return {"version": DATA_VERSION, "floors": {}, "scanners": {}, "samples": []}


def normalize(data: Any) -> dict[str, Any]:
    """Stored data of any earlier shape → the current one. A floor that no longer validates is dropped, not fatal."""
    out = empty_map()
    if not isinstance(data, dict):
        return out
    for fid, floor in (data.get("floors") or {}).items():
        try:
            out["floors"][str(fid)] = valid_floor(floor)
        except vol.Invalid:
            continue
    if isinstance(data.get("scanners"), dict):
        out["scanners"] = data["scanners"]
    if isinstance(data.get("samples"), list):
        out["samples"] = data["samples"]
    return out


class _Store(Store[dict[str, Any]]):
    async def _async_migrate_func(self, old_major: int, old_minor: int, old_data: dict[str, Any]) -> dict[str, Any]:
        return normalize(old_data)


class FloorPlans:
    """The floor plan store of the installation (one, independent of the config entry)."""

    def __init__(self, hass: HomeAssistant) -> None:
        self._store = _Store(hass, STORAGE_VERSION, STORAGE_KEY)
        self.data: dict[str, Any] = empty_map()

    async def async_load(self) -> None:
        self.data = normalize(await self._store.async_load())

    async def async_save_floor(self, floor_id: str, floor: Any) -> dict[str, Any]:
        valid = valid_floor(floor)
        self.data["floors"][floor_id] = valid
        await self._store.async_save(self.data)
        return copy.deepcopy(valid)

    async def async_delete_floor(self, floor_id: str) -> bool:
        if self.data["floors"].pop(floor_id, None) is None:
            return False
        await self._store.async_save(self.data)
        return True

    def snapshot(self) -> dict[str, Any]:
        return copy.deepcopy(self.data)
