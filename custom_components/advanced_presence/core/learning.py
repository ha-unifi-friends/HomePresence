"""Auto patterns: what the integration learns by itself, only from facts, never from its own guesses.

1. **Noisy sensors** – motion/presence that fires while the house has been confirmed empty for a while (everybody
   away by GPS/Wi-Fi, no guests, no entry) is a pet, a robot or a draft. After `NOISY_HITS` such hits the sensor is
   suggested as noisy; once accepted it no longer counts for "house occupied" and guests.
2. **Device belongs to a person** – a Wi-Fi or Bluetooth tracker nobody is assigned to that comes and goes together
   with one person (≥ `MATCH_MIN` transitions, ≥ `MATCH_RATIO` of them within `MATCH_WINDOW`) is suggested as that
   person's device.
3. **Stationary device** – a tracker that has been home for `STATIONARY_DAYS` without ever leaving (TV, speaker,
   the neighbour's phone behind the wall) is suggested as "not a person".

Suggestions only – the owner decides. The learned data is a small dict that the integration stores.
"""

from __future__ import annotations

from .model import AWAY, Kind, PersonResult, Setup, Signal, Suggestion

NOISY_HITS = 3
MATCH_MIN = 5
MATCH_RATIO = 0.8
MATCH_WINDOW = 300.0
STATIONARY_DAYS = 14
KEEP_TRANSITIONS = 30


class Learner:
    def __init__(self) -> None:
        self.noise: dict[str, int] = {}  # entity → hits while confirmed empty
        self.tracker_moves: dict[str, list[tuple[float, bool]]] = {}  # tracker → (time, home?)
        self.person_moves: dict[str, list[tuple[float, bool]]] = {}  # person → (time, home?)
        self.home_since: dict[str, float] = {}  # tracker → home continuously since
        self.dismissed: set[str] = set()  # "kind:entity[:person]" the owner said no to
        self._seen_change: dict[str, float] = {}
        self._last_state: dict[str, bool] = {}
        self._empty_since: float | None = None

    # ------------------------------------------------------------------------------------------- observe
    def observe(
        self,
        setup: Setup,
        signals: dict[str, Signal],
        persons: dict[str, PersonResult],
        doors: list[Signal],
        others_present: bool,
        now: float,
    ) -> None:
        # confirmed empty: every household member away (nobody unknown), no visitors / guest devices / guest mode,
        # no entrance door since – for a while. The activity we judge must not decide this, so no house state here.
        household = [p for p in persons.values() if p.household]
        empty = bool(household) and all(p.state == AWAY for p in household) and not others_present
        if empty and self._empty_since is not None and any(d.changed > self._empty_since for d in doors):
            empty = False  # somebody came in (cleaner, a child without phone …)
        if not empty:
            self._empty_since = None
        elif self._empty_since is None:
            self._empty_since = now
        settled = self._empty_since is not None and now - self._empty_since >= setup.timings.empty_settle

        assigned = {e for p in setup.persons for e in p.trackers}
        for s in signals.values():
            if s.kind in (Kind.MOTION, Kind.PRESENCE) and s.on and s.changed > self._seen_change.get(s.entity_id, 0):
                self._seen_change[s.entity_id] = s.changed
                if settled and not setup.is_outside(s.area):
                    self.noise[s.entity_id] = self.noise.get(s.entity_id, 0) + 1
            if s.kind in (Kind.ROUTER, Kind.BLE) and s.entity_id not in assigned and s.available:
                home = s.state == "home"
                if self._last_state.get(s.entity_id) is not home:
                    first = s.entity_id not in self._last_state  # first look after a start: keep what was stored
                    if not first:
                        _push(self.tracker_moves.setdefault(s.entity_id, []), (now, home))
                    self._last_state[s.entity_id] = home
                    if not home:
                        self.home_since.pop(s.entity_id, None)
                    elif not first or s.entity_id not in self.home_since:
                        self.home_since[s.entity_id] = now

        for p in persons.values():
            key = f"person:{p.id}"
            home = p.state != AWAY  # arriving and leaving belong to the "here" side, like a tracker in reach
            if p.state == "unknown":
                continue
            if self._last_state.get(key) is not home:
                if key in self._last_state:
                    _push(self.person_moves.setdefault(p.id, []), (now, home))
                self._last_state[key] = home

    # ------------------------------------------------------------------------------------------- suggest
    def suggestions(self, setup: Setup, now: float) -> list[Suggestion]:
        out: list[Suggestion] = []
        for e, hits in sorted(self.noise.items()):
            if hits >= NOISY_HITS and e not in setup.ignored and f"noisy:{e}" not in self.dismissed:
                out.append(Suggestion("noisy", e, detail=f"{hits}× active while the house was empty"))
        for e, moves in sorted(self.tracker_moves.items()):
            if len(moves) < MATCH_MIN:
                continue
            best, best_ratio = None, 0.0
            for pid, pm in self.person_moves.items():
                hits = sum(1 for t, h in moves if any(h == ph and abs(t - pt) <= MATCH_WINDOW for pt, ph in pm))
                ratio = hits / len(moves)
                if ratio > best_ratio:
                    best, best_ratio = pid, ratio
            if best and best_ratio >= MATCH_RATIO and f"belongs_to:{e}:{best}" not in self.dismissed:
                out.append(Suggestion("belongs_to", e, best, f"{round(best_ratio * 100)} % of {len(moves)} moves"))
        for e, since in sorted(self.home_since.items()):
            if now - since >= STATIONARY_DAYS * 86400 and f"stationary:{e}" not in self.dismissed:
                out.append(Suggestion("stationary", e, detail=f"home for {int((now - since) // 86400)} days"))
        return out

    def dismiss(self, kind: str, entity_id: str, person: str | None = None) -> None:
        self.dismissed.add(":".join(x for x in (kind, entity_id, person) if x))
        if kind == "noisy":
            self.noise.pop(entity_id, None)

    # ------------------------------------------------------------------------------------------- persistence
    def dump(self) -> dict:
        return {
            "noise": self.noise,
            "tracker_moves": self.tracker_moves,
            "person_moves": self.person_moves,
            "home_since": self.home_since,
            "dismissed": sorted(self.dismissed),
        }

    def load(self, data: dict | None) -> None:
        data = data or {}
        self.noise = {str(k): int(v) for k, v in (data.get("noise") or {}).items()}
        self.tracker_moves = {
            k: [(float(t), bool(h)) for t, h in v] for k, v in (data.get("tracker_moves") or {}).items()
        }
        self.person_moves = {
            k: [(float(t), bool(h)) for t, h in v] for k, v in (data.get("person_moves") or {}).items()
        }
        self.home_since = {k: float(v) for k, v in (data.get("home_since") or {}).items()}
        self.dismissed = set(data.get("dismissed") or [])


def _push(lst: list, item: tuple) -> None:
    lst.append(item)
    del lst[:-KEEP_TRANSITIONS]
