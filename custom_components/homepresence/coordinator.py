"""Runs the core: on every relevant state change (debounced), on a timer, on Frigate and Nuki MQTT events.

If an evaluation fails, the coordinator marks the update as failed and **every entity becomes unavailable** – no
value is ever left standing that nobody checks any more. Unloading the integration does the same.
"""

from __future__ import annotations

import json
import logging
import time
from collections.abc import Callable
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EVENT_STATE_CHANGED
from homeassistant.core import CALLBACK_TYPE, Event, HomeAssistant, callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.debounce import Debouncer
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.start import async_at_started
from homeassistant.helpers.storage import Store
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from . import repairs
from .ble import address_of, rssi
from .const import (
    CONF_FP_CONFIRM,
    CONF_FRIGATE_PREFIX,
    CONF_GUEST_WIFI,
    DEFAULT_FP_CONFIRM,
    DEFAULT_FRIGATE_PREFIX,
    DOMAIN,
    SAVE_DELAY,
    UPDATE_INTERVAL,
)
from .core import Engine, Result
from .core.fingerprint import FINGERPRINT, FingerprintRooms, RoomGuess, Sample
from .core.nuki import TOPIC_SUFFIX as NUKI_EVENT
from .discovery import DOMAINS, EntityInfo, build_setup, entity_info, snapshot
from .explain import EVENT_CHANGE, changes
from .live import SIGNAL_LIVE, tracked_devices

LOGGER = logging.getLogger(__package__)

type PresenceConfigEntry = ConfigEntry[PresenceCoordinator]


class PresenceCoordinator(DataUpdateCoordinator[Result]):
    config_entry: PresenceConfigEntry

    def __init__(self, hass: HomeAssistant, entry: PresenceConfigEntry) -> None:
        super().__init__(
            hass,
            LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=UPDATE_INTERVAL,
            request_refresh_debouncer=Debouncer(hass, LOGGER, cooldown=1.0, immediate=True),
            always_update=True,
        )
        self.options: dict[str, Any] = dict(entry.options)
        self.info: dict[str, EntityInfo] = {}
        self.engine = Engine(build_setup(hass, self.options, {}))
        self.guest_mode = False
        self.areas_assigned: set[str] = set()  # areas whose occupancy sensor was put into its area once
        self._relevant: set[str] = set()
        self._unsubs: list[CALLBACK_TYPE] = []
        self._store: Store[dict[str, Any]] = Store(hass, 1, f"{DOMAIN}.{entry.entry_id}")
        self._ent_reg = er.async_get(hass)
        self.fp_rooms = FingerprintRooms(confirm=int(self.options.get(CONF_FP_CONFIRM, DEFAULT_FP_CONFIRM)))
        self.fp_info: dict[str, tuple[str, RoomGuess]] = {}  # person → (device, fingerprint result)

    # ------------------------------------------------------------------------------------------- lifecycle
    async def async_start(self) -> None:
        data = await self._store.async_load() or {}
        self.engine.learner.load(data.get("learning"))
        self.engine.locator.load(data.get("persons") or {})
        self.areas_assigned = set(data.get("areas_assigned") or ())
        self._rebuild()
        self._unsubs.append(self.hass.bus.async_listen(EVENT_STATE_CHANGED, self._on_state, self._is_relevant))
        self._unsubs.append(self.hass.bus.async_listen(er.EVENT_ENTITY_REGISTRY_UPDATED, self._on_registry))
        await self._subscribe_frigate()
        self._unsubs.append(async_at_started(self.hass, self._on_started))

    @callback
    def _on_started(self, _hass: HomeAssistant) -> None:
        """Once Home Assistant runs, every entity exists – check the chosen ones (a callback: stays in the loop)."""
        repairs.async_check(self.hass, self.config_entry)

    @callback
    def async_unsubscribe(self) -> None:
        for unsub in self._unsubs:
            unsub()
        self._unsubs.clear()

    async def async_save(self) -> None:
        await self._store.async_save(self._dump())

    def _dump(self) -> dict[str, Any]:
        return {
            "learning": self.engine.learner.dump(),
            "persons": self.engine.locator.dump(),
            "areas_assigned": sorted(self.areas_assigned),
        }

    @callback
    def _rebuild(self) -> None:
        """Registry info and setup again – after changes to entities, devices or areas."""
        self.info = entity_info(self.hass)
        self.engine.setup = build_setup(self.hass, self.options, self.info)
        snap = snapshot(self.hass, self.info, self.options)
        self._relevant = set(snap) | set(self.options.get(CONF_GUEST_WIFI) or ())
        self._relevant |= {f"person.{p.id}" for p in self.engine.setup.persons}
        if self.hass.is_running:  # during start-up not every entity exists yet
            repairs.async_check(self.hass, self.config_entry)

    # ------------------------------------------------------------------------------------------- events
    @callback
    def _is_relevant(self, event_data: Any) -> bool:
        eid = event_data["entity_id"]
        if eid in self._relevant:
            return True
        # a new entity of a domain we read: take it in with the next rebuild – but never our own results
        if eid.split(".", 1)[0] not in DOMAINS or event_data.get("old_state") is not None:
            return False
        entry = self._ent_reg.async_get(eid)
        return entry is None or entry.platform != DOMAIN

    @callback
    def _on_state(self, event: Event) -> None:
        if event.data["entity_id"] not in self._relevant:
            self._rebuild()
        self.hass.async_create_task(self.async_request_refresh(), eager_start=True)

    @callback
    def _on_registry(self, _event: Event) -> None:
        self._rebuild()

    async def _subscribe_frigate(self) -> None:
        if "mqtt" not in self.hass.config.components:
            LOGGER.debug("MQTT not set up – Frigate events are not used (person count sensors still are)")
            return
        from homeassistant.components import mqtt  # noqa: PLC0415 – only when MQTT is there

        prefix = str(self.options.get(CONF_FRIGATE_PREFIX) or DEFAULT_FRIGATE_PREFIX).strip("/")

        def handler(update: bool) -> Callable[[Any], None]:
            @callback
            def on_message(msg: Any) -> None:
                try:
                    data = json.loads(msg.payload)
                except (TypeError, ValueError):
                    return
                if not isinstance(data, dict):
                    return
                if update:
                    self.engine.frigate.handle_update(data, time.time())
                else:
                    self.engine.frigate.handle(data, time.time())
                self.hass.async_create_task(self.async_request_refresh(), eager_start=True)

            return on_message

        try:
            self._unsubs.append(await mqtt.async_subscribe(self.hass, f"{prefix}/events", handler(False)))
            self._unsubs.append(await mqtt.async_subscribe(self.hass, f"{prefix}/tracked_object_update", handler(True)))
        except Exception as err:  # noqa: BLE001 – MQTT is optional
            LOGGER.warning("Could not subscribe to Frigate events: %s", err)

        @callback
        def on_nuki(msg: Any) -> None:
            """Nuki's own MQTT: who unlocked with the keypad (not retained, so only live)."""
            parts = str(msg.topic).split("/")
            payload = msg.payload.decode() if isinstance(msg.payload, bytes) else str(msg.payload)
            if len(parts) >= 3 and self.engine.nuki.handle(parts[-2], payload, time.time()):
                self.hass.async_create_task(self.async_request_refresh(), eager_start=True)

        try:
            self._unsubs.append(await mqtt.async_subscribe(self.hass, f"nuki/+/{NUKI_EVENT}", on_nuki))
        except Exception as err:  # noqa: BLE001 – MQTT is optional
            LOGGER.warning("Could not subscribe to Nuki lock events: %s", err)

    # ------------------------------------------------------------------------------------------- update
    @callback
    def async_update_listeners(self) -> None:
        super().async_update_listeners()
        async_dispatcher_send(self.hass, SIGNAL_LIVE)  # the floor plan card's live data

    def room_info(self, pid: str) -> dict[str, Any]:
        """How the room of a person was found: source, confidence and – with samples – the fingerprint."""
        p = self.data.persons.get(pid) if self.data else None
        if p is None or not p.area:
            return {}
        person = next((x for x in self.engine.setup.persons if x.id == pid), None)
        if FINGERPRINT in p.sources:
            src = FINGERPRINT
        elif any(s.startswith("face:") for s in p.sources):
            src = "camera"
        elif any(s.endswith("@scanner") for s in p.sources):
            src = "scanner"
        elif person and set(person.rooms) & set(p.sources):
            src = "bermuda"
        else:
            src = "other"
        out: dict[str, Any] = {"room_source": src}
        if pid in self.fp_info:
            device, g = self.fp_info[pid]
            out["fingerprint"] = {
                "device": device,
                "area_id": g.area,
                "confidence": g.confidence,
                "pending": g.pending,
                "nearest": [
                    {"sample": n.sample, "area_id": n.area, "distance_db": round(n.distance, 1)}
                    for n in g.latest.neighbours
                ],
            }
            if src == FINGERPRINT:
                out["room_confidence"] = g.confidence
        return out

    @callback
    def _update_fingerprints(self) -> None:
        """The room of every tracked device by its fingerprint – only where samples exist."""
        from .websocket import DATA_PLANS  # noqa: PLC0415 – the store lives with the floor plan

        store = self.hass.data.get(DATA_PLANS)
        raw = store.data["samples"] if store else []
        self.engine.fingerprints = {}
        self.fp_info = {}
        if not raw:
            return
        every = [Sample(s["id"], s["area_id"], {k: v["median"] for k, v in s["rssi"].items()}) for s in raw]
        own: dict[str, list[Sample]] = {}
        for s, sample in zip(raw, every, strict=True):
            own.setdefault(s["device"], []).append(sample)
        seen = []
        for d in tracked_devices(self.hass, self.engine.setup):
            live = rssi(self.hass, address_of(self.hass, d["entities"]))
            guess = self.fp_rooms.update(d["id"], live, own.get(d["id"]) or every, time.time())
            seen.append(d["id"])
            best = self.engine.fingerprints.get(d["person"])
            if guess.area and (best is None or guess.confidence > best.confidence):
                self.engine.fingerprints[d["person"]] = guess
                self.fp_info[d["person"]] = (d["id"], guess)
        self.fp_rooms.forget(seen)

    async def _async_update_data(self) -> Result:
        try:
            snap = snapshot(self.hass, self.info, self.options)
            self._update_fingerprints()
            result = self.engine.evaluate(snap, time.time(), self.guest_mode)
        except Exception as err:
            LOGGER.exception("Evaluation failed")
            raise UpdateFailed(f"evaluation failed: {err}") from err
        self._store.async_delay_save(self._dump, SAVE_DELAY)
        self._log_changes(result)
        return result

    @callback
    def _log_changes(self, result: Result) -> None:
        """One logbook line per changed state, saying why (see logbook.py)."""
        for domain, suffix, message in changes(self.data, result, self.engine.setup.areas):
            entity_id = self._ent_reg.async_get_entity_id(domain, DOMAIN, f"{self.config_entry.entry_id}_{suffix}")
            if entity_id:
                self.hass.bus.async_fire(EVENT_CHANGE, {"entity_id": entity_id, "message": message})
