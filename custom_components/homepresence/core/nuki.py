"""Nuki smart locks over their own MQTT interface – who unlocked with the keypad (code or fingerprint).

Nuki's MQTT discovery gives Home Assistant a lock without `changed_by`. Who it was only comes live, not retained, on
`nuki/<lock id>/lockActionEvent` as `<action>,<trigger>,<auth id>,<code id>,<extra>`:

- `action` 1 unlock · 2 lock · 3 unlatch · 4 lock 'n' go · 5 lock 'n' go with unlatch
- `auth id` is the keypad (not the person); `code id` is the keypad code or fingerprint – 0 = not assigned
- `extra` names the method for keypad actions (1 code, 2 fingerprint)

An unlock with a code id becomes a lock signal with `changed_by = "<lock id>:<code id>"`, matched against the
person's lock users (`<code id>` for every lock, or `<lock id>:<code id>` for one lock). Code ids are kept in memory
only, for `lock_ttl`.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

from .model import Kind, Signal

OPENING = frozenset({1, 3, 5})  # unlock, unlatch, lock 'n' go with unlatch
TOPIC_SUFFIX = "lockActionEvent"


@dataclass(frozen=True, slots=True)
class KeypadUnlock:
    lock: str
    code: str
    method: str  # code · fingerprint · keypad
    at: float


def _int(x: str) -> int | None:
    try:
        return int(x.strip())
    except ValueError:
        return None


class NukiEvents:
    def __init__(self) -> None:
        self._last: dict[str, KeypadUnlock] = {}  # lock id → last keypad unlock with a known code

    def handle(self, lock: str, payload: str, now: float) -> bool:
        """One `lockActionEvent`; True when it was a keypad unlock by an assigned code or finger."""
        parts = [_int(p) for p in payload.split(",")]
        if len(parts) < 4 or parts[0] not in OPENING or not parts[3]:
            return False
        extra = parts[4] if len(parts) > 4 else None
        method = {1: "code", 2: "fingerprint"}.get(extra or 0, "keypad")
        self._last[lock] = KeypadUnlock(lock=lock, code=str(parts[3]), method=method, at=now)
        return True

    def signals(self, now: float, ttl: float, names: Mapping[str, str] | None = None) -> dict[str, Signal]:
        """Recent keypad unlocks as lock signals; `names` maps a Nuki lock id to its HA lock entity (for reasons)."""
        out: dict[str, Signal] = {}
        for lock, u in list(self._last.items()):
            if now - u.at > ttl:
                del self._last[lock]
                continue
            label = (names or {}).get(lock.upper(), lock)
            eid = f"{label} ({u.method})"
            out[eid] = Signal(eid, Kind.LOCK, "unlocked", u.at, attrs={"changed_by": f"{lock}:{u.code}"})
        return out


def lock_user_match(value: str, users: tuple[str, ...]) -> bool:
    """`changed_by` of a lock against the person's lock users; a Nuki `<lock>:<code>` also matches a bare `<code>`."""
    if not value:
        return False
    mine = {u.strip().upper() for u in users}
    v = value.strip().upper()
    return v in mine or (":" in v and v.partition(":")[2] in mine)
