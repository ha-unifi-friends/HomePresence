"""Live data of the floor plan card: persons, areas and tracked devices, pushed after every evaluation."""

from __future__ import annotations

from datetime import timedelta

from homeassistant.core import HomeAssistant
from homeassistant.helpers import area_registry as ar
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_fire_time_changed

from custom_components.homepresence.const import CONF_PERSONS, DOMAIN
from custom_components.homepresence.live import device_kind


def test_device_kind():
    assert device_kind("Watch7,2 Watch") == "watch"
    assert device_kind("iPad13,1") == "tablet"
    assert device_kind("MacBookPro18,1") == "laptop"
    assert device_kind("Pixel 8") == "phone"


async def test_subscribe_live(hass: HomeAssistant, hass_ws_client) -> None:
    area = ar.async_get(hass).async_create("Area A")
    dev_reg, ent_reg = dr.async_get(hass), er.async_get(hass)
    cfg = MockConfigEntry(domain="test")
    cfg.add_to_hass(hass)
    phone = dev_reg.async_get_or_create(
        config_entry_id=cfg.entry_id, identifiers={("test", "phone_1")}, name="Phone 1", model="Pixel 8"
    )
    tracker = ent_reg.async_get_or_create("device_tracker", "test", "t1", device_id=phone.id)
    room = ent_reg.async_get_or_create(
        "sensor", "bermuda", "phone_1_area", suggested_object_id="phone_1_area", device_id=phone.id
    )
    hass.states.async_set(tracker.entity_id, "home", {"source_type": "router"})
    hass.states.async_set(room.entity_id, "Area A", {"area_id": area.id})
    hass.states.async_set("person.anna", "home", {"friendly_name": "Anna", "device_trackers": [tracker.entity_id]})
    entry = MockConfigEntry(domain=DOMAIN, data={}, options={CONF_PERSONS: ["person.anna"], "arrival_grace_minutes": 0})
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    ws = await hass_ws_client(hass)
    await ws.send_json({"id": 1, "type": "homepresence/map/subscribe_live"})
    assert (await ws.receive_json())["success"]
    live = (await ws.receive_json())["event"]
    assert live["loaded"]
    anna = live["persons"][0]
    assert anna["id"] == "anna" and anna["area"] == area.id and anna["state"] == "room"
    assert anna["entity_id"].startswith("sensor.")
    assert live["areas"][area.id]["people"] == ["anna"]
    assert live["scanners"] == []
    assert live["devices"] == [
        {
            "id": phone.id,
            "name": "Phone 1",
            "model": "Pixel 8",
            "kind": "phone",
            "person": "anna",
            "entities": [tracker.entity_id, room.entity_id],
            "state": "home",
            "area": area.id,
            "zone": None,
        }
    ]

    hass.states.async_set(tracker.entity_id, "Work", {"source_type": "router"})
    hass.states.async_set(room.entity_id, "not_home", {})
    async_fire_time_changed(hass, dt_util.utcnow() + timedelta(seconds=2))
    await hass.async_block_till_done()
    while (live := (await ws.receive_json())["event"])["devices"][0]["state"] != "away":
        pass
    assert live["devices"][0]["zone"] == "Work" and live["devices"][0]["area"] is None

    assert await hass.config_entries.async_unload(entry.entry_id)
    await hass.async_block_till_done()
    while (live := (await ws.receive_json())["event"])["loaded"]:
        pass
    assert live == {"loaded": False}
