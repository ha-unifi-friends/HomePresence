"""Person objects from Frigate's MQTT topic `<prefix>/events`.

Frigate sends `new`, `update` and `end` with a `before` and an `after` object. We keep only persons and only what
presence needs: camera, current zones, the recognised face (`sub_label`) and when the object was first and last seen.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from .model import TrackedPerson

STALE_AFTER = 600.0  # safety net for a lost `end` message; stationary objects send few updates


def _face(after: Mapping[str, Any], min_score: float) -> str | None:
    sub = after.get("sub_label")
    if isinstance(sub, (list, tuple)) and sub:
        name, score = sub[0], (sub[1] if len(sub) > 1 else None)
        if isinstance(score, (int, float)) and score < min_score:
            return None
        return str(name) if name else None
    if isinstance(sub, str) and sub:
        return sub
    return None


class FrigateTracker:
    def __init__(self, min_face_score: float = 0.0) -> None:
        self.min_face_score = min_face_score
        self._objects: dict[str, TrackedPerson] = {}

    def handle(self, event: Mapping[str, Any], now: float) -> None:
        after = event.get("after") or {}
        if after.get("label") != "person":
            return
        oid = str(after.get("id") or "")
        if not oid:
            return
        if event.get("type") == "end" or after.get("end_time"):
            self._objects.pop(oid, None)
            return
        if after.get("false_positive"):
            return
        old = self._objects.get(oid)
        face = _face(after, self.min_face_score) or (old.face if old else None)
        self._objects[oid] = TrackedPerson(
            id=oid,
            camera=str(after.get("camera") or ""),
            zones=tuple(str(z) for z in (after.get("current_zones") or ())),
            face=face,
            first_seen=old.first_seen if old else float(after.get("start_time") or now),
            last_seen=now,
        )

    def active(self, now: float) -> list[TrackedPerson]:
        for oid in [k for k, v in self._objects.items() if now - v.last_seen > STALE_AFTER]:
            del self._objects[oid]
        return list(self._objects.values())
