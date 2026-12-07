"""Floor plan: storage, WebSocket API, rights and the card file served by the integration."""

from __future__ import annotations

import pytest
import voluptuous as vol
from homeassistant.components.frontend import DATA_PANELS
from homeassistant.core import HomeAssistant
from homeassistant.helpers import area_registry as ar
from homeassistant.helpers import floor_registry as fr
from homeassistant.setup import async_setup_component

from custom_components.homepresence.const import CONF_FLOOR_PANEL
from custom_components.homepresence.floorplan import (
    HISTORY_KEY,
    MAX_VERSIONS,
    STORAGE_KEY,
    FloorPlans,
    normalize,
    valid_floor,
)
from custom_components.homepresence.frontend import CARD_URL, PANEL_PATH

from .test_integration import OPTIONS, _setup

FLOOR = {
    "outline": [[0, 0], [12, 0], [12, 8], [0, 8]],
    "background": {"url": "/local/plan.png", "x": 0.5, "y": 0, "scale": 2, "opacity": 0.3},
    "areas": [
        {"area_id": "area_a", "outdoor": False, "rects": [{"x": 1, "y": 1, "w": 4, "h": 3}]},
        {"area_id": "area_b", "rects": [{"x": 5, "y": 1, "w": 4, "h": 3}, {"x": 5, "y": 4, "w": 2, "h": 3}]},
    ],
    "virtual_zones": [{"type": "away", "rects": [{"x": 14, "y": 1, "w": 4, "h": 4}]}],
    "pins": {
        "light.lamp_1": {"x": 2.123, "y": 3},
        "binary_sensor.window_1": {"x": 3, "y": 0, "wall": "outline:0", "offset": 3, "angle": 0},
        "lock.door_1": {"x": 5, "y": 2.5, "wall": "area:area_a:0:e", "offset": 1.5, "angle": 90},
    },
}


def _registry(hass: HomeAssistant) -> str:
    floor = fr.async_get(hass).async_create("Floor A", level=1)
    ar.async_get(hass).async_create("Area A", floor_id=floor.floor_id)
    ar.async_get(hass).async_create("Area C")  # no floor
    return floor.floor_id


def test_valid_floor_defaults_rounding_and_merge():
    f = valid_floor(
        {
            "areas": [
                {"area_id": "area_a", "rects": [{"x": 1.234, "y": 0, "w": 1, "h": 1}]},
                {"area_id": "area_a", "rects": [{"x": 3, "y": 0, "w": 1, "h": 1}]},
                {"area_id": "area_b", "rects": []},
            ]
        }
    )
    assert f["background"] == {"url": None, "x": 0.0, "y": 0.0, "scale": 1.0, "opacity": 0.4, "rotation": 0}
    assert valid_floor({"background": {"rotation": "90"}})["background"]["rotation"] == 90
    with pytest.raises(vol.Invalid):
        valid_floor({"background": {"rotation": 45}})  # quarter turns only
    assert f["outline"] == [] and f["virtual_zones"] == [] and f["pins"] == {}
    assert f["room_gap"] == 0.15  # inner walls: default, plans from before keep working
    assert valid_floor({"room_gap": "0.123"})["room_gap"] == 0.12
    assert len(f["areas"]) == 1 and len(f["areas"][0]["rects"]) == 2  # one area, two rects (L shape)
    assert f["areas"][0]["rects"][0]["x"] == 1.23


def test_normalize_older_or_broken_data():
    out = normalize({"floors": {"floor_a": {"outline": [[0, 0], [1, 0]]}, "floor_b": {"areas": "nonsense"}}})
    assert out["version"] == 1 and out["scanners"] == {} and out["samples"] == []
    assert set(out["floors"]) == {"floor_a"}  # a broken floor is dropped, not fatal
    assert out["floors"]["floor_a"]["areas"] == []
    assert normalize(None)["floors"] == {}


async def test_store_survives_restart(hass: HomeAssistant, hass_storage) -> None:
    plans = FloorPlans(hass)
    await plans.async_load()
    await plans.async_save_floor("floor_a", FLOOR)
    assert hass_storage[STORAGE_KEY]["data"]["floors"]["floor_a"]["pins"]["light.lamp_1"] == {"x": 2.12, "y": 3.0}
    again = FloorPlans(hass)  # a new Home Assistant run reads the same file
    await again.async_load()
    assert again.data["floors"]["floor_a"]["areas"][1]["rects"][1] == {"x": 5.0, "y": 4.0, "w": 2.0, "h": 3.0}
    assert again.data["floors"]["floor_a"]["pins"]["lock.door_1"] == {
        "x": 5.0,
        "y": 2.5,
        "wall": "area:area_a:0:e",
        "offset": 1.5,
        "angle": 90.0,
    }


async def test_store_loads_partial_data(hass: HomeAssistant, hass_storage) -> None:
    hass_storage[STORAGE_KEY] = {"version": 1, "key": STORAGE_KEY, "data": {"floors": {"f": {"outline": []}}}}
    plans = FloorPlans(hass)
    await plans.async_load()
    assert plans.data["floors"]["f"]["background"]["opacity"] == 0.4
    assert plans.data["samples"] == []


async def test_ws_get_save_delete(hass: HomeAssistant, hass_ws_client) -> None:
    floor_id = _registry(hass)
    await _setup(hass)
    ws = await hass_ws_client(hass)

    await ws.send_json({"id": 1, "type": "homepresence/map/get"})
    res = (await ws.receive_json())["result"]
    assert res["map"]["floors"] == {}
    assert res["floors"] == [{"floor_id": floor_id, "name": "Floor A", "level": 1}]
    by_name = {a["name"]: a for a in res["areas"]}
    assert by_name["Area A"]["floor_id"] == floor_id
    assert by_name["Area C"]["floor_id"] == "_none"  # offered under "without floor"

    await ws.send_json({"id": 2, "type": "homepresence/map/save_floor", "floor_id": floor_id, "floor": FLOOR})
    msg = await ws.receive_json()
    assert msg["success"], msg
    assert msg["result"]["floor"]["background"]["url"] == "/local/plan.png"

    await ws.send_json({"id": 3, "type": "homepresence/map/save_floor", "floor_id": "_none", "floor": {}})
    assert (await ws.receive_json())["success"]

    await ws.send_json({"id": 4, "type": "homepresence/map/get"})
    floors = (await ws.receive_json())["result"]["map"]["floors"]
    assert set(floors) == {floor_id, "_none"}

    await ws.send_json({"id": 5, "type": "homepresence/map/delete_floor", "floor_id": "_none"})
    assert (await ws.receive_json())["success"]
    await ws.send_json({"id": 6, "type": "homepresence/map/delete_floor", "floor_id": "_none"})
    assert (await ws.receive_json())["error"]["code"] == "not_found"


async def test_ws_save_rejects_bad_input(hass: HomeAssistant, hass_ws_client) -> None:
    floor_id = _registry(hass)
    await _setup(hass)
    ws = await hass_ws_client(hass)
    bad = [
        ("unknown_floor", {}),
        (floor_id, {"background": {"url": "https://example.com/x.png"}}),  # only files HA serves itself
        (floor_id, {"background": {"url": "/local/../secrets.yaml"}}),
        (floor_id, {"areas": [{"area_id": "a", "rects": [{"x": 0, "y": 0, "w": -1, "h": 1}]}]}),
        (floor_id, {"virtual_zones": [{"type": "street", "rects": []}]}),
        (floor_id, {"pins": {"not an entity": {"x": 0, "y": 0}}}),
        (floor_id, {"pins": {"lock.door_1": {"x": 0, "y": 0, "wall": "roof:1"}}}),
        (floor_id, {"room_gap": 2}),
    ]
    for i, (fid, floor) in enumerate(bad, start=1):
        await ws.send_json({"id": i, "type": "homepresence/map/save_floor", "floor_id": fid, "floor": floor})
        msg = await ws.receive_json()
        assert not msg["success"], (fid, floor)
        assert msg["error"]["code"] == "invalid_format"


async def test_ws_writing_needs_admin(hass: HomeAssistant, hass_ws_client, hass_read_only_access_token) -> None:
    floor_id = _registry(hass)
    await _setup(hass)
    ws = await hass_ws_client(hass, hass_read_only_access_token)
    await ws.send_json({"id": 1, "type": "homepresence/map/get"})
    assert (await ws.receive_json())["success"]  # everybody may look at the plan
    await ws.send_json({"id": 2, "type": "homepresence/map/save_floor", "floor_id": floor_id, "floor": {}})
    assert (await ws.receive_json())["error"]["code"] == "unauthorized"
    await ws.send_json({"id": 3, "type": "homepresence/map/delete_floor", "floor_id": floor_id})
    assert (await ws.receive_json())["error"]["code"] == "unauthorized"


async def test_card_file_is_served(hass: HomeAssistant, hass_client) -> None:
    assert await async_setup_component(hass, "http", {})
    await _setup(hass)
    client = await hass_client()
    resp = await client.get(CARD_URL)
    assert resp.status == 200
    text = await resp.text()
    assert "customElements.define(CARD, HomePresenceFloorCard)" in text
    assert "// --- end lit ---" in text


async def test_sidebar_panel_for_admins(hass: HomeAssistant) -> None:
    assert await async_setup_component(hass, "http", {})
    entry = await _setup(hass)
    panel = hass.data[DATA_PANELS][PANEL_PATH]
    assert panel.require_admin and panel.sidebar_icon == "mdi:floor-plan"
    assert panel.config["_panel_custom"]["name"] == "homepresence-floor-panel"
    assert panel.config["_panel_custom"]["module_url"].startswith(CARD_URL + "?v=")

    # switched off in the options: gone after the reload, back when switched on again
    hass.config_entries.async_update_entry(entry, options={**entry.options, CONF_FLOOR_PANEL: False})
    await hass.async_block_till_done()
    assert PANEL_PATH not in hass.data.get(DATA_PANELS, {})
    hass.config_entries.async_update_entry(entry, options={**entry.options, CONF_FLOOR_PANEL: True})
    await hass.async_block_till_done()
    assert PANEL_PATH in hass.data.get(DATA_PANELS, {})

    assert await hass.config_entries.async_unload(entry.entry_id)
    assert PANEL_PATH not in hass.data.get(DATA_PANELS, {})


async def test_no_panel_when_switched_off(hass: HomeAssistant) -> None:
    await _setup(hass, {**OPTIONS, CONF_FLOOR_PANEL: False})
    assert PANEL_PATH not in hass.data.get(DATA_PANELS, {})


async def test_panel_title_is_english(hass: HomeAssistant) -> None:
    hass.config.language = "de"  # English only until the integration is multilingual
    assert await async_setup_component(hass, "http", {})
    await _setup(hass)
    assert hass.data[DATA_PANELS][PANEL_PATH].sidebar_title == "Floor plan"


async def test_every_save_is_a_version(hass: HomeAssistant, hass_storage) -> None:
    plans = FloorPlans(hass)
    await plans.async_load()
    await plans.async_save_floor("floor_a", FLOOR)
    await plans.async_save_floor("floor_a", FLOOR)  # unchanged: no new version
    changed = {**FLOOR, "outline": [[0, 0], [10, 0], [10, 8], [0, 8]]}
    await plans.async_save_floor("floor_a", changed)
    assert [v["rev"] for v in plans.versions("floor_a")] == [2, 1]  # newest first
    assert plans.versions("floor_a")[1] == {
        "rev": 1,
        "saved_at": plans.history["floor_a"][0]["saved_at"],
        "deleted": False,
        "areas": 2,
        "pins": 3,
    }
    assert plans.version("floor_a", 1)["floor"]["outline"][1] == [12.0, 0.0]
    assert plans.version("floor_a", 9) is None

    assert await plans.async_delete_floor("floor_a")  # the deleted plan stays a version, so it can come back
    assert plans.versions("floor_a")[0]["deleted"] and plans.rev("floor_a") == 3
    assert plans.version("floor_a", 3)["floor"]["outline"][1] == [10.0, 0.0]
    await plans.async_save_floor("floor_a", changed)  # the same plan again after a delete is a new version
    assert plans.rev("floor_a") == 4

    again = FloorPlans(hass)  # the versions survive a restart
    await again.async_load()
    assert [v["rev"] for v in again.versions("floor_a")] == [4, 3, 2, 1]
    assert hass_storage[HISTORY_KEY]["data"]["floor_a"][0]["rev"] == 1


async def test_versions_are_limited_and_older_plans_kept(hass: HomeAssistant, hass_storage) -> None:
    hass_storage[STORAGE_KEY] = {"version": 1, "key": STORAGE_KEY, "data": {"floors": {"f": FLOOR}}}
    hass_storage[HISTORY_KEY] = {"version": 1, "key": HISTORY_KEY, "data": {"f": [{"rev": "x"}], "g": "nonsense"}}
    plans = FloorPlans(hass)
    await plans.async_load()
    assert plans.history == {}  # broken versions are dropped, not fatal
    await plans.async_save_floor("f", {})
    assert plans.version("f", 1)["floor"]["areas"]  # the plan from before versions existed is version 1
    for i in range(MAX_VERSIONS + 5):
        await plans.async_save_floor("f", {"outline": [[0, 0], [i + 1, 0]]})
    revs = [v["rev"] for v in plans.versions("f")]
    assert len(revs) == MAX_VERSIONS and revs[0] == MAX_VERSIONS + 7 and revs[-1] == 8


async def test_ws_history_and_version(hass: HomeAssistant, hass_ws_client, hass_read_only_access_token) -> None:
    floor_id = _registry(hass)
    await _setup(hass)
    ws = await hass_ws_client(hass)
    await ws.send_json({"id": 1, "type": "homepresence/map/save_floor", "floor_id": floor_id, "floor": FLOOR})
    assert (await ws.receive_json())["result"]["rev"] == 1
    await ws.send_json({"id": 2, "type": "homepresence/map/save_floor", "floor_id": floor_id, "floor": {}})
    assert (await ws.receive_json())["result"]["rev"] == 2

    await ws.send_json({"id": 3, "type": "homepresence/map/get"})
    assert (await ws.receive_json())["result"]["revs"] == {floor_id: 2}
    await ws.send_json({"id": 4, "type": "homepresence/map/history", "floor_id": floor_id})
    versions = (await ws.receive_json())["result"]["versions"]
    assert [(v["rev"], v["areas"]) for v in versions] == [(2, 0), (1, 2)]
    await ws.send_json({"id": 5, "type": "homepresence/map/version", "floor_id": floor_id, "rev": 1})
    res = (await ws.receive_json())["result"]
    assert res["rev"] == 1 and len(res["floor"]["areas"]) == 2
    await ws.send_json({"id": 6, "type": "homepresence/map/version", "floor_id": floor_id, "rev": 7})
    assert (await ws.receive_json())["error"]["code"] == "not_found"
    await ws.send_json({"id": 7, "type": "homepresence/map/delete_floor", "floor_id": floor_id})
    assert (await ws.receive_json())["result"]["rev"] == 3

    ro = await hass_ws_client(hass, hass_read_only_access_token)
    await ro.send_json({"id": 1, "type": "homepresence/map/history", "floor_id": floor_id})
    assert (await ro.receive_json())["error"]["code"] == "unauthorized"
    await ro.send_json({"id": 2, "type": "homepresence/map/version", "floor_id": floor_id, "rev": 1})
    assert (await ro.receive_json())["error"]["code"] == "unauthorized"
