"""Lights off where nobody is: service (with dry run and response) and button – generic fixtures only."""

from __future__ import annotations

from homeassistant.core import HomeAssistant
from homeassistant.helpers import area_registry as ar
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import async_mock_service

from custom_components.homepresence.const import DOMAIN

from .test_integration import _setup


def _house(hass: HomeAssistant) -> dict[str, str]:
    areas = ar.async_get(hass)
    ids = {n: areas.async_create(n).id for n in ("Area A", "Area B", "Area C")}
    ent = er.async_get(hass)

    def add(domain: str, uid: str, area: str, state: str, attrs=None, labels=None) -> str:
        e = ent.async_get_or_create(domain, "test", uid)
        ent.async_update_entity(e.entity_id, area_id=ids[area], labels=set(labels or ()))
        hass.states.async_set(e.entity_id, state, attrs or {})
        return e.entity_id

    add("binary_sensor", "presence_a", "Area A", "off", {"device_class": "occupancy"})
    add("binary_sensor", "presence_b", "Area B", "on", {"device_class": "occupancy"})
    return {
        "a": add("light", "light_a", "Area A", "on"),
        "a_keep": add("light", "light_a_keep", "Area A", "on", labels={"presence_keep_on"}),
        "a_off": add("light", "light_a_off", "Area A", "off"),
        "b": add("light", "light_b", "Area B", "on"),
        "c": add("light", "light_c", "Area C", "on"),  # no sensor there: unknown, stays on
        "group": add("light", "group_a", "Area A", "on", {"entity_id": ["light.x"]}),  # a group: never on its own
        **{f"area_{k[-1].lower()}": v for k, v in ids.items()},
    }


async def test_service_turns_off_only_known_empty_areas(hass: HomeAssistant) -> None:
    house = _house(hass)
    await _setup(hass)
    calls = async_mock_service(hass, "light", "turn_off")

    preview = await hass.services.async_call(
        DOMAIN, "lights_off_unoccupied", {"dry_run": True}, blocking=True, return_response=True
    )
    assert not calls
    assert preview["off"] == [{"area_id": house["area_a"], "lights": [house["a"]]}]
    skipped = {s["area_id"]: s["reason"] for s in preview["skipped"]}
    assert skipped == {house["area_b"]: "occupied", house["area_c"]: "unknown"}

    resp = await hass.services.async_call(
        DOMAIN, "lights_off_unoccupied", {"entity_id": [house["b"]]}, blocking=True, return_response=True
    )
    assert resp["count"] == 0 and not calls  # only what the user confirmed – and that is occupied

    resp = await hass.services.async_call(DOMAIN, "lights_off_unoccupied", {}, blocking=True, return_response=True)
    assert resp["count"] == 1
    assert [c.data["entity_id"] for c in calls] == [[house["a"]]]

    resp = await hass.services.async_call(
        DOMAIN, "lights_off_unoccupied", {"exclude_areas": [house["area_a"]]}, blocking=True, return_response=True
    )
    assert resp["count"] == 0 and len(calls) == 1


async def test_button_and_area_attributes(hass: HomeAssistant) -> None:
    house = _house(hass)
    await _setup(hass)
    calls = async_mock_service(hass, "light", "turn_off")
    ent = er.async_get(hass)
    button = next(e.entity_id for e in ent.entities.values() if e.unique_id.endswith("_lights_off_unoccupied"))
    await hass.services.async_call("button", "press", {"entity_id": button}, blocking=True)
    assert [c.data["entity_id"] for c in calls] == [[house["a"]]]
    occ = next(e.entity_id for e in ent.entities.values() if e.unique_id.endswith(f"_area_{house['area_a']}"))
    assert hass.states.get(occ).attributes["known"] is True
