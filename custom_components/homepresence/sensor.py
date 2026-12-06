"""Sensors: one location per person, guests, strangers, household at home, house, suggestions."""

from __future__ import annotations

from typing import Any

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity, SensorStateClass
from homeassistant.const import PERCENTAGE, EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import PresenceConfigEntry, PresenceCoordinator
from .core.model import ARRIVING, AWAY, HOME, LEAVING, UNKNOWN, PersonResult
from .entity import PresenceEntity, iso

ICONS = {
    HOME: "mdi:home-account",
    ARRIVING: "mdi:home-import-outline",
    LEAVING: "mdi:home-export-outline",
    AWAY: "mdi:account-arrow-right",
}


async def async_setup_entry(
    hass: HomeAssistant, entry: PresenceConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    c = entry.runtime_data
    entities: list[SensorEntity] = [PersonSensor(c, p.id, p.name) for p in c.engine.setup.persons]
    entities += [PersonProbabilitySensor(c, p.id, p.name) for p in c.engine.setup.persons]
    entities += [GuestsSensor(c), StrangersSensor(c), HouseholdHomeSensor(c), HouseSensor(c), SuggestionsSensor(c)]
    async_add_entities(entities)


class PersonSensor(PresenceEntity, SensorEntity):
    """State: area name · home · arriving · leaving · away (unknown when nothing can be said)."""

    _attr_translation_key = "person"

    def __init__(self, coordinator: PresenceCoordinator, pid: str, name: str) -> None:
        super().__init__(coordinator, f"person_{pid}")
        self._pid = pid
        self._attr_translation_placeholders = {"person": name}

    @property
    def _p(self) -> PersonResult | None:
        return self.coordinator.data.persons.get(self._pid) if self.coordinator.data else None

    @property
    def native_value(self) -> str | None:
        p = self._p
        if p is None or p.state == UNKNOWN:
            return None
        if p.area:
            return self.coordinator.engine.setup.areas.get(p.area, p.area)
        return p.state

    @property
    def icon(self) -> str:
        p = self._p
        if p is None or p.state == UNKNOWN:
            return "mdi:account-question"
        return ICONS.get(p.state, "mdi:map-marker-account")

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        p = self._p
        if p is None:
            return {}
        areas = self.coordinator.engine.setup.areas
        return {
            "reason": p.reason,
            "status": "room" if p.area else p.state,
            "area_id": p.area,
            "zone": p.zone,
            "probability": p.probability,
            "home_probability": p.home_probability,
            "confidence": p.confidence,
            "household": p.household,
            "since": iso(p.since),
            "last_area": areas.get(p.last_area, p.last_area) if p.last_area else None,
            "candidate_area": areas.get(p.candidate_area, p.candidate_area) if p.candidate_area else None,
            "arrival_grace_until": iso(p.grace_until),
            "distance_m": p.distance_m,
            "sources": p.sources,
            "reasons": p.reasons,
            "evidence": p.evidence,
            **self.coordinator.room_info(self._pid),
        }


class PersonProbabilitySensor(PresenceEntity, SensorEntity):
    """How likely the person is at home (house or property), in % – handy for graphs and thresholds."""

    _attr_translation_key = "home_probability"
    _attr_native_unit_of_measurement = PERCENTAGE
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_icon = "mdi:home-percent"

    def __init__(self, coordinator: PresenceCoordinator, pid: str, name: str) -> None:
        super().__init__(coordinator, f"home_probability_{pid}")
        self._pid = pid
        self._attr_translation_placeholders = {"person": name}

    @property
    def native_value(self) -> int | None:
        p = self.coordinator.data.persons.get(self._pid) if self.coordinator.data else None
        return p.home_probability if p else None


class GuestsSensor(PresenceEntity, SensorEntity):
    _attr_translation_key = "guests"
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_icon = "mdi:account-multiple-plus"

    def __init__(self, coordinator: PresenceCoordinator) -> None:
        super().__init__(coordinator, "guests")

    @property
    def native_value(self) -> int:
        return self.coordinator.data.guests.count

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        g = self.coordinator.data.guests
        names = {p.id: p.name for p in self.coordinator.engine.setup.persons}
        return {
            "reason": "; ".join(g.reasons) or "no sure sign of guests",
            "visitors": [names.get(v, v) for v in g.visitors],
            "faces": g.faces,
            "possible": g.possible,
            "possible_reasons": g.possible_reasons,
            "estimates": g.estimates,
            "reasons": g.reasons,
        }


class StrangersSensor(PresenceEntity, SensorEntity):
    _attr_translation_key = "strangers"
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_icon = "mdi:account-alert"

    def __init__(self, coordinator: PresenceCoordinator) -> None:
        super().__init__(coordinator, "strangers")

    @property
    def native_value(self) -> int:
        return self.coordinator.data.strangers.count

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        s = self.coordinator.data.strangers
        return {
            "reason": "; ".join(s.reasons) or "nobody unknown outside",
            "cameras": s.cameras,
            "zones": s.zones,
            "since": iso(s.since),
            "longest_s": s.longest_s,
            "reasons": s.reasons,
        }


class HouseholdHomeSensor(PresenceEntity, SensorEntity):
    _attr_translation_key = "household_home"
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_icon = "mdi:home-group"

    def __init__(self, coordinator: PresenceCoordinator) -> None:
        super().__init__(coordinator, "household_home")

    @property
    def native_value(self) -> int:
        return self.coordinator.data.house.household_home


class HouseSensor(PresenceEntity, SensorEntity):
    _attr_translation_key = "house"
    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = ["occupied", "empty"]
    _attr_icon = "mdi:home-search"

    def __init__(self, coordinator: PresenceCoordinator) -> None:
        super().__init__(coordinator, "house")

    @property
    def native_value(self) -> str | None:
        st = self.coordinator.data.house.state
        return st if st in self._attr_options else None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        h = self.coordinator.data.house
        return {"reason": "; ".join(h.reasons), "arriving": h.arriving, "reasons": h.reasons}


class SuggestionsSensor(PresenceEntity, SensorEntity):
    _attr_translation_key = "suggestions"
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_icon = "mdi:lightbulb-on-outline"

    def __init__(self, coordinator: PresenceCoordinator) -> None:
        super().__init__(coordinator, "suggestions")

    @property
    def native_value(self) -> int:
        return len(self.coordinator.data.suggestions)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return {
            "suggestions": [
                {"kind": s.kind, "entity_id": s.entity_id, "person": s.person, "detail": s.detail}
                for s in self.coordinator.data.suggestions[:20]
            ]
        }
