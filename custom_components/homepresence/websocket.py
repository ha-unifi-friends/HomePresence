"""WebSocket API of the floor plan: `homepresence/map/get`, `…/save_floor`, `…/delete_floor`, `…/history`, `…/version`,
`…/subscribe_live`.

Reading the plan and the live data is open to every user; writing and the versions are for admins."""

from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant.components import websocket_api
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import area_registry as ar
from homeassistant.helpers import floor_registry as fr
from homeassistant.helpers.dispatcher import async_dispatcher_connect

from .const import DOMAIN
from .floorplan import NO_FLOOR, FloorPlans
from .live import SIGNAL_LIVE, payload
from .plan_images import async_register_views, cleanup, image_dir, referenced

DATA_PLANS = f"{DOMAIN}_floorplans"
PREFIX = f"{DOMAIN}/map"


def plans(hass: HomeAssistant) -> FloorPlans:
    return hass.data[DATA_PLANS]


def _registry(hass: HomeAssistant) -> dict[str, Any]:
    """Floors and areas of Home Assistant – what the editor offers (areas without a floor under `_none`)."""
    floors = [
        {"floor_id": f.floor_id, "name": f.name, "level": f.level}
        for f in sorted(fr.async_get(hass).async_list_floors(), key=lambda f: (f.level is None, f.level or 0, f.name))
    ]
    areas = [
        {"area_id": a.id, "name": a.name, "floor_id": a.floor_id or NO_FLOOR, "icon": a.icon}
        for a in sorted(ar.async_get(hass).async_list_areas(), key=lambda a: a.name.lower())
    ]
    return {"floors": floors, "areas": areas}


def _floor_id(hass: HomeAssistant, value: Any) -> str:
    fid = str(value)
    if fid != NO_FLOOR and fr.async_get(hass).async_get_floor(fid) is None:
        raise vol.Invalid(f"unknown floor: {fid}")
    return fid


async def _cleanup_images(hass: HomeAssistant) -> None:
    """Uploaded backgrounds no plan and no version uses any more are removed (a replaced one stays in its versions)."""
    store = plans(hass)
    await hass.async_add_executor_job(cleanup, image_dir(hass), referenced(store.data, store.history))


@websocket_api.websocket_command({vol.Required("type"): f"{PREFIX}/get"})
@callback
def ws_get(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    store = plans(hass)
    connection.send_result(msg["id"], {"map": store.snapshot(), "revs": store.revs(), **_registry(hass)})


@websocket_api.require_admin
@websocket_api.websocket_command(
    {vol.Required("type"): f"{PREFIX}/save_floor", vol.Required("floor_id"): str, vol.Required("floor"): dict}
)
@websocket_api.async_response
async def ws_save_floor(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    try:
        fid = _floor_id(hass, msg["floor_id"])
        floor = await plans(hass).async_save_floor(fid, msg["floor"])
    except vol.Invalid as err:
        connection.send_error(msg["id"], websocket_api.ERR_INVALID_FORMAT, str(err))
        return
    await _cleanup_images(hass)
    connection.send_result(msg["id"], {"floor_id": fid, "floor": floor, "rev": plans(hass).rev(fid)})


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): f"{PREFIX}/delete_floor", vol.Required("floor_id"): str})
@websocket_api.async_response
async def ws_delete_floor(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    deleted = await plans(hass).async_delete_floor(str(msg["floor_id"]))
    await _cleanup_images(hass)
    if not deleted:
        connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, "no plan for this floor")
        return
    connection.send_result(msg["id"], {"floor_id": msg["floor_id"], "rev": plans(hass).rev(str(msg["floor_id"]))})


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): f"{PREFIX}/history", vol.Required("floor_id"): str})
@callback
def ws_history(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    fid = str(msg["floor_id"])
    connection.send_result(msg["id"], {"floor_id": fid, "versions": plans(hass).versions(fid)})


@websocket_api.require_admin
@websocket_api.websocket_command(
    {vol.Required("type"): f"{PREFIX}/version", vol.Required("floor_id"): str, vol.Required("rev"): int}
)
@callback
def ws_version(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """One earlier version – the editor loads it as a draft; saving it makes it the plan again (a new version)."""
    version = plans(hass).version(str(msg["floor_id"]), msg["rev"])
    if version is None:
        connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, "no such version")
        return
    connection.send_result(msg["id"], {"floor_id": msg["floor_id"], **version})


def _coordinator(hass: HomeAssistant) -> Any:
    entries = hass.config_entries.async_loaded_entries(DOMAIN)
    return entries[0].runtime_data if entries else None


@websocket_api.websocket_command({vol.Required("type"): f"{PREFIX}/subscribe_live"})
@callback
def ws_subscribe_live(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Persons, guests, areas and tracked devices – now and after every evaluation (every user may watch)."""
    msg_id = msg["id"]

    @callback
    def send() -> None:
        connection.send_message(websocket_api.event_message(msg_id, payload(hass, _coordinator(hass))))

    connection.subscriptions[msg_id] = async_dispatcher_connect(hass, SIGNAL_LIVE, send)
    connection.send_result(msg_id)
    send()


async def async_setup_floorplans(hass: HomeAssistant) -> None:
    """Load the store and register the commands – once per Home Assistant run."""
    if DATA_PLANS in hass.data:
        return
    store = FloorPlans(hass)
    await store.async_load()
    hass.data[DATA_PLANS] = store
    for command in (ws_get, ws_save_floor, ws_delete_floor, ws_history, ws_version, ws_subscribe_live):
        websocket_api.async_register_command(hass, command)
    async_register_views(hass)
