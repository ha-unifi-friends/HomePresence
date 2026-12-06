"""Probability in % – how sure we are that a person is at home, and that the shown state is right.

Every source gives a **likelihood ratio** (LR): how much more likely its current reading is when the person is at
home than when away. The ratios are multiplied on the odds of a neutral prior (50 %), the result is clamped to
1–99 %. Defaults below; once a source has enough facts behind it, its learned ratio is used instead
(see learning.py – "how reliable is this tracker").

| Source | says home | says away |
|---|---|---|
| Wi-Fi (router) | × 20 | × 0.25 (phones drop Wi-Fi when sleeping) |
| Bluetooth | × 10 | × 0.5 |
| GPS | × 8 (× 3 when accuracy > 100 m) | × 0.07 (× 0.02 farther than 5 km) |
| Room sensor (Bermuda) | × 25 | × 0.6 |
| Face on an inside camera | × (1 + 60 · score) | – |
| Own code at the lock | × 15 | – |
| Face / own car outside | × 2 (on the property, not inside yet) | – |
"""

from __future__ import annotations

import math

from .model import Kind

PRIOR = 0.5
LR_DEFAULT: dict[tuple[Kind, bool], float] = {
    (Kind.ROUTER, True): 20.0,
    (Kind.ROUTER, False): 0.25,
    (Kind.BLE, True): 10.0,
    (Kind.BLE, False): 0.5,
    (Kind.GPS, True): 8.0,
    (Kind.GPS, False): 0.07,
    (Kind.ROOM, True): 25.0,
    (Kind.ROOM, False): 0.6,
}
LR_GPS_INACCURATE = 3.0
LR_GPS_FAR = 0.02
LR_LOCK = 15.0
LR_OUTSIDE = 2.0
# how sure the room is, given the person is at home: face on a camera, room sensor (Bermuda), strongest scanner
ROOM_SURE = {"face": 0.95, "fingerprint": 0.85, "room": 0.8, "ble_source": 0.6}


def lr_face(score: float | None) -> float:
    return 1.0 + 60.0 * (score if score is not None else 0.8)


def combine(lrs: list[float], prior: float = PRIOR) -> float | None:
    """Odds × every ratio → probability (0.01–0.99). None without any evidence."""
    if not lrs:
        return None
    log_odds = math.log(prior / (1 - prior)) + sum(math.log(max(1e-6, x)) for x in lrs)
    p = 1 / (1 + math.exp(-log_odds))
    return min(0.99, max(0.01, p))


def pct(p: float | None) -> int | None:
    return None if p is None else round(p * 100)
