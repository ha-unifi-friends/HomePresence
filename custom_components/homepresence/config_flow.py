"""Set-up in the UI: who lives here, who visits, what is outside, which doors are entrances.

Everything else is found automatically (trackers of the HA persons, Bermuda room sensors on the same device,
motion / presence / door sensors with their areas, Frigate cameras and their areas).
"""

from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant.config_entries import ConfigFlow, ConfigFlowResult, OptionsFlow
from homeassistant.core import callback
from homeassistant.helpers import selector

from .const import (
    CONF_ARRIVAL_GRACE,
    CONF_ENTRANCES,
    CONF_FLOOR_PANEL,
    CONF_FP_CONFIRM,
    CONF_GUEST_WIFI,
    CONF_OUTSIDE_AREAS,
    CONF_OUTSIDE_ZONES,
    CONF_PEOPLE,
    CONF_PERSONS,
    CONF_VISITORS,
    DEFAULT_ARRIVAL_GRACE,
    DEFAULT_FLOOR_PANEL,
    DEFAULT_FP_CONFIRM,
    DOMAIN,
    NAME,
)

_PERSONS = selector.EntitySelector(selector.EntitySelectorConfig(domain="person", multiple=True))
_AREAS = selector.AreaSelector(selector.AreaSelectorConfig(multiple=True))
_DOORS = selector.EntitySelector(
    selector.EntitySelectorConfig(
        domain="binary_sensor", device_class=["door", "garage_door", "opening"], multiple=True
    )
)
_SENSORS = selector.EntitySelector(selector.EntitySelectorConfig(domain="sensor", multiple=True))
_TRACKERS = selector.EntitySelector(selector.EntitySelectorConfig(domain="device_tracker", multiple=True))
_TEXT = selector.TextSelector()
_TEXTS = selector.TextSelector(selector.TextSelectorConfig(multiple=True))
_MINUTES = selector.NumberSelector(
    selector.NumberSelectorConfig(
        min=0, max=30, step=1, mode=selector.NumberSelectorMode.BOX, unit_of_measurement="min"
    )
)


def _general_schema(d: dict[str, Any], *, advanced: bool = False) -> vol.Schema:
    """First set-up: only what everybody needs. Options add the rarely needed outside camera zones."""
    fields: dict[Any, Any] = {
        vol.Required(CONF_PERSONS, default=d.get(CONF_PERSONS, [])): _PERSONS,
        vol.Optional(CONF_VISITORS, default=d.get(CONF_VISITORS, [])): _PERSONS,
        vol.Optional(CONF_OUTSIDE_AREAS, default=d.get(CONF_OUTSIDE_AREAS, [])): _AREAS,
        vol.Optional(CONF_ENTRANCES, default=d.get(CONF_ENTRANCES, [])): _DOORS,
        vol.Optional(CONF_GUEST_WIFI, default=d.get(CONF_GUEST_WIFI, [])): _SENSORS,
    }
    if advanced:
        fields[vol.Optional(CONF_OUTSIDE_ZONES, default=d.get(CONF_OUTSIDE_ZONES, []))] = _TEXTS
        fields[vol.Optional(CONF_ARRIVAL_GRACE, default=d.get(CONF_ARRIVAL_GRACE, DEFAULT_ARRIVAL_GRACE))] = _MINUTES
        fields[vol.Optional(CONF_FLOOR_PANEL, default=d.get(CONF_FLOOR_PANEL, DEFAULT_FLOOR_PANEL))] = bool
        fields[vol.Optional(CONF_FP_CONFIRM, default=d.get(CONF_FP_CONFIRM, DEFAULT_FP_CONFIRM))] = _CONFIRM
    return vol.Schema(fields)


_CONFIRM = selector.NumberSelector(
    selector.NumberSelectorConfig(min=1, max=10, step=1, mode=selector.NumberSelectorMode.BOX)
)


def _check(user_input: dict[str, Any]) -> dict[str, str]:
    errors: dict[str, str] = {}
    if not user_input.get(CONF_PERSONS):
        errors[CONF_PERSONS] = "no_persons"
    elif set(user_input.get(CONF_PERSONS, [])) & set(user_input.get(CONF_VISITORS, [])):
        errors[CONF_VISITORS] = "visitor_is_household"
    return errors


class PresenceConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            errors = _check(user_input)
            if not errors:
                return self.async_create_entry(title=NAME, data={}, options=user_input)
        return self.async_show_form(step_id="user", data_schema=_general_schema(user_input or {}), errors=errors)

    @staticmethod
    @callback
    def async_get_options_flow(_entry: Any) -> PresenceOptionsFlow:
        return PresenceOptionsFlow()


class PresenceOptionsFlow(OptionsFlow):
    def __init__(self) -> None:
        self._person: str | None = None

    async def async_step_init(self, _user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        return self.async_show_menu(step_id="init", menu_options=["general", "pick_person"])

    async def async_step_general(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            errors = _check(user_input)
            if not errors:
                return self.async_create_entry(data={**self.config_entry.options, **user_input})
        return self.async_show_form(
            step_id="general",
            data_schema=_general_schema(user_input or dict(self.config_entry.options), advanced=True),
            errors=errors,
        )

    async def async_step_pick_person(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        o = self.config_entry.options
        persons = [*o.get(CONF_PERSONS, []), *o.get(CONF_VISITORS, [])]
        if user_input is not None:
            self._person = user_input["person"]
            return await self.async_step_person()
        return self.async_show_form(
            step_id="pick_person",
            data_schema=vol.Schema(
                {
                    vol.Required("person"): selector.EntitySelector(
                        selector.EntitySelectorConfig(include_entities=persons)
                    )
                }
            ),
        )

    async def async_step_person(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        assert self._person is not None
        people = {k: dict(v) for k, v in (self.config_entry.options.get(CONF_PEOPLE) or {}).items()}
        if user_input is not None:
            people[self._person] = {k: v for k, v in user_input.items() if v}
            return self.async_create_entry(data={**self.config_entry.options, CONF_PEOPLE: people})
        d = people.get(self._person, {})
        return self.async_show_form(
            step_id="person",
            description_placeholders={"person": self._person},
            data_schema=vol.Schema(
                {
                    vol.Optional("trackers", default=d.get("trackers", [])): _TRACKERS,
                    vol.Optional("rooms", default=d.get("rooms", [])): _SENSORS,
                    vol.Optional("faces", default=d.get("faces", [])): _TEXTS,
                    vol.Optional("lock_users", default=d.get("lock_users", [])): _TEXTS,
                    vol.Optional("plates", default=d.get("plates", [])): _TEXTS,
                }
            ),
        )
