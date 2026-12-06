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

from custom_components.homepresence.const import CONF_PERSONS, CONF_VISITORS, DOMAIN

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


async def test_repair_issue_for_missing_entrance_and_fix(hass: HomeAssistant) -> None:
    from homeassistant.helpers import issue_registry as ir

    from custom_components.homepresence.const import CONF_ENTRANCES
    from custom_components.homepresence.repairs import MissingSourcesFlow, issue_id

    entry = await _setup(hass, {**OPTIONS, CONF_ENTRANCES: ["binary_sensor.weg"]})
    hass.bus.async_fire("homeassistant_started")  # the check waits for Home Assistant to be up
    await hass.async_block_till_done()
    issue = ir.async_get(hass).async_get_issue(DOMAIN, issue_id(entry))
    assert issue is not None and issue.is_fixable
    assert issue.translation_placeholders == {"entities": "binary_sensor.weg"}

    flow = MissingSourcesFlow(entry.entry_id)
    flow.hass = hass
    result = await flow.async_step_init()
    assert result["step_id"] == "confirm"
    await flow.async_step_confirm({})
    await hass.async_block_till_done()
    assert entry.options[CONF_ENTRANCES] == []
    assert ir.async_get(hass).async_get_issue(DOMAIN, issue_id(entry)) is None


async def test_repair_issue_when_household_is_gone(hass: HomeAssistant) -> None:
    from homeassistant.helpers import issue_registry as ir

    from custom_components.homepresence.repairs import issue_id

    entry = await _setup(hass, {CONF_PERSONS: ["person.gibts_nicht"]})
    hass.bus.async_fire("homeassistant_started")
    await hass.async_block_till_done()
    issue = ir.async_get(hass).async_get_issue(DOMAIN, issue_id(entry))
    assert issue is not None and not issue.is_fixable
    assert issue.translation_key == "missing_household"


async def test_diagnostics_hide_names(hass: HomeAssistant) -> None:
    import json

    from custom_components.homepresence.diagnostics import async_get_config_entry_diagnostics

    entry = await _setup(hass)
    diag = await async_get_config_entry_diagnostics(hass, entry)
    text = json.dumps(diag)
    for secret in ("Anna", "Oma", "anna", "oma_wifi", "person.oma"):
        assert secret not in text
    assert diag["options"]["household"] == 1
    assert diag["result"]["persons"]["person_1"]["state"] == "home"
    assert diag["signals"]["router"] == 2


async def test_bermuda_device_of_a_private_ble_phone_and_scanner_areas(hass: HomeAssistant) -> None:
    """Bermuda creates its own device for a Private BLE Device phone, with the same identifier."""
    from homeassistant.helpers import device_registry as dr

    from custom_components.homepresence.discovery import build_setup, entity_info, scanner_areas

    dev_reg, ent_reg = dr.async_get(hass), er.async_get(hass)
    area = ar.async_get(hass).async_create("Stube")
    key = ("private_ble_device", "not-a-real-key")

    pble_entry = MockConfigEntry(domain="private_ble_device")
    pble_entry.add_to_hass(hass)
    pble_dev = dev_reg.async_get_or_create(config_entry_id=pble_entry.entry_id, identifiers={key})
    tracker = ent_reg.async_get_or_create("device_tracker", "private_ble_device", "t1", device_id=pble_dev.id)

    bermuda_entry = MockConfigEntry(domain="bermuda")
    bermuda_entry.add_to_hass(hass)
    bermuda_dev = dev_reg.async_get_or_create(
        config_entry_id=bermuda_entry.entry_id, identifiers={key, ("bermuda", "x")}
    )
    room = ent_reg.async_get_or_create(
        "sensor", "bermuda", "phone_area", suggested_object_id="phone_area", device_id=bermuda_dev.id
    )
    twin = ent_reg.async_get_or_create(
        "device_tracker",
        "bermuda",
        "phone_tracker",
        suggested_object_id="phone_bermuda_tracker",
        device_id=bermuda_dev.id,
    )
    ent_reg.async_get_or_create("sensor", "bermuda", "other_area", suggested_object_id="other_area")  # another phone

    shelly_entry = MockConfigEntry(domain="shelly")
    shelly_entry.add_to_hass(hass)
    shelly = dev_reg.async_get_or_create(config_entry_id=shelly_entry.entry_id, identifiers={("shelly", "s1")})
    dev_reg.async_update_device(shelly.id, area_id=area.id)
    MockConfigEntry(
        domain="bluetooth",
        unique_id="AA:BB:CC:00:00:01",
        data={"source_device_id": shelly.id, "source_domain": "shelly"},
    ).add_to_hass(hass)

    hass.states.async_set("person.anna", "home", {"friendly_name": "Anna", "device_trackers": [tracker.entity_id]})
    setup = build_setup(hass, {CONF_PERSONS: ["person.anna"]}, entity_info(hass))
    anna = setup.persons[0]
    assert anna.rooms == (room.entity_id,)
    assert anna.linked == (twin.entity_id,)
    assert scanner_areas(hass) == {"AA:BB:CC:00:00:01": area.id}


async def test_explain_service_and_logbook_events(hass: HomeAssistant) -> None:
    entry = await _setup(hass)
    ent = er.async_get(hass)
    anna = next(e.entity_id for e in ent.entities.values() if e.unique_id == f"{entry.entry_id}_person_anna")
    assert hass.states.get(anna).attributes["reason"].startswith("at home: device_tracker.anna_wifi")

    result = await hass.services.async_call(DOMAIN, "explain", {"entity_id": anna}, blocking=True, return_response=True)
    assert result["person"] == "Anna"
    assert result["state"] == "home"
    assert result["probability"] == 95
    assert any("anna_wifi" in x for x in result["evidence"])

    events = []
    hass.bus.async_listen("homepresence_change", lambda ev: events.append(ev.data))
    hass.states.async_set("device_tracker.anna_wifi", "not_home", {"source_type": "router"})
    async_fire_time_changed(hass, dt_util.utcnow() + timedelta(seconds=2))
    await hass.async_block_till_done()
    assert any(ev["entity_id"] == anna and ev["message"].startswith("Anna: away") for ev in events)


async def test_area_sensor_is_put_into_its_area_once(hass: HomeAssistant) -> None:
    area = ar.async_get(hass).async_create("Küche")
    entry = await _setup(hass)
    ent = er.async_get(hass)
    occ = next(e for e in ent.entities.values() if e.unique_id.endswith(f"_area_{area.id}"))
    assert occ.area_id == area.id  # area_entities("küche") now finds it

    ent.async_update_entity(occ.entity_id, area_id=None)  # the user takes it out again
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert ent.async_get(occ.entity_id).area_id is None  # that choice stays


async def test_unifi_protect_person_detected_by_translation_key(hass: HomeAssistant) -> None:
    area = ar.async_get(hass).async_create("Eingang")
    ent = er.async_get(hass)
    cam = ent.async_get_or_create(
        "binary_sensor", "unifiprotect", "aa_smart_obj_person", translation_key="person_detected"
    )
    ent.async_update_entity(cam.entity_id, area_id=area.id)
    ring = ent.async_get_or_create("binary_sensor", "unifiprotect", "aa_doorbell", translation_key="doorbell")
    hass.states.async_set(cam.entity_id, "on", {})
    hass.states.async_set(ring.entity_id, "on", {"device_class": "occupancy"})  # a ring is no presence
    await _setup(hass)
    occ = next(e.entity_id for e in ent.entities.values() if e.unique_id.endswith(f"_area_{area.id}"))
    assert hass.states.get(occ).state == "on"
    assert hass.states.get(occ).attributes["sources"] == [cam.entity_id]


async def test_nuki_keypad_over_mqtt(hass: HomeAssistant, mqtt_mock) -> None:
    from pytest_homeassistant_custom_component.common import async_fire_mqtt_message  # noqa: PLC0415

    from custom_components.homepresence.const import CONF_PEOPLE  # noqa: PLC0415

    hass.states.async_set("device_tracker.anna_wifi", "not_home", {"source_type": "router"})
    options = {**OPTIONS, CONF_PEOPLE: {"person.anna": {"lock_users": ["7"]}}}
    entry = await _setup(hass, options)
    hass.states.async_set("device_tracker.anna_wifi", "not_home", {"source_type": "router"})
    await entry.runtime_data.async_refresh()
    ent = er.async_get(hass)
    anna = next(e.entity_id for e in ent.entities.values() if e.unique_id.endswith("_person_anna"))
    assert hass.states.get(anna).state == "away"

    async_fire_mqtt_message(hass, "nuki/3A1B/lockActionEvent", "1,0,42,7,2")
    await hass.async_block_till_done()
    async_fire_time_changed(hass, dt_util.utcnow() + timedelta(seconds=2))
    await hass.async_block_till_done()
    assert hass.states.get(anna).state == "home"


async def test_arrival_grace_option(hass: HomeAssistant) -> None:
    entry = await _setup(hass)
    assert entry.runtime_data.engine.setup.timings.arrival_grace == 300  # default 5 min
    result = await hass.config_entries.options.async_init(entry.entry_id)
    result = await hass.config_entries.options.async_configure(result["flow_id"], {"next_step_id": "general"})
    assert "arrival_grace_minutes" in {str(k) for k in result["data_schema"].schema}
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {**OPTIONS, "arrival_grace_minutes": 2}
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    await hass.async_block_till_done()
    assert entry.runtime_data.engine.setup.timings.arrival_grace == 120
