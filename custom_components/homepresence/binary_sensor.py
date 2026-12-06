"""Binary sensors: guests present, strangers nearby, house occupied, one per area."""

from __future__ import annotations

from typing import Any

from homeassistant.components.binary_sensor import BinarySensorDeviceClass, BinarySensorEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers import area_registry as ar
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import PresenceConfigEntry, PresenceCoordinator
from .entity import PresenceEntity, iso


async def async_setup_entry(
    hass: HomeAssistant, entry: PresenceConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    c = entry.runtime_data
    entities: list[BinarySensorEntity] = [GuestsPresent(c), StrangersNearby(c), HouseOccupied(c)]
    entities += [AreaOccupied(c, aid, name) for aid, name in c.engine.setup.areas.items()]
    async_add_entities(entities)


class GuestsPresent(PresenceEntity, BinarySensorEntity):
    _attr_translation_key = "guests_present"
    _attr_device_class = BinarySensorDeviceClass.PRESENCE

    def __init__(self, coordinator: PresenceCoordinator) -> None:
        super().__init__(coordinator, "guests_present")

    @property
    def is_on(self) -> bool:
        return self.coordinator.data.guests.count > 0

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return {"reason": "; ".join(self.coordinator.data.guests.reasons) or "no sure sign of guests"}


class StrangersNearby(PresenceEntity, BinarySensorEntity):
    _attr_translation_key = "strangers_nearby"
    _attr_device_class = BinarySensorDeviceClass.OCCUPANCY

    def __init__(self, coordinator: PresenceCoordinator) -> None:
        super().__init__(coordinator, "strangers_nearby")

    @property
    def is_on(self) -> bool:
        return self.coordinator.data.strangers.count > 0

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return {"reason": "; ".join(self.coordinator.data.strangers.reasons) or "nobody unknown outside"}


class HouseOccupied(PresenceEntity, BinarySensorEntity):
    """On = somebody is home. Off only when the house is *known* empty; unknown when it cannot be said."""

    _attr_translation_key = "house_occupied"
    _attr_device_class = BinarySensorDeviceClass.OCCUPANCY

    def __init__(self, coordinator: PresenceCoordinator) -> None:
        super().__init__(coordinator, "house_occupied")

    @property
    def is_on(self) -> bool | None:
        st = self.coordinator.data.house.state
        return True if st == "occupied" else False if st == "empty" else None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return {"reason": "; ".join(self.coordinator.data.house.reasons)}


class AreaOccupied(PresenceEntity, BinarySensorEntity):
    _attr_translation_key = "area"
    _attr_device_class = BinarySensorDeviceClass.OCCUPANCY

    def __init__(self, coordinator: PresenceCoordinator, aid: str, name: str) -> None:
        super().__init__(coordinator, f"area_{aid}")
        self._aid = aid
        self._attr_translation_placeholders = {"area": name}

    async def async_added_to_hass(self) -> None:
        """Put the sensor into its own area – once, so `area_entities()`, area targets and the area page see it.
        If the user moves or removes it later, that choice stays."""
        await super().async_added_to_hass()
        c, entry = self.coordinator, self.registry_entry
        if entry is None or self._aid in c.areas_assigned or ar.async_get(self.hass).async_get_area(self._aid) is None:
            return
        c.areas_assigned.add(self._aid)
        if entry.area_id is None:
            er.async_get(self.hass).async_update_entity(self.entity_id, area_id=self._aid)

    @property
    def is_on(self) -> bool:
        a = self.coordinator.data.areas.get(self._aid)
        return bool(a and a.occupied)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        a = self.coordinator.data.areas.get(self._aid)
        if a is None:
            return {}
        names = {p.id: p.name for p in self.coordinator.engine.setup.persons}
        return {
            "reason": a.reason,
            "until": iso(a.until),
            "details": a.details,
            "area_id": a.area,
            "outside": a.outside,
            "people": [names.get(p, p) for p in a.people],
            "count": a.count,
            "sources": a.sources,
            "known": a.known,
            "last_motion": iso(a.last_motion),
        }
