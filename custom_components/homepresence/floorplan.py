"""Floor plan: outline, area rectangles, away zone and pins per HA floor – stored in `.storage/homepresence.map`.

Coordinates are metres, origin top left, one plan per HA floor (`floor_id`; areas without a floor go to `_none`).
Later phases add BLE samples and estimated scanner positions to the same store.

```
{"version": 1,
 "floors": {"<floor_id>": {"outline": [[x, y], …],
                           "background": {"url": "/local/…" | null, "x": 0, "y": 0, "scale": 1.0, "opacity": 0.4,
                                          "rotation": 0},
                           "areas": [{"area_id": "…", "outdoor": false, "rects": [{"x", "y", "w", "h"}]}],
                           "virtual_zones": [{"type": "away", "rects": [{"x", "y", "w", "h"}]}],
                           "pins": {"<entity_id>": {"x", "y"[, "wall", "offset", "angle"]}},
                           "room_gap": 0.15}},
 "scanners": {}, "samples": []}
```

`background.scale` = metres per 100 image pixels (1.0: a 1000 px wide image is 10 m wide); `background.rotation` =
0 · 90 · 180 · 270 degrees clockwise, `x`/`y` = top left corner of the turned image.

A pin may sit on a wall (windows, doors, locks): `wall` names the edge – `outline:<i>` (from corner i to the next) or
`area:<area_id>:<rect index>:<n|e|s|w>` – `offset` is the distance from the edge's start in metres and `angle` its
direction (0 = horizontal, 90 = vertical). The card places it from the wall, so it moves along when the wall moves;
`x`/`y` are the last position, used when the wall no longer exists.

Every save is a version: `.storage/homepresence.map_history` keeps the last `MAX_VERSIONS` states of each floor
(`{"<floor_id>": [{"rev": n, "saved_at": iso, "deleted": false, "floor": {…}}, …]}`, oldest first). Deleting a plan
adds the last state as a version marked `deleted`, so it can be brought back. Saving an unchanged plan adds nothing.
"""

from __future__ import annotations

import copy
from typing import Any

import voluptuous as vol
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .const import DOMAIN
from .plan_images import URL_RE

STORAGE_KEY = f"{DOMAIN}.map"
HISTORY_KEY = f"{DOMAIN}.map_history"
MAX_VERSIONS = 30  # per floor
STORAGE_VERSION = 1
DATA_VERSION = 1
NO_FLOOR = "_none"  # areas without an HA floor
MAX_M = 500.0  # nothing in a house plan is farther than this from the origin
VIRTUAL_ZONES = ("away",)
DEFAULT_ROOM_GAP = 0.15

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
    """A background image is a file Home Assistant serves itself – `/local/…` or one uploaded in the editor."""
    if value in (None, ""):
        return None
    url = cv.string(value)
    if URL_RE.match(url):
        return url
    if not url.startswith("/local/") or ".." in url:
        raise vol.Invalid("background url must start with /local/ or be an uploaded image")
    return url


BACKGROUND = vol.Schema(
    {
        vol.Optional("url", default=None): _local_url,
        vol.Optional("x", default=0.0): _metres,
        vol.Optional("y", default=0.0): _metres,
        vol.Optional("scale", default=1.0): vol.All(vol.Coerce(float), vol.Range(min=0.001, max=1000)),
        vol.Optional("opacity", default=0.4): vol.All(vol.Coerce(float), vol.Range(min=0, max=1)),
        vol.Optional("rotation", default=0): vol.All(vol.Coerce(int), vol.In([0, 90, 180, 270])),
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
        # inner wall between two rooms: the editor keeps neighbouring rooms this far apart
        vol.Optional("room_gap", default=DEFAULT_ROOM_GAP): vol.All(
            vol.Coerce(float), vol.Range(min=0, max=1), lambda v: round(v, 2)
        ),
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


def valid_sample(data: Any) -> dict[str, Any]:
    """One calibration sample: where a device stood and how strongly each scanner heard it (median, count)."""
    if not isinstance(data, dict):
        raise vol.Invalid("sample must be an object")
    try:
        rssi = {
            str(src): {"median": round(float(v["median"]), 1), "n": int(v["n"])}
            for src, v in dict(data["rssi"]).items()
        }
        sample = {
            "id": str(data["id"]),
            "ts": str(data["ts"]),
            "device": str(data["device"]),
            "floor_id": str(data["floor_id"]),
            "area_id": str(data["area_id"]),
            "x": round(float(data["x"]), 2),
            "y": round(float(data["y"]), 2),
            "duration_s": int(data["duration_s"]),
            "rssi": rssi,
        }
    except (KeyError, TypeError, ValueError) as err:
        raise vol.Invalid(f"invalid sample: {err}") from err
    if not rssi:
        raise vol.Invalid("a sample needs at least one scanner")
    return sample


def area_at(floor: dict[str, Any] | None, x: float, y: float) -> str | None:
    """The area whose rectangle contains the point (None: outside every room)."""
    for area in (floor or {}).get("areas", []):
        for r in area["rects"]:
            if r["x"] <= x <= r["x"] + r["w"] and r["y"] <= y <= r["y"] + r["h"]:
                return str(area["area_id"])
    return None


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
    for sample in data.get("samples") or []:
        try:
            out["samples"].append(valid_sample(sample))
        except vol.Invalid:
            continue
    return out


class _Store(Store[dict[str, Any]]):
    async def _async_migrate_func(self, old_major: int, old_minor: int, old_data: dict[str, Any]) -> dict[str, Any]:
        return normalize(old_data)


def _history(data: Any) -> dict[str, list[dict[str, Any]]]:
    """Stored versions → only entries that are still valid (a broken one is dropped, not fatal)."""
    out: dict[str, list[dict[str, Any]]] = {}
    if not isinstance(data, dict):
        return out
    for fid, versions in data.items():
        if not isinstance(versions, list):
            continue
        for v in versions:
            try:
                entry = {
                    "rev": int(v["rev"]),
                    "saved_at": str(v["saved_at"]),
                    "deleted": bool(v.get("deleted", False)),
                    "floor": valid_floor(v["floor"]),
                }
            except (KeyError, TypeError, ValueError, vol.Invalid):
                continue
            out.setdefault(str(fid), []).append(entry)
    return out


def summary(version: dict[str, Any]) -> dict[str, Any]:
    """A version without its plan – what the history list shows."""
    floor = version["floor"]
    return {
        "rev": version["rev"],
        "saved_at": version["saved_at"],
        "deleted": version["deleted"],
        "areas": len(floor["areas"]),
        "pins": len(floor["pins"]),
    }


class FloorPlans:
    """The floor plan store of the installation (one, independent of the config entry), with its versions."""

    def __init__(self, hass: HomeAssistant) -> None:
        self._store = _Store(hass, STORAGE_VERSION, STORAGE_KEY)
        self._history_store: Store[dict[str, Any]] = Store(hass, STORAGE_VERSION, HISTORY_KEY)
        self.data: dict[str, Any] = empty_map()
        self.history: dict[str, list[dict[str, Any]]] = {}

    async def async_load(self) -> None:
        self.data = normalize(await self._store.async_load())
        self.history = _history(await self._history_store.async_load())

    def rev(self, floor_id: str) -> int:
        """Number of the latest version of a floor (0: none yet)."""
        versions = self.history.get(floor_id)
        return versions[-1]["rev"] if versions else 0

    def revs(self) -> dict[str, int]:
        return {fid: self.rev(fid) for fid in self.history}

    def _add_version(self, floor_id: str, floor: dict[str, Any], *, deleted: bool = False) -> bool:
        versions = self.history.setdefault(floor_id, [])
        if versions and not deleted and not versions[-1]["deleted"] and versions[-1]["floor"] == floor:
            return False  # nothing changed
        versions.append(
            {
                "rev": self.rev(floor_id) + 1,
                "saved_at": dt_util.utcnow().isoformat(timespec="seconds"),
                "deleted": deleted,
                "floor": copy.deepcopy(floor),
            }
        )
        del versions[:-MAX_VERSIONS]
        return True

    async def async_save_floor(self, floor_id: str, floor: Any) -> dict[str, Any]:
        valid = valid_floor(floor)
        previous = self.data["floors"].get(floor_id)
        if previous is not None and not self.history.get(floor_id):
            self._add_version(floor_id, previous)  # a plan from before versions existed: keep it as version 1
        self.data["floors"][floor_id] = valid
        await self._store.async_save(self.data)
        if self._add_version(floor_id, valid):
            await self._history_store.async_save(self.history)
        return copy.deepcopy(valid)

    async def async_delete_floor(self, floor_id: str) -> bool:
        floor = self.data["floors"].pop(floor_id, None)
        if floor is None:
            return False
        await self._store.async_save(self.data)
        self._add_version(floor_id, floor, deleted=True)
        await self._history_store.async_save(self.history)
        return True

    def versions(self, floor_id: str) -> list[dict[str, Any]]:
        """The versions of a floor, newest first, without their plans."""
        return [summary(v) for v in reversed(self.history.get(floor_id, []))]

    def version(self, floor_id: str, rev: int) -> dict[str, Any] | None:
        found = next((v for v in self.history.get(floor_id, []) if v["rev"] == rev), None)
        return copy.deepcopy(found) if found else None

    def samples(self, device: str | None = None, floor_id: str | None = None) -> list[dict[str, Any]]:
        return [
            copy.deepcopy(s)
            for s in self.data["samples"]
            if (device is None or s["device"] == device) and (floor_id is None or s["floor_id"] == floor_id)
        ]

    async def async_add_sample(self, sample: Any) -> dict[str, Any]:
        valid = valid_sample(sample)
        self.data["samples"].append(valid)
        await self._store.async_save(self.data)
        return copy.deepcopy(valid)

    async def async_delete_sample(self, sample_id: str) -> bool:
        before = len(self.data["samples"])
        self.data["samples"] = [s for s in self.data["samples"] if s["id"] != sample_id]
        if len(self.data["samples"]) == before:
            return False
        await self._store.async_save(self.data)
        return True

    def snapshot(self) -> dict[str, Any]:
        return copy.deepcopy(self.data)
