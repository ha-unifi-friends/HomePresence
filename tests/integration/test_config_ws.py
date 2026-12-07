"""The "Persons & devices" tab: read and change household, visitors and a person's sources over the WebSocket."""

from __future__ import annotations

from homeassistant.core import HomeAssistant

from custom_components.homepresence.const import CONF_PEOPLE, CONF_PERSONS, CONF_VISITORS

from .test_integration import _setup


async def test_config_get_and_save(hass: HomeAssistant, hass_ws_client, hass_read_only_access_token) -> None:
    entry = await _setup(hass)
    hass.states.async_set("person.ben", "home", {"friendly_name": "Ben"})
    hass.states.async_set("device_tracker.anna_phone", "home", {"source_type": "gps"})
    ws = await hass_ws_client(hass)

    await ws.send_json({"id": 1, "type": "homepresence/config/get"})
    res = (await ws.receive_json())["result"]
    assert res["loaded"] and res["household"] == ["person.anna"] and res["visitors"] == ["person.oma"]
    anna = res["persons"][0]
    assert anna["name"] == "Anna" and anna["household"]
    assert anna["effective"]["trackers"] == ["device_tracker.anna_wifi"]  # from the person entity itself
    assert {"entity_id": "person.ben", "name": "Ben"} in res["candidates"]["persons"]
    assert "device_tracker.anna_phone" in res["candidates"]["trackers"]

    await ws.send_json(
        {
            "id": 2,
            "type": "homepresence/config/save_person",
            "entity_id": "person.anna",
            "trackers": ["device_tracker.anna_phone"],
            "plates": [" AB 123 ", ""],
        }
    )
    assert (await ws.receive_json())["success"]
    await hass.async_block_till_done()  # the integration reloads
    assert entry.options[CONF_PEOPLE]["person.anna"] == {
        "trackers": ["device_tracker.anna_phone"],
        "plates": ["AB 123"],
    }
    anna = next(p for p in entry.runtime_data.engine.setup.persons if p.id == "anna")
    assert "device_tracker.anna_phone" in anna.trackers

    await ws.send_json(
        {"id": 3, "type": "homepresence/config/save_person", "entity_id": "person.anna", "rooms": ["light.x"]}
    )
    assert not (await ws.receive_json())["success"]  # rooms are sensors
    await ws.send_json({"id": 4, "type": "homepresence/config/save_person", "entity_id": "person.ben"})
    assert not (await ws.receive_json())["success"]  # not one of ours

    await ws.send_json(
        {
            "id": 5,
            "type": "homepresence/config/save_persons",
            "household": ["person.anna", "person.ben"],
            "visitors": [],
        }
    )
    assert (await ws.receive_json())["success"]
    await hass.async_block_till_done()
    assert entry.options[CONF_PERSONS] == ["person.anna", "person.ben"] and entry.options[CONF_VISITORS] == []
    await ws.send_json({"id": 6, "type": "homepresence/config/save_persons", "household": []})
    assert not (await ws.receive_json())["success"]
    await ws.send_json(
        {"id": 7, "type": "homepresence/config/save_persons", "household": ["person.anna"], "visitors": ["person.anna"]}
    )
    assert not (await ws.receive_json())["success"]

    ro = await hass_ws_client(hass, hass_read_only_access_token)
    await ro.send_json({"id": 1, "type": "homepresence/config/get"})
    assert not (await ro.receive_json())["success"]  # admins only
