"""One evaluation: signals in, result out. Called on every relevant state change and on a timer."""

from __future__ import annotations

from .areas import evaluate_areas
from .fingerprint import RoomGuess
from .frigate import FrigateTracker
from .hints import hints
from .learning import Learner
from .model import Kind, Result, Setup, Signal, StrangerResult
from .nuki import NukiEvents
from .patterns import guests, house, strangers
from .persons import PersonLocator
from .protect import DetectionHold, plate_objects


class Engine:
    def __init__(self, setup: Setup) -> None:
        self.setup = setup
        self.locator = PersonLocator()
        self.learner = Learner()
        self.frigate = FrigateTracker()
        self.detections = DetectionHold()
        self.nuki = NukiEvents()
        self._strangers: StrangerResult | None = None
        self.fingerprints: dict[str, RoomGuess] = {}  # person id → Bluetooth fingerprint room (set by the caller)

    def entrances(self, signals: dict[str, Signal]) -> list[Signal]:
        doors = [s for s in signals.values() if s.kind is Kind.DOOR and s.available]
        if self.setup.entrances:
            return [d for d in doors if d.entity_id in self.setup.entrances]
        return [d for d in doors if not self.setup.is_outside(d.area)]

    def evaluate(self, signals: dict[str, Signal], now: float, guest_mode: bool = False) -> Result:
        setup = self.setup
        signals = self.detections.apply(signals, now, setup.timings.detection_hold)
        signals = {**signals, **self.nuki.signals(now, setup.timings.lock_ttl, setup.lock_names)}
        tracked = self.frigate.active(now) + plate_objects(signals, now, setup.timings.plate_ttl)
        doors = self.entrances(signals)
        res = Result(at=now)
        for p in setup.persons:
            res.persons[p.id] = self.locator.locate(
                p, signals, doors, tracked, setup, now, self.learner.likelihood, self.fingerprints.get(p.id)
            )
        res.areas = evaluate_areas(setup, signals, res.persons, tracked, now)
        res.guests = guests(setup, signals, res.persons, res.areas, tracked, guest_mode, now)
        res.strangers = strangers(setup, signals, res.persons, tracked, self._strangers, now)
        self._strangers = res.strangers
        res.house = house(setup, res.persons, res.areas, res.guests)
        others = guest_mode or bool(res.guests.visitors) or "guest_wifi" in res.guests.estimates
        self.learner.observe(setup, signals, res.persons, doors, others, now)
        res.suggestions = hints(setup, signals, self.learner.dismissed, now) + self.learner.suggestions(setup, now)
        return res
