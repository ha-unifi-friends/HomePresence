"""Calibration samples (store, WebSocket, recording) and the fingerprint room of a person – generic fixtures only."""

from __future__ import annotations

import itertools
from unittest.mock import AsyncMock, patch

from homeassistant.core import HomeAssistant
from homeassistant.helpers import area_registry as ar
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers import floor_registry as fr
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.homepresence.calibration import summarise
from custom_components.homepresence.const import CONF_PERSONS, DOMAIN
from custom_components.homepresence.floorplan import area_at, normalize
from custom_components.homepresence.websocket import DATA_PLANS

FLOOR = {
    "areas": [
        {"area_id": "area_a", "rects": [{"x": 0, "y": 0, "w": 4, "h": 4}]},
        {"area_id": "area_b", "rects": [{"x": 4.2, "y": 0, "w": 4, "h": 4}]},
    ]
}
NEAR_A = {"SCANNER_1": -50.0, "SCANNER_2": -80.0}
NEAR_B = {"SCANNER_1": -80.0, "SCANNER_2": -50.0}


def _sample(sid, area, rssi, device="dev"):
    return {
        "id": sid,
        "ts": "2026-01-01T00:00:00+00:00",
        "device": device,
        "floor_id": "floor_a",
        "area_id": area,
        "x": 1,
        "y": 1,
        "duration_s": 30,
        "rssi": {k: {"median": v, "n": 10} for k, v in rssi.items()},
    }


def test_summarise_and_area_at_and_normalize():
    assert summarise({"SCANNER_1": [-50, -52, -51, -60, -49], "SCANNER_2": [-70, -71]}) == {
        "SCANNER_1": {"median": -51, "n": 5}
    }  # fewer than 5 values: dropped
    assert area_at(FLOOR, 1, 1) == "area_a" and area_at(FLOOR, 4.1, 1) is None
    data = normalize({"samples": [_sample("s1", "area_a", NEAR_A), {"id": "broken"}]})
    assert [s["id"] for s in data["samples"]] == ["s1"]


async def _setup(hass: HomeAssistant, samples=()):
    floor = fr.async_get(hass).async_create("Floor A")
    for name in ("Area A", "Area B"):
        ar.async_get(hass).async_create(name, floor_id=floor.floor_id)
    cfg = MockConfigEntry(domain="test")
    cfg.add_to_hass(hass)
    dev = dr.async_get(hass).async_get_or_create(
        config_entry_id=cfg.entry_id, identifiers={("test", "phone_1")}, name="Phone 1"
    )
    ent = er.async_get(hass)
    tracker = ent.async_get_or_create("device_tracker", "test", "t1", device_id=dev.id)
    room = ent.async_get_or_create(
        "sensor", "bermuda", "phone_1_area", suggested_object_id="phone_1_area", device_id=dev.id
    )
    hass.states.async_set(tracker.entity_id, "home", {"source_type": "router"})
    hass.states.async_set(room.entity_id, "Area B", {"area_id": "area_b", "current_mac": "AA:BB:CC:DD:EE:01"})
    hass.states.async_set("person.anna", "home", {"friendly_name": "Anna", "device_trackers": [tracker.entity_id]})
    entry = MockConfigEntry(domain=DOMAIN, data={}, options={CONF_PERSONS: ["person.anna"], "arrival_grace_minutes": 0})
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    store = hass.data[DATA_PLANS]
    await store.async_save_floor(floor.floor_id, FLOOR)
    for s in samples:
        await store.async_add_sample({**s, "device": dev.id, "floor_id": floor.floor_id})
    return entry, dev.id, floor.floor_id


async def test_ws_samples_record_list_delete(hass: HomeAssistant, hass_ws_client, hass_read_only_access_token):
    _entry, device, floor_id = await _setup(hass)
    ticks = itertools.count()

    def heard(_hass, address):
        assert address == "AA:BB:CC:DD:EE:01"  # the phone's current address from the Bermuda sensor
        i = next(ticks)
        return {"SCANNER_1": (-50.0 - i % 3, float(i)), "SCANNER_2": (-90.0, 1.0)}  # scanner 2: one advert only

    ws = await hass_ws_client(hass)
    with (
        patch("custom_components.homepresence.calibration.heard", heard),
        patch("custom_components.homepresence.calibration.asyncio.sleep", AsyncMock()),
    ):
        await ws.send_json(
            {
                "id": 1,
                "type": "homepresence/map/record_sample",
                "device": device,
                "floor_id": floor_id,
                "x": 1,
                "y": 2,
                "duration_s": 6,
            }
        )
        msg = await ws.receive_json()
        assert msg["success"] and msg["result"] == {"area_id": "area_a"}
        events = []
        while not events or events[-1]["type"] == "progress":
            events.append((await ws.receive_json())["event"])
    assert [e["elapsed"] for e in events[:-1]] == [1, 2, 3, 4, 5, 6]
    sample = events[-1]["sample"]
    assert sample["area_id"] == "area_a" and sample["device"] == device
    assert sample["rssi"] == {"SCANNER_1": {"median": -51.0, "n": 6}}

    await ws.send_json(
        {"id": 2, "type": "homepresence/map/record_sample", "device": device, "floor_id": floor_id, "x": 20, "y": 20}
    )
    msg = await ws.receive_json()
    assert not msg["success"]  # outside every room

    await ws.send_json({"id": 3, "type": "homepresence/map/list_samples", "floor_id": floor_id})
    res = (await ws.receive_json())["result"]
    assert [s["id"] for s in res["samples"]] == [sample["id"]] and res["coverage"] == {"area_a": 1}
    await ws.send_json({"id": 4, "type": "homepresence/map/get"})
    assert "samples" not in (await ws.receive_json())["result"]["map"]

    ro = await hass_ws_client(hass, hass_read_only_access_token)
    await ro.send_json({"id": 1, "type": "homepresence/map/list_samples"})
    assert not (await ro.receive_json())["success"]

    await ws.send_json({"id": 5, "type": "homepresence/map/delete_sample", "sample_id": sample["id"]})
    assert (await ws.receive_json())["success"]
    await ws.send_json({"id": 6, "type": "homepresence/map/delete_sample", "sample_id": sample["id"]})
    assert not (await ws.receive_json())["success"]


async def test_fingerprint_places_the_person(hass: HomeAssistant):
    samples = [
        _sample("s1", "area_a", NEAR_A),
        _sample("s2", "area_a", {"SCANNER_1": -53.0, "SCANNER_2": -78.0}),
        _sample("s3", "area_b", NEAR_B),
    ]
    with patch(
        "custom_components.homepresence.coordinator.rssi", return_value={"SCANNER_1": -51.0, "SCANNER_2": -79.0}
    ):
        entry, device, _ = await _setup(hass, samples)
        await entry.runtime_data.async_refresh()
        await hass.async_block_till_done()
    sensor = er.async_get(hass).async_get_entity_id("sensor", DOMAIN, f"{entry.entry_id}_person_anna")
    st = hass.states.get(sensor)
    assert st.state == "Area A"  # Bermuda says Area B, the fingerprint knows better
    assert st.attributes["room_source"] == "fingerprint"
    assert st.attributes["room_confidence"] > 0.5
    assert st.attributes["fingerprint"]["device"] == device
    assert st.attributes["fingerprint"]["nearest"][0]["sample"] == "s1"
