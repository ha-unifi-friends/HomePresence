"""UniFi Protect – "person detected" held over short gaps, licence plates from vehicle events.

- **Person detected** (`binary_sensor.*_person_detected`) is on only while Protect's detection event lasts (often
  10–70 s), and the whole integration drops out for a few seconds on a reconnect. Both would free an area
  although somebody is still there. `DetectionHold` keeps an on/off camera signal on for `detection_hold` after it
  ended or became unavailable – but only after it was seen on: an "off" after a restart never counts.
- **Licence plates** come as an event entity (`event.*_vehicle`): the state is the time of the last event, the
  attributes carry `license_plate`, a `confidence` 0–100 and OCR alternatives (`attributes.matchedName`,
  `attributes.topKCandidate`). `plate_objects` turns recent events into car objects like Frigate's.

Plates are kept in memory only and never written anywhere.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, replace
from datetime import datetime
from typing import Any

from .model import Kind, Signal, TrackedObject

CANDIDATE_MIN = 0.85  # OCR alternatives with at least this confidence (0–1) may match a plate


@dataclass(slots=True)
class _Detection:
    since: float  # when the detection started
    ended: float | None = None  # when it ended or dropped out; None = still on


class DetectionHold:
    def __init__(self) -> None:
        self._seen: dict[str, _Detection] = {}

    def apply(self, signals: dict[str, Signal], now: float, hold: float) -> dict[str, Signal]:
        """The signals, with on/off camera signals that ended less than `hold` ago still on."""
        out = signals
        for eid, s in signals.items():
            if s.kind is not Kind.CAMERA or s.state not in ("on", "off") and s.available:
                continue  # person counts (numbers) are steady by themselves
            d = self._seen.get(eid)
            if s.state == "on":
                if d is None or d.ended is not None:
                    self._seen[eid] = _Detection(since=s.changed)
                continue
            if d is None:
                continue
            if d.ended is None:
                d.ended = s.changed
            if now - d.ended <= hold:
                if out is signals:
                    out = dict(signals)
                out[eid] = replace(s, state="on", changed=d.since)
            elif s.state == "off":
                del self._seen[eid]
        return out


def _time(value: str) -> float | None:
    try:
        return datetime.fromisoformat(value).timestamp()
    except (TypeError, ValueError):
        return None


def _score(value: Any) -> float | None:
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        return None
    return float(value) / 100 if value > 1 else float(value)


def _candidates(attrs: Mapping[str, Any]) -> tuple[str, ...]:
    extra = attrs.get("attributes")
    if not isinstance(extra, Mapping):
        return ()
    out = [extra.get("matchedName")]
    for c in extra.get("topKCandidate") or ():
        if isinstance(c, Mapping) and (_score(c.get("confidence")) or 0.0) >= CANDIDATE_MIN:
            out.append(c.get("name"))
    return tuple(dict.fromkeys(str(x) for x in out if x))


def plate_objects(signals: dict[str, Signal], now: float, ttl: float) -> list[TrackedObject]:
    """Cars with a recognised plate from vehicle events of the last `ttl` seconds."""
    out = []
    for s in signals.values():
        if s.kind is not Kind.PLATE or not (plate := s.attrs.get("license_plate")):
            continue
        at = _time(s.state)  # the event's own time – last_changed is reset by a restart
        if at is None or not -60 <= now - at <= ttl:
            continue
        out.append(
            TrackedObject(
                id=f"{s.entity_id}:{s.attrs.get('event_id') or at}",
                label="car",
                camera=s.entity_id,
                zones=(),
                face=None,
                score=_score(s.attrs.get("confidence")),
                plate=str(plate),
                first_seen=at,
                last_seen=at,
                candidates=_candidates(s.attrs),
            )
        )
    return out
