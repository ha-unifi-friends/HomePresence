"""Room by Bluetooth fingerprint: the live RSSI of a device compared with samples recorded in each room.

A sample is "standing here, the scanners heard the device like this" (median RSSI per scanner). The live vector of a
device is classified by weighted kNN (k = 3, weight 1/d) over the samples; the area with the largest weight wins, its
share of the weight is the confidence. A change of room counts only after `confirm` equal results in a row (or at
once when the result is very sure) – Bluetooth jumps between rooms otherwise.

Bermuda stays the fallback: for areas nobody has calibrated (the device may be in one of them – kNN cannot know it)
and whenever the fingerprint is not sure enough.
"""

from __future__ import annotations

import math
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field

FINGERPRINT = "fingerprint"  # source name of a room found by fingerprint
MISSING_DBM = -100.0  # a scanner that does not hear the device
K = 3
CONFIRM = 2  # equal results in a row before the room changes
SURE = 0.9  # a result this sure changes the room at once
MIN_CONFIDENCE = 0.5  # below: the fingerprint says nothing, Bermuda decides
MIN_WEIGHT_DB = 0.5  # distances below this count as this (an exact match must not weigh infinitely)
MAX_DISTANCE_DB = 20.0  # nearest sample farther than this: the device is somewhere nobody calibrated
STEP_S = 5.0  # two results count as two confirmations only this far apart (evaluations come up to once a second)


@dataclass(frozen=True, slots=True)
class Sample:
    id: str
    area: str
    rssi: Mapping[str, float]  # scanner source → median RSSI


@dataclass(frozen=True, slots=True)
class Neighbour:
    sample: str
    area: str
    distance: float


@dataclass(frozen=True, slots=True)
class Guess:
    area: str | None
    confidence: float  # 0 … 1
    neighbours: tuple[Neighbour, ...] = ()


@dataclass(slots=True)
class RoomGuess:
    """The (stable) fingerprint result of one device, as the person locator uses it."""

    area: str | None  # stable room (None: nothing yet)
    confidence: float
    latest: Guess
    pending: str | None = None  # a different room the last result(s) pointed to
    calibrated: frozenset[str] = field(default_factory=frozenset)  # areas with samples

    def room(self, fallback: str | None) -> str | None:
        """The room to use: the fingerprint, unless Bermuda points to an area without samples or it is unsure."""
        if self.area is None or self.confidence < MIN_CONFIDENCE:
            return None
        if fallback is not None and fallback not in self.calibrated:
            return None
        return self.area


def distance(a: Mapping[str, float], b: Mapping[str, float]) -> float | None:
    """Euclidean distance in dB over the scanners at least one of the two hears (missing = -100 dBm)."""
    keys = set(a) | set(b)
    if not keys:
        return None
    return math.sqrt(sum((a.get(k, MISSING_DBM) - b.get(k, MISSING_DBM)) ** 2 for k in keys))


def classify(live: Mapping[str, float], samples: Iterable[Sample], k: int = K) -> Guess:
    """Weighted kNN: the k nearest samples vote for their area with weight 1/d."""
    if not live:
        return Guess(None, 0.0)
    near = sorted(
        (Neighbour(s.id, s.area, d) for s in samples if (d := distance(live, s.rssi)) is not None),
        key=lambda n: n.distance,
    )[:k]
    if not near or near[0].distance > MAX_DISTANCE_DB:
        return Guess(None, 0.0, tuple(near))
    votes: dict[str, float] = {}
    for n in near:
        votes[n.area] = votes.get(n.area, 0.0) + 1.0 / max(n.distance, MIN_WEIGHT_DB)
    area = max(votes, key=lambda a: votes[a])
    return Guess(area, round(votes[area] / sum(votes.values()), 3), tuple(near))


class FingerprintRooms:
    """Per device: the stable fingerprint room with hysteresis."""

    def __init__(self, confirm: int = CONFIRM, sure: float = SURE, step_s: float = STEP_S) -> None:
        self.confirm = max(1, confirm)
        self.sure = sure
        self.step_s = step_s
        # key → (stable, candidate, count, time of the last counted result)
        self._state: dict[str, tuple[str | None, str | None, int, float]] = {}

    def update(self, key: str, live: Mapping[str, float], samples: list[Sample], now: float = 0.0) -> RoomGuess:
        calibrated = frozenset(s.area for s in samples)
        guess = classify(live, samples)
        stable, cand, count, last = self._state.get(key, (None, None, 0, float("-inf")))
        if guess.area is None or guess.confidence < MIN_CONFIDENCE:
            cand, count = None, 0  # an unsure result breaks a row of equal ones
        elif guess.area == stable:
            cand, count = None, 0
        elif stable is None or guess.confidence >= self.sure:
            stable, cand, count = guess.area, None, 0
        elif guess.area != cand:
            cand, count, last = guess.area, 1, now
        elif now - last >= self.step_s:  # the same result read again a moment later is no new confirmation
            count, last = count + 1, now
        if cand is not None and count >= self.confirm:
            stable, cand, count = cand, None, 0
        self._state[key] = (stable, cand, count, last)
        conf = guess.confidence if guess.area == stable else 0.0
        return RoomGuess(stable, conf, guess, cand, calibrated)

    def forget(self, keep: Iterable[str]) -> None:
        keep = set(keep)
        for key in [k for k in self._state if k not in keep]:
            del self._state[key]
