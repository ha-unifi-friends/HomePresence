"""Live data for the floor plan card: persons, guests, areas and the tracked devices – pushed after every evaluation.

The card reads entity states (lights, windows …) from Home Assistant itself; this adds what only HomePresence knows.
A subscription follows the dispatcher signal, so it survives a reload of the integration (then it simply waits).
"""

from __future__ import annotations

from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er

from .const import DOMAIN
from .core.model import UNKNOWN, Result, Setup

SIGNAL_LIVE = f"{DOMAIN}_live"
HOME_STATES = ("home",)
AWAY_STATES = ("not_home", "away")


def device_kind(text: str) -> str:
    """phone · watch · tablet · laptop – only for the icon, from the device model or name."""
    t = text.lower()
    if "watch" in t:
        return "watch"
    if any(k in t for k in ("ipad", "tablet", " tab")):
        return "tablet"
    if any(k in t for k in ("macbook", "laptop", "notebook", "imac", "mac mini", "computer", "pc")):
        return "laptop"
    return "phone"


def _keys(dev: dr.DeviceEntry) -> set[tuple[str, str]]:
    return {tuple(x) for x in dev.identifiers} | {tuple(x) for x in dev.connections}  # type: ignore[misc]


def tracked_devices(hass: HomeAssistant, setup: Setup) -> list[dict[str, Any]]:
    """The devices behind the persons' sources: one entry per physical device (a phone's Bermuda device and its
    companion app device share an identifier and become one), with where it is."""
    ents, devs = er.async_get(hass), dr.async_get(hass)
    out: list[dict[str, Any]] = []
    for p in setup.persons:
        groups: list[dict[str, Any]] = []
        for eid in dict.fromkeys((*p.trackers, *p.linked, *p.rooms)):
            entry = ents.async_get(eid)
            dev = devs.async_get(entry.device_id) if entry and entry.device_id else None
            keys = _keys(dev) if dev else {("entity", eid)}
            group = next((g for g in groups if g["keys"] & keys or (dev and dev.id in g["devices"])), None)
            if group is None:
                group = {"keys": set(), "devices": [], "entities": [], "names": []}
                groups.append(group)
            group["keys"] |= keys
            group["entities"].append(eid)
            if dev and dev.id not in group["devices"]:
                group["devices"].append(dev.id)
                group["names"].append((dev.name_by_user or dev.name or "", dev.model or ""))
        for g in groups:
            out.append(_device(hass, setup, p.id, g))
    return out


def _device(hass: HomeAssistant, setup: Setup, person: str, g: dict[str, Any]) -> dict[str, Any]:
    name, model = next(((n, m) for n, m in g["names"] if n), ("", ""))
    if not name:
        st = hass.states.get(g["entities"][0])
        name = str(st.attributes.get("friendly_name") or g["entities"][0]) if st else g["entities"][0]
    state, zone, area = UNKNOWN, None, None
    for eid in g["entities"]:
        st = hass.states.get(eid)
        if st is None:
            continue
        if eid.startswith("device_tracker."):
            if st.state in HOME_STATES:
                state = "home"
            elif state != "home" and st.state not in ("unknown", "unavailable"):
                state = "away"
                if st.state not in AWAY_STATES:
                    zone = st.state
        elif eid.startswith("sensor.") and st.state not in ("unknown", "unavailable", "not_home", "away"):
            area = area or st.attributes.get("area_id") or setup.area_of_name(st.state)
    if area and state == UNKNOWN:
        state = "home"
    return {
        "id": g["devices"][0] if g["devices"] else g["entities"][0],
        "name": name,
        "model": model,
        "kind": device_kind(f"{model} {name}"),
        "person": person,
        "entities": g["entities"],
        "state": state,
        "area": area if state == "home" else None,
        "zone": zone,
    }


def scanners(hass: HomeAssistant, setup: Setup) -> list[dict[str, Any]]:
    """Bluetooth scanners with an area (for the "BT scanners" layer)."""
    titles = {(e.unique_id or "").upper(): e.title for e in hass.config_entries.async_entries("bluetooth")}
    return [
        {"address": addr, "area": area, "name": titles.get(addr) or addr}
        for addr, area in sorted(setup.scanner_areas.items())
    ]


def payload(hass: HomeAssistant, coordinator: Any) -> dict[str, Any]:
    """Everything the card shows besides entity states. `coordinator` None or failed: loaded False."""
    if coordinator is None or not coordinator.last_update_success or coordinator.data is None:
        return {"loaded": False}
    result: Result = coordinator.data
    setup: Setup = coordinator.engine.setup
    ents = er.async_get(hass)
    entry_id = coordinator.config_entry.entry_id
    persons = []
    for p in result.persons.values():
        person_state = hass.states.get(f"person.{p.id}")
        persons.append(
            {
                "id": p.id,
                "name": p.name,
                "household": p.household,
                "state": p.state if not p.area else "room",
                "area": p.area,
                "zone": p.zone,
                "probability": p.probability,
                "confidence": p.confidence,
                "reason": p.reason,
                "sources": p.sources,
                "picture": person_state.attributes.get("entity_picture") if person_state else None,
                "entity_id": ents.async_get_entity_id("sensor", DOMAIN, f"{entry_id}_person_{p.id}"),
                **coordinator.room_info(p.id),
            }
        )
    names = {p.id: p.name for p in setup.persons}
    return {
        "loaded": True,
        "persons": persons,
        "guests": {"count": result.guests.count, "visitors": [names.get(v, v) for v in result.guests.visitors]},
        "areas": {
            aid: {"occupied": a.occupied, "known": a.known, "people": a.people, "count": a.count, "outside": a.outside}
            for aid, a in result.areas.items()
        },
        "house": result.house.state,
        "devices": tracked_devices(hass, setup),
        "scanners": scanners(hass, setup),
    }
