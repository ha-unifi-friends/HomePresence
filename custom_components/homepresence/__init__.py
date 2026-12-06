"""HomePresence – who is where, guests, strangers. Local, explainable, built on HA standards."""

from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant, ServiceCall, ServiceResponse, SupportsResponse
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.dispatcher import async_dispatcher_send

from .const import (
    CONF_FLOOR_PANEL,
    CONF_IGNORED,
    CONF_PEOPLE,
    CONF_PERSONS,
    CONF_VISITORS,
    DEFAULT_FLOOR_PANEL,
    DOMAIN,
    SERVICE_ACCEPT,
    SERVICE_DISMISS,
    SERVICE_EXPLAIN,
    SERVICE_LIGHTS_OFF,
)
from .coordinator import PresenceConfigEntry, PresenceCoordinator
from .explain import explain
from .frontend import async_register_card, async_register_panel, async_remove_panel
from .lights_off import DEFAULT_GRACE_MIN, async_lights_off
from .live import SIGNAL_LIVE
from .websocket import async_setup_floorplans

PLATFORMS = [Platform.BINARY_SENSOR, Platform.BUTTON, Platform.SENSOR, Platform.SWITCH]
CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)

SUGGESTION_KINDS = ["noisy", "belongs_to", "stationary", "no_area", "no_local_tracker", "stale_tracker"]
SUGGESTION_SCHEMA = vol.Schema(
    {
        vol.Required("kind"): vol.In(
            ["noisy", "belongs_to", "stationary", "no_area", "no_local_tracker", "stale_tracker"]
        ),
        vol.Required("entity_id"): cv.entity_id,
        vol.Optional("person"): cv.string,
    }
)
LIGHTS_OFF_SCHEMA = vol.Schema(
    {
        vol.Optional("floor_id"): cv.string,
        vol.Optional("exclude_areas", default=[]): vol.All(cv.ensure_list, [cv.string]),
        vol.Optional("exclude_labels", default=[]): vol.All(cv.ensure_list, [cv.string]),
        vol.Optional("grace_minutes", default=DEFAULT_GRACE_MIN): vol.All(vol.Coerce(float), vol.Range(min=0, max=240)),
        vol.Optional("include_outdoor", default=False): cv.boolean,
        vol.Optional("dry_run", default=False): cv.boolean,
        vol.Optional("entity_id"): cv.entity_ids,  # only these lights (the ones a user confirmed)
    }
)


async def async_setup(hass: HomeAssistant, _config: dict[str, Any]) -> bool:
    await async_setup_floorplans(hass)
    await async_register_card(hass)

    async def handle(call: ServiceCall) -> None:
        entries = hass.config_entries.async_loaded_entries(DOMAIN)
        if not entries:
            raise ServiceValidationError("HomePresence is not set up")
        entry: PresenceConfigEntry = entries[0]
        coord = entry.runtime_data
        kind, eid, person = call.data["kind"], call.data["entity_id"], call.data.get("person")
        coord.engine.learner.dismiss(kind, eid, person)
        # set-up hints (no_area, no_local_tracker, stale_tracker) change nothing themselves: accepting = dismissing
        if call.service == SERVICE_ACCEPT and kind in ("noisy", "stationary", "belongs_to"):
            options = dict(entry.options)
            if kind in ("noisy", "stationary"):
                options[CONF_IGNORED] = sorted({*options.get(CONF_IGNORED, []), eid})
            elif kind == "belongs_to":
                pid = next(
                    (
                        p
                        for p in [*options.get(CONF_PERSONS, []), *options.get(CONF_VISITORS, [])]
                        if p.endswith(f".{person}")
                    ),
                    None,
                )
                if pid is None:
                    raise ServiceValidationError(f"unknown person: {person}")
                people = {k: dict(v) for k, v in (options.get(CONF_PEOPLE) or {}).items()}
                extra = people.setdefault(pid, {})
                extra["trackers"] = sorted({*extra.get("trackers", []), eid})
                options[CONF_PEOPLE] = people
            await coord.async_save()
            hass.config_entries.async_update_entry(entry, options=options)  # reloads via the update listener
            return
        await coord.async_save()
        await coord.async_request_refresh()

    async def handle_explain(call: ServiceCall) -> ServiceResponse:
        entries = hass.config_entries.async_loaded_entries(DOMAIN)
        if not entries:
            raise ServiceValidationError("HomePresence is not set up")
        try:
            return explain(hass, entries[0].runtime_data, call.data["entity_id"])
        except ValueError as err:
            raise ServiceValidationError(str(err)) from err

    hass.services.async_register(
        DOMAIN,
        SERVICE_EXPLAIN,
        handle_explain,
        schema=vol.Schema({vol.Required("entity_id"): cv.entity_id}),
        supports_response=SupportsResponse.ONLY,
    )

    async def handle_lights_off(call: ServiceCall) -> ServiceResponse:
        entries = hass.config_entries.async_loaded_entries(DOMAIN)
        if not entries:
            raise ServiceValidationError("HomePresence is not set up")
        coord: PresenceCoordinator = entries[0].runtime_data
        await coord.async_refresh()  # decide on the state of now, not of the last 20 s
        if not coord.last_update_success:
            raise ServiceValidationError("HomePresence could not evaluate – no light is switched off")
        response = await async_lights_off(hass, coord.data, dict(call.data))
        return response if call.return_response else None

    hass.services.async_register(
        DOMAIN,
        SERVICE_LIGHTS_OFF,
        handle_lights_off,
        schema=LIGHTS_OFF_SCHEMA,
        supports_response=SupportsResponse.OPTIONAL,
    )
    hass.services.async_register(DOMAIN, SERVICE_ACCEPT, handle, schema=SUGGESTION_SCHEMA)
    hass.services.async_register(DOMAIN, SERVICE_DISMISS, handle, schema=SUGGESTION_SCHEMA)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: PresenceConfigEntry) -> bool:
    coordinator = PresenceCoordinator(hass, entry)
    await coordinator.async_start()
    entry.async_on_unload(coordinator.async_unsubscribe)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(_reload))
    if entry.options.get(CONF_FLOOR_PANEL, DEFAULT_FLOOR_PANEL):
        await async_register_panel(hass)
        entry.async_on_unload(lambda: async_remove_panel(hass))
    return True


async def async_unload_entry(hass: HomeAssistant, entry: PresenceConfigEntry) -> bool:
    ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if ok:
        await entry.runtime_data.async_save()
        async_dispatcher_send(hass, SIGNAL_LIVE)  # open cards: not loaded any more
    return ok


async def _reload(hass: HomeAssistant, entry: PresenceConfigEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)
