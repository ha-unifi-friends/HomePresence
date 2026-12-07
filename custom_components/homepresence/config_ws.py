"""WebSocket API for the "Persons & devices" tab of the floor plan page – the same settings as the options flow
(household, visitors, and per person: trackers, room sensors, faces, lock users, plates). Admins only.

Saving changes the options of the config entry; the integration reloads as after the options flow."""

from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant.components import websocket_api
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers import entity_registry as er

from .const import CONF_PEOPLE, CONF_PERSONS, CONF_VISITORS, DOMAIN

PREFIX = f"{DOMAIN}/config"
FIELDS = ("trackers", "rooms", "faces", "lock_users", "plates")


def _entry(hass: HomeAssistant) -> Any:
    entries = hass.config_entries.async_entries(DOMAIN)
    return entries[0] if entries else None


def _name(hass: HomeAssistant, entity_id: str) -> str:
    st = hass.states.get(entity_id)
    return str(st.attributes.get("friendly_name") or entity_id) if st else entity_id


def _strings(value: Any) -> list[str]:
    return sorted({str(v).strip() for v in value if str(v).strip()})


def _entity_list(domain: str) -> Any:
    def check(value: Any) -> list[str]:
        ids = cv.entity_ids(value)
        if any(not e.startswith(f"{domain}.") for e in ids):
            raise vol.Invalid(f"only {domain} entities")
        return sorted(set(ids))

    return check


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): f"{PREFIX}/get"})
@callback
def ws_get(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    entry = _entry(hass)
    if entry is None:
        connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, "HomePresence is not set up")
        return
    o = entry.options
    people = o.get(CONF_PEOPLE) or {}
    coordinator = getattr(entry, "runtime_data", None)
    setup = {p.id: p for p in coordinator.engine.setup.persons} if coordinator is not None else {}
    persons = []
    for eid in [*o.get(CONF_PERSONS, []), *o.get(CONF_VISITORS, [])]:
        p = setup.get(eid.split(".", 1)[1])
        persons.append(
            {
                "entity_id": eid,
                "name": _name(hass, eid),
                "household": eid in o.get(CONF_PERSONS, []),
                "extra": {f: list((people.get(eid) or {}).get(f, [])) for f in FIELDS},
                # what HomePresence uses now: chosen sources plus the ones it finds itself
                "effective": {
                    "trackers": list(p.trackers) if p else [],
                    "rooms": list(p.rooms) if p else [],
                    "linked": list(p.linked) if p else [],
                    "faces": list(p.faces) if p else [],
                    "lock_users": list(p.lock_users) if p else [],
                    "plates": list(p.plates) if p else [],
                },
            }
        )
    ents = er.async_get(hass)
    connection.send_result(
        msg["id"],
        {
            "loaded": coordinator is not None,
            "household": list(o.get(CONF_PERSONS, [])),
            "visitors": list(o.get(CONF_VISITORS, [])),
            "persons": persons,
            "candidates": {
                "persons": [
                    {"entity_id": s.entity_id, "name": _name(hass, s.entity_id)}
                    for s in hass.states.async_all("person")
                ],
                "trackers": sorted(s.entity_id for s in hass.states.async_all("device_tracker")),
                "rooms": sorted(
                    e.entity_id
                    for e in ents.entities.values()
                    if e.domain == "sensor" and e.platform == "bermuda" and e.entity_id.endswith("_area")
                ),
            },
        },
    )


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{PREFIX}/save_persons",
        vol.Required("household"): _entity_list("person"),
        vol.Optional("visitors", default=[]): _entity_list("person"),
    }
)
@callback
def ws_save_persons(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    entry = _entry(hass)
    if entry is None:
        connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, "HomePresence is not set up")
        return
    household, visitors = msg["household"], msg["visitors"]
    if not household:
        connection.send_error(msg["id"], websocket_api.ERR_INVALID_FORMAT, "choose at least one person who lives here")
        return
    if set(household) & set(visitors):
        connection.send_error(msg["id"], websocket_api.ERR_INVALID_FORMAT, "a person cannot be household and visitor")
        return
    hass.config_entries.async_update_entry(
        entry, options={**entry.options, CONF_PERSONS: household, CONF_VISITORS: visitors}
    )  # reloads the integration
    connection.send_result(msg["id"], {"household": household, "visitors": visitors})


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{PREFIX}/save_person",
        vol.Required("entity_id"): cv.entity_id,
        vol.Optional("trackers", default=[]): _entity_list("device_tracker"),
        vol.Optional("rooms", default=[]): _entity_list("sensor"),
        vol.Optional("faces", default=[]): vol.All(cv.ensure_list, _strings),
        vol.Optional("lock_users", default=[]): vol.All(cv.ensure_list, _strings),
        vol.Optional("plates", default=[]): vol.All(cv.ensure_list, _strings),
    }
)
@callback
def ws_save_person(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    entry = _entry(hass)
    if entry is None:
        connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, "HomePresence is not set up")
        return
    eid = msg["entity_id"]
    if eid not in [*entry.options.get(CONF_PERSONS, []), *entry.options.get(CONF_VISITORS, [])]:
        connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, "not a person of HomePresence")
        return
    people = {k: dict(v) for k, v in (entry.options.get(CONF_PEOPLE) or {}).items()}
    people[eid] = {f: msg[f] for f in FIELDS if msg[f]}
    if not people[eid]:
        del people[eid]
    hass.config_entries.async_update_entry(entry, options={**entry.options, CONF_PEOPLE: people})
    connection.send_result(msg["id"], {"entity_id": eid, "extra": {f: msg[f] for f in FIELDS}})


@callback
def async_setup_config_ws(hass: HomeAssistant) -> None:
    for command in (ws_get, ws_save_persons, ws_save_person):
        websocket_api.async_register_command(hass, command)
