"""The integration in a real (test) Home Assistant."""

from __future__ import annotations

from datetime import timedelta
from unittest.mock import patch

from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers import area_registry as ar
from homeassistant.helpers import entity_registry as er
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_fire_time_changed

from custom_components.home_presence.const import CONF_PERSONS, CONF_VISITORS, DOMAIN

OPTIONS = {CONF_PERSONS: ["person.anna"], CONF_VISITORS: ["person.oma"]}


async def _setup(hass: HomeAssistant, options=None) -> MockConfigEntry:
    hass.states.async_set("device_tracker.anna_wifi", "home", {"source_type": "router"})
    hass.states.async_set(
        "person.anna", "home", {"friendly_name": "Anna", "device_trackers": ["device_tracker.anna_wifi"]}
    )
    hass.states.async_set(
        "person.oma", "not_home", {"friendly_name": "Oma", "device_trackers": ["device_tracker.oma_wifi"]}
    )
    hass.states.async_set("device_tracker.oma_wifi", "not_home", {"source_type": "router"})
    entry = MockConfigEntry(domain=DOMAIN, data={}, options=options or OPTIONS)
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


async def test_config_flow(hass: HomeAssistant) -> None:
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": "user"})
    assert result["type"] is FlowResultType.FORM
    fields = {str(k) for k in result["data_schema"].schema}
    assert not {f for f in fields if "frigate" in f or "zone" in f}  # no camera jargon in the first set-up
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {CONF_PERSONS: []})
    assert result["errors"] == {CONF_PERSONS: "no_persons"}
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {CONF_PERSONS: ["person.anna"]})
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["options"][CONF_PERSONS] == ["person.anna"]


async def test_entities_and_live_update(hass: HomeAssistant) -> None:
    await _setup(hass)
    ent = er.async_get(hass)
    anna = next(e.entity_id for e in ent.entities.values() if e.unique_id.endswith("_person_anna"))
    guests = next(e.entity_id for e in ent.entities.values() if e.unique_id.endswith("_guests"))
    assert hass.states.get(anna).state == "home"
    assert hass.states.get(anna).attributes["probability"] == 95  # Wi-Fi alone: odds 1 × 20
    prob = next(e.entity_id for e in ent.entities.values() if e.unique_id.endswith("_home_probability_anna"))
    assert hass.states.get(prob).state == "95"
    assert hass.states.get(prob).attributes["unit_of_measurement"] == "%"
    assert hass.states.get(guests).state == "0"

    hass.states.async_set("device_tracker.oma_wifi", "home", {"source_type": "router"})
    await hass.async_block_till_done()
    assert hass.states.get(guests).state == "1"
    assert hass.states.get(guests).attributes["visitors"] == ["Oma"]

    hass.states.async_set("device_tracker.anna_wifi", "not_home", {"source_type": "router"})
    async_fire_time_changed(hass, dt_util.utcnow() + timedelta(seconds=2))  # past the 1 s debounce
    await hass.async_block_till_done()
    assert hass.states.get(anna).state == "away"


async def test_area_sensor_and_room(hass: HomeAssistant) -> None:
    area = ar.async_get(hass).async_create("Wohnzimmer")
    ent = er.async_get(hass)
    entry = ent.async_get_or_create("binary_sensor", "test", "mmwave1")
    ent.async_update_entity(entry.entity_id, area_id=area.id)
    hass.states.async_set(entry.entity_id, "on", {"device_class": "occupancy"})
    await _setup(hass)
    occ = next(e.entity_id for e in ent.entities.values() if e.unique_id.endswith(f"_area_{area.id}"))
    assert hass.states.get(occ).state == "on"


async def test_entities_unavailable_when_evaluation_fails(hass: HomeAssistant) -> None:
    entry = await _setup(hass)
    ent = er.async_get(hass)
    house = next(e.entity_id for e in ent.entities.values() if e.unique_id.endswith("_house_occupied"))
    assert hass.states.get(house).state == "on"
    with patch.object(entry.runtime_data.engine, "evaluate", side_effect=RuntimeError("boom")):
        await entry.runtime_data.async_refresh()
        await hass.async_block_till_done()
        assert hass.states.get(house).state == "unavailable"
    await entry.runtime_data.async_refresh()
    await hass.async_block_till_done()
    assert hass.states.get(house).state == "on"


async def test_unload(hass: HomeAssistant) -> None:
    entry = await _setup(hass)
    assert await hass.config_entries.async_unload(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.state is ConfigEntryState.NOT_LOADED
    ent = er.async_get(hass)
    house = next(e.entity_id for e in ent.entities.values() if e.unique_id.endswith("_house_occupied"))
    assert hass.states.get(house).state == "unavailable"


async def test_accept_noisy_suggestion_ignores_sensor(hass: HomeAssistant) -> None:
    entry = await _setup(hass)
    await hass.services.async_call(
        DOMAIN, "accept_suggestion", {"kind": "noisy", "entity_id": "binary_sensor.katze"}, blocking=True
    )
    await hass.async_block_till_done()
    assert entry.options["ignored"] == ["binary_sensor.katze"]
    assert entry.state is ConfigEntryState.LOADED
