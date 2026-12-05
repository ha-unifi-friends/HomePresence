"""Set-up hints: things in the configuration that keep HomePresence from seeing well. Shown as suggestions.

- **no_area** – a motion, presence or door sensor or a camera ("person detected", person count) without an area (on
  the entity or its device): it cannot place anybody, so it is not used.
- **no_local_tracker** – a household member with GPS only: add a Wi-Fi tracker (router) or a Bluetooth tracker
  (Private BLE Device with the phone's IRK) for a reliable "home" and, with Bermuda, the room.
- **stale_tracker** – a tracker of a person that has not reported for a day (a laptop, an old phone): it now counts
  much less; remove it from the person if it is not carried along.
"""

from __future__ import annotations

from .model import Kind, Setup, Signal, Suggestion

STALE_HINT_S = 24 * 3600.0
_AREA_KINDS = (Kind.MOTION, Kind.PRESENCE, Kind.DOOR, Kind.CAMERA)


def hints(setup: Setup, signals: dict[str, Signal], dismissed: set[str], now: float) -> list[Suggestion]:
    out: list[Suggestion] = []

    def add(s: Suggestion) -> None:
        if ":".join(x for x in (s.kind, s.entity_id, s.person) if x) not in dismissed:
            out.append(s)

    for s in sorted(signals.values(), key=lambda x: x.entity_id):
        if s.kind in _AREA_KINDS and setup.signal_area(s) is None and s.available and s.entity_id not in setup.ignored:
            add(Suggestion("no_area", s.entity_id, detail="give it (or its device) an area – otherwise not used"))

    for p in setup.persons:
        kinds = {signals[e].kind for e in p.trackers if e in signals}
        if p.household and Kind.GPS in kinds and not kinds & {Kind.ROUTER, Kind.BLE}:
            add(
                Suggestion(
                    "no_local_tracker",
                    f"person.{p.id}",
                    p.id,
                    "GPS only – add a Wi-Fi tracker or Private BLE Device (IRK) for a reliable 'home'",
                )
            )
        for e in p.trackers:
            s = signals.get(e)
            if s is not None and s.available and now - s.reported_at > STALE_HINT_S:
                hours = int((now - s.reported_at) // 3600)
                add(
                    Suggestion(
                        "stale_tracker", e, p.id, f"no update for {hours} h – counts less; remove if not carried"
                    )
                )
    return out
