"""Button: lights off where nobody is (same as the service with its defaults)."""

from __future__ import annotations

from homeassistant.components.button import ButtonEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import PresenceConfigEntry, PresenceCoordinator
from .entity import PresenceEntity
from .lights_off import async_lights_off


async def async_setup_entry(
    hass: HomeAssistant, entry: PresenceConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    async_add_entities([LightsOff(entry.runtime_data)])


class LightsOff(PresenceEntity, ButtonEntity):
    _attr_translation_key = "lights_off_unoccupied"
    _attr_icon = "mdi:lightbulb-group-off-outline"

    def __init__(self, coordinator: PresenceCoordinator) -> None:
        super().__init__(coordinator, "lights_off_unoccupied")

    async def async_press(self) -> None:
        await self.coordinator.async_refresh()
        if self.coordinator.last_update_success:
            await async_lights_off(self.hass, self.coordinator.data, {})
