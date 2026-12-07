"""WebSocket API of the floor plan: `homepresence/map/get`, `…/save_floor`, `…/delete_floor`, `…/history`, `…/version`,
`…/subscribe_live`.

Reading the plan and the live data is open to every user; writing and the versions are for admins."""

from __future__ import annotations

import asyncio
from typing import Any

import voluptuous as vol
from homeassistant.components import websocket_api
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import area_registry as ar
from homeassistant.helpers import floor_registry as fr
from homeassistant.helpers.dispatcher import async_dispatcher_connect

from .calibration import DEFAULT_DURATION_S, async_record, new_sample
from .config_ws import async_setup_config_ws
from .const import DOMAIN
from .floorplan import NO_FLOOR, FloorPlans, area_at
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
    data = store.snapshot()
    data.pop("samples", None)  # calibration samples: admins only, `…/list_samples`
    connection.send_result(msg["id"], {"map": data, "revs": store.revs(), **_registry(hass)})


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


def _coverage(samples: list[dict[str, Any]]) -> dict[str, int]:
    out: dict[str, int] = {}
    for sample in samples:
        out[sample["area_id"]] = out.get(sample["area_id"], 0) + 1
    return out


@websocket_api.require_admin
@websocket_api.websocket_command(
    {vol.Required("type"): f"{PREFIX}/list_samples", vol.Optional("floor_id"): str, vol.Optional("device"): str}
)
@callback
def ws_list_samples(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    samples = plans(hass).samples(msg.get("device"), msg.get("floor_id"))
    connection.send_result(msg["id"], {"samples": samples, "coverage": _coverage(samples)})


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): f"{PREFIX}/delete_sample", vol.Required("sample_id"): str})
@websocket_api.async_response
async def ws_delete_sample(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    if not await plans(hass).async_delete_sample(msg["sample_id"]):
        connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, "no such sample")
        return
    connection.send_result(msg["id"], {"sample_id": msg["sample_id"]})


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{PREFIX}/record_sample",
        vol.Required("device"): str,
        vol.Required("floor_id"): str,
        vol.Required("x"): vol.Coerce(float),
        vol.Required("y"): vol.Coerce(float),
        vol.Optional("area_id"): str,
        vol.Optional("duration_s", default=DEFAULT_DURATION_S): vol.All(vol.Coerce(int), vol.Range(min=5, max=300)),
    }
)
@callback
def ws_record_sample(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Record a fingerprint sample: progress events every second, then `done` with the sample (or `error`).
    Unsubscribing cancels the recording."""
    msg_id = msg["id"]
    store = plans(hass)
    fid = msg["floor_id"]
    area = msg.get("area_id") or area_at(store.data["floors"].get(fid), msg["x"], msg["y"])
    if area is None:
        connection.send_error(msg_id, websocket_api.ERR_INVALID_FORMAT, "this spot is in no area – tap inside a room")
        return

    def send(event: dict[str, Any]) -> None:
        connection.send_message(websocket_api.event_message(msg_id, event))

    async def run() -> None:
        try:
            await record()
        except asyncio.CancelledError:
            raise
        except Exception as err:  # noqa: BLE001 – the card must leave "recording" in any case
            send({"type": "error", "message": f"recording failed: {err}"})

    async def record() -> None:
        values = await async_record(hass, msg["device"], msg["duration_s"], lambda p: send({"type": "progress", **p}))
        if not values:
            send({"type": "error", "message": "no scanner heard the device often enough – is Bluetooth on?"})
            return
        sample = await store.async_add_sample(
            new_sample(msg["device"], fid, area, msg["x"], msg["y"], msg["duration_s"], values)
        )
        send({"type": "done", "sample": sample})

    connection.send_result(msg_id, {"area_id": area})  # first the result, then the events
    task = hass.async_create_background_task(run(), f"{DOMAIN} record sample", eager_start=False)
    connection.subscriptions[msg_id] = task.cancel


async def async_setup_floorplans(hass: HomeAssistant) -> None:
    """Load the store and register the commands – once per Home Assistant run."""
    if DATA_PLANS in hass.data:
        return
    store = FloorPlans(hass)
    await store.async_load()
    hass.data[DATA_PLANS] = store
    for command in (
        ws_get,
        ws_save_floor,
        ws_delete_floor,
        ws_history,
        ws_version,
        ws_subscribe_live,
        ws_list_samples,
        ws_delete_sample,
        ws_record_sample,
    ):
        websocket_api.async_register_command(hass, command)
    async_setup_config_ws(hass)
    async_register_views(hass)
