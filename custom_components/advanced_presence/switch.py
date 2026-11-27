"""Guest mode: tells the integration that guests are here (counts as at least one guest)."""

from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.restore_state import RestoreEntity

from .coordinator import PresenceConfigEntry, PresenceCoordinator
from .entity import PresenceEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: PresenceConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    async_add_entities([GuestMode(entry.runtime_data)])


class GuestMode(PresenceEntity, SwitchEntity, RestoreEntity):
    _attr_translation_key = "guest_mode"
    _attr_icon = "mdi:account-heart"

    def __init__(self, coordinator: PresenceCoordinator) -> None:
        super().__init__(coordinator, "guest_mode")

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        if (last := await self.async_get_last_state()) is not None and last.state == "on":
            self.coordinator.guest_mode = True
            await self.coordinator.async_request_refresh()

    @property
    def is_on(self) -> bool:
        return self.coordinator.guest_mode

    async def async_turn_on(self, **_: Any) -> None:
        self.coordinator.guest_mode = True
        await self.coordinator.async_request_refresh()

    async def async_turn_off(self, **_: Any) -> None:
        self.coordinator.guest_mode = False
        await self.coordinator.async_request_refresh()
