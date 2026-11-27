"""Home Assistant → core: build the `Setup` from the registries and the `Signal` snapshot from the states."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from homeassistant.core import HomeAssistant, State, split_entity_id
from homeassistant.helpers import area_registry as ar
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er

from .const import (
    CONF_ENTRANCES,
    CONF_GUEST_WIFI,
    CONF_IGNORED,
    CONF_OUTSIDE_AREAS,
    CONF_OUTSIDE_ZONES,
    CONF_PEOPLE,
    CONF_PERSONS,
    CONF_VISITORS,
    DOMAIN,
)
from .core import Kind, Person, Setup, Signal, classify

DOMAINS = ("device_tracker", "binary_sensor", "sensor", "lock")


@dataclass(slots=True, frozen=True)
class EntityInfo:
    platform: str | None
    area: str | None


def entity_info(hass: HomeAssistant) -> dict[str, EntityInfo]:
    """Platform and area (own area, else the device's area) of every registered entity."""
    ent_reg, dev_reg = er.async_get(hass), dr.async_get(hass)
    out: dict[str, EntityInfo] = {}
    for e in ent_reg.entities.values():
        area = e.area_id
        if area is None and e.device_id and (dev := dev_reg.async_get(e.device_id)):
            area = dev.area_id
        out[e.entity_id] = EntityInfo(e.platform, area)
    return out


def object_id(entity_id: str) -> str:
    return split_entity_id(entity_id)[1]


def _bermuda_rooms(hass: HomeAssistant, trackers: list[str]) -> list[str]:
    """Bermuda area sensors on the same device as one of the person's trackers."""
    ent_reg = er.async_get(hass)
    rooms: list[str] = []
    for t in trackers:
        entry = ent_reg.async_get(t)
        if not entry or not entry.device_id:
            continue
        for e in er.async_entries_for_device(ent_reg, entry.device_id):
            if e.platform == "bermuda" and e.domain == "sensor" and e.entity_id.endswith("_area"):
                rooms.append(e.entity_id)
    return rooms


def _person(hass: HomeAssistant, entity_id: str, household: bool, extra: dict[str, Any]) -> Person:
    st = hass.states.get(entity_id)
    name = (st.attributes.get("friendly_name") if st else None) or object_id(entity_id).replace("_", " ").title()
    trackers = list(st.attributes.get("device_trackers") or []) if st else []
    trackers += [t for t in extra.get("trackers", []) if t not in trackers]
    rooms = list(extra.get("rooms") or []) or _bermuda_rooms(hass, trackers)
    return Person(
        id=object_id(entity_id),
        name=str(name),
        household=household,
        trackers=tuple(trackers),
        rooms=tuple(dict.fromkeys(rooms)),
        faces=tuple(extra.get("faces") or [name]),  # default: Frigate face named like the person
        lock_users=tuple(extra.get("lock_users") or [name]),
        plates=tuple(extra.get("plates") or ()),
    )


def build_setup(hass: HomeAssistant, options: dict[str, Any], info: dict[str, EntityInfo]) -> Setup:
    people = options.get(CONF_PEOPLE) or {}
    persons = [_person(hass, p, True, people.get(p, {})) for p in options.get(CONF_PERSONS) or []]
    persons += [_person(hass, p, False, people.get(p, {})) for p in options.get(CONF_VISITORS) or []]

    areas = {a.id: a.name for a in ar.async_get(hass).async_list_areas()}
    cameras = {
        object_id(eid): i.area
        for eid, i in info.items()
        if eid.startswith("camera.") and i.platform == "frigate" and i.area
    }
    zone = hass.states.get("zone.home")
    lat = zone.attributes.get("latitude") if zone else hass.config.latitude
    lon = zone.attributes.get("longitude") if zone else hass.config.longitude
    return Setup(
        persons=tuple(persons),
        areas=areas,
        outside_areas=frozenset(options.get(CONF_OUTSIDE_AREAS) or ()),
        outside_zones=frozenset(options.get(CONF_OUTSIDE_ZONES) or ()),
        entrances=frozenset(options.get(CONF_ENTRANCES) or ()),
        camera_areas=cameras,
        home=(float(lat), float(lon)) if lat is not None and lon is not None else None,
        ignored=frozenset(options.get(CONF_IGNORED) or ()),
    )


def to_signal(state: State, info: EntityInfo | None, guest_wifi: frozenset[str]) -> Signal | None:
    if info is not None and info.platform == DOMAIN:
        return None  # never read our own results back
    if state.entity_id in guest_wifi:
        kind: Kind | None = Kind.GUEST_DEVICES
    else:
        kind = classify(
            state.entity_id,
            device_class=state.attributes.get("device_class"),
            platform=info.platform if info else None,
            attrs=state.attributes,
        )
    if kind is None:
        return None
    return Signal(
        entity_id=state.entity_id,
        kind=kind,
        state=str(state.state),
        changed=state.last_changed.timestamp(),
        area=info.area if info else None,
        attrs=dict(state.attributes),
        updated=state.last_updated.timestamp(),
    )


def snapshot(hass: HomeAssistant, info: dict[str, EntityInfo], options: dict[str, Any]) -> dict[str, Signal]:
    guest_wifi = frozenset(options.get(CONF_GUEST_WIFI) or ())
    out: dict[str, Signal] = {}
    for st in hass.states.async_all(DOMAINS):
        if (s := to_signal(st, info.get(st.entity_id), guest_wifi)) is not None:
            out[s.entity_id] = s
    return out
