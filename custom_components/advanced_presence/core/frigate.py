"""Frigate objects from MQTT – persons (with faces) and cars (with licence plates).

Two topics are read:
- `<prefix>/events` – `new` / `update` / `end` with an `after` object: camera, current zones, `sub_label`
  (recognised face, or the name of a known plate on a car) and `recognized_license_plate`.
- `<prefix>/tracked_object_update` – Frigate 0.16+ sends recognition results as they come: `type: face` with
  `name` and `score`, `type: lpr` with `plate`, `name` and `score`.

Only what presence needs is kept, in memory only.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import replace
from typing import Any

from .model import TrackedObject

STALE_AFTER = 600.0  # safety net for a lost `end` message; stationary objects send few updates
LABELS = frozenset({"person", "car"})


def _name_score(sub: Any) -> tuple[str | None, float | None]:
    if isinstance(sub, (list, tuple)) and sub:
        score = sub[1] if len(sub) > 1 and isinstance(sub[1], (int, float)) else None
        return (str(sub[0]) if sub[0] else None), score
    if isinstance(sub, str) and sub:
        return sub, None
    return None, None


def _plate(v: Any) -> str | None:
    if isinstance(v, (list, tuple)) and v:
        v = v[0]
    return str(v) if v else None


class FrigateTracker:
    def __init__(self, min_score: float = 0.0) -> None:
        self.min_score = min_score
        self._objects: dict[str, TrackedObject] = {}

    # ---------------------------------------------------------------------------------- <prefix>/events
    def handle(self, event: Mapping[str, Any], now: float) -> None:
        after = event.get("after") or {}
        label = after.get("label")
        oid = str(after.get("id") or "")
        if label not in LABELS or not oid:
            return
        if event.get("type") == "end" or after.get("end_time"):
            self._objects.pop(oid, None)
            return
        if after.get("false_positive"):
            return
        old = self._objects.get(oid)
        name, score = _name_score(after.get("sub_label"))
        if score is not None and score < self.min_score:
            name, score = None, None
        face = name if label == "person" else None
        plate = (name or _plate(after.get("recognized_license_plate"))) if label == "car" else None
        self._objects[oid] = TrackedObject(
            id=oid,
            label=label,
            camera=str(after.get("camera") or ""),
            zones=tuple(str(z) for z in (after.get("current_zones") or ())),
            face=face or (old.face if old else None),
            score=score if (face or plate) else (old.score if old else None),
            plate=plate or (old.plate if old else None),
            first_seen=old.first_seen if old else float(after.get("start_time") or now),
            last_seen=now,
        )

    # ---------------------------------------------------------------------- <prefix>/tracked_object_update
    def handle_update(self, msg: Mapping[str, Any], now: float) -> None:
        kind, oid = msg.get("type"), str(msg.get("id") or "")
        if kind not in ("face", "lpr") or not oid:
            return
        score = msg.get("score") if isinstance(msg.get("score"), (int, float)) else None
        if score is not None and score < self.min_score:
            return
        old = self._objects.get(oid) or TrackedObject(
            id=oid,
            label="person" if kind == "face" else "car",
            camera=str(msg.get("camera") or ""),
            zones=(),
            face=None,
            score=None,
            plate=None,
            first_seen=float(msg.get("timestamp") or now),
            last_seen=now,
        )
        if kind == "face" and msg.get("name"):
            self._objects[oid] = replace(old, face=str(msg["name"]), score=score, last_seen=now)
        elif kind == "lpr" and (msg.get("name") or msg.get("plate")):
            plate = str(msg.get("name") or _plate(msg.get("plate")))
            self._objects[oid] = replace(old, plate=plate, score=score, last_seen=now)

    # --------------------------------------------------------------------------------------------- read
    def active(self, now: float) -> list[TrackedObject]:
        for oid in [k for k, v in self._objects.items() if now - v.last_seen > STALE_AFTER]:
            del self._objects[oid]
        return list(self._objects.values())
