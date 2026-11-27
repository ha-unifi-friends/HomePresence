"""Repairs: a chosen source (person, door, tracker, room sensor, guest Wi-Fi counter) no longer exists.

The issue names the missing entities. Its fix removes them from the configuration – unless that would leave no
household at all; then the issue explains that the household has to be chosen again in the options.
"""

from __future__ import annotations

from typing import Any

from homeassistant import data_entry_flow
from homeassistant.components.repairs import RepairsFlow
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers import issue_registry as ir

from .const import CONF_ENTRANCES, CONF_GUEST_WIFI, CONF_PEOPLE, CONF_PERSONS, CONF_VISITORS, DOMAIN

ISSUE_MISSING = "missing_sources"
_LISTS = (CONF_PERSONS, CONF_VISITORS, CONF_ENTRANCES, CONF_GUEST_WIFI)
_PERSON_LISTS = ("trackers", "rooms")


def issue_id(entry: ConfigEntry) -> str:
    return f"{ISSUE_MISSING}_{entry.entry_id}"


def configured_sources(options: dict[str, Any]) -> set[str]:
    """Every entity the owner chose by hand (found-automatically entities are not checked)."""
    out = {e for key in _LISTS for e in options.get(key) or ()}
    for extra in (options.get(CONF_PEOPLE) or {}).values():
        out |= {e for key in _PERSON_LISTS for e in extra.get(key) or ()}
    return out


@callback
def missing_sources(hass: HomeAssistant, options: dict[str, Any]) -> list[str]:
    reg = er.async_get(hass)
    return sorted(e for e in configured_sources(options) if hass.states.get(e) is None and reg.async_get(e) is None)


def without(options: dict[str, Any], missing: set[str]) -> dict[str, Any]:
    """The options with the missing entities removed (people of a missing person are dropped as well)."""
    new = dict(options)
    for key in _LISTS:
        if key in new:
            new[key] = [e for e in new[key] or () if e not in missing]
    people = {}
    for pid, extra in (options.get(CONF_PEOPLE) or {}).items():
        if pid in missing:
            continue
        people[pid] = {k: ([e for e in v if e not in missing] if k in _PERSON_LISTS else v) for k, v in extra.items()}
    if CONF_PEOPLE in new:
        new[CONF_PEOPLE] = people
    return new


@callback
def async_check(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Create, update or clear the issue for this entry."""
    missing = missing_sources(hass, dict(entry.options))
    if not missing:
        ir.async_delete_issue(hass, DOMAIN, issue_id(entry))
        return
    no_household_left = not without(dict(entry.options), set(missing)).get(CONF_PERSONS)
    ir.async_create_issue(
        hass,
        DOMAIN,
        issue_id(entry),
        is_fixable=not no_household_left,
        severity=ir.IssueSeverity.WARNING,
        translation_key="missing_household" if no_household_left else ISSUE_MISSING,
        translation_placeholders={"entities": ", ".join(missing)},
        data={"entry_id": entry.entry_id},
    )


class MissingSourcesFlow(RepairsFlow):
    def __init__(self, entry_id: str) -> None:
        self._entry_id = entry_id

    async def async_step_init(self, user_input: dict[str, str] | None = None) -> data_entry_flow.FlowResult:
        return await self.async_step_confirm()

    async def async_step_confirm(self, user_input: dict[str, str] | None = None) -> data_entry_flow.FlowResult:
        entry = self.hass.config_entries.async_get_entry(self._entry_id)
        if entry is None:
            return self.async_abort(reason="entry_gone")
        missing = missing_sources(self.hass, dict(entry.options))
        if user_input is not None:
            # the update listener reloads the entry, the reload checks again and clears the issue
            self.hass.config_entries.async_update_entry(entry, options=without(dict(entry.options), set(missing)))
            ir.async_delete_issue(self.hass, DOMAIN, issue_id(entry))
            return self.async_create_entry(data={})
        return self.async_show_form(step_id="confirm", description_placeholders={"entities": ", ".join(missing)})


async def async_create_fix_flow(
    hass: HomeAssistant, issue: str, data: dict[str, str | int | float | None] | None
) -> RepairsFlow:
    return MissingSourcesFlow(str((data or {}).get("entry_id") or ""))
