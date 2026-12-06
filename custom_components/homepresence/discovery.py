"""Home Assistant → core: build the `Setup` from the registries and the `Signal` snapshot from the states."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from homeassistant.core import HomeAssistant, State, split_entity_id
from homeassistant.helpers import area_registry as ar
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers import floor_registry as fr

from .const import (
    CONF_ARRIVAL_GRACE,
    CONF_ENTRANCES,
    CONF_GUEST_WIFI,
    CONF_IGNORED,
    CONF_OUTSIDE_AREAS,
    CONF_OUTSIDE_ZONES,
    CONF_PEOPLE,
    CONF_PERSONS,
    CONF_VISITORS,
    DEFAULT_ARRIVAL_GRACE,
    DOMAIN,
)
from .core import Kind, Person, Setup, Signal, Timings, classify

DOMAINS = ("device_tracker", "binary_sensor", "sensor", "lock", "event")


@dataclass(slots=True, frozen=True)
class EntityInfo:
    platform: str | None
    area: str | None
    key: str | None = None  # translation_key – names the entity's role independent of language and entity id


def entity_info(hass: HomeAssistant) -> dict[str, EntityInfo]:
    """Platform, area (own area, else the device's area) and translation key of every registered entity."""
    ent_reg, dev_reg = er.async_get(hass), dr.async_get(hass)
    out: dict[str, EntityInfo] = {}
    for e in ent_reg.entities.values():
        area = e.area_id
        if area is None and e.device_id and (dev := dev_reg.async_get(e.device_id)):
            area = dev.area_id
        out[e.entity_id] = EntityInfo(e.platform, area, e.translation_key)
    return out


def object_id(entity_id: str) -> str:
    return split_entity_id(entity_id)[1]


def _device_keys(dev: dr.DeviceEntry | None) -> set[tuple[str, str]]:
    """What identifies the physical device: identifiers and connections (e.g. ("private_ble_device", <key>)).
    Bermuda creates its own device for a Private BLE Device phone, but with the same identifier."""
    if dev is None:
        return set()
    return {tuple(x) for x in dev.identifiers} | {tuple(x) for x in dev.connections}  # type: ignore[misc]


def _tracker_devices(hass: HomeAssistant, trackers: list[str]) -> tuple[set[str], set[tuple[str, str]]]:
    """Device ids and device keys of a person's trackers."""
    ent_reg, dev_reg = er.async_get(hass), dr.async_get(hass)
    ids: set[str] = set()
    keys: set[tuple[str, str]] = set()
    for t in trackers:
        entry = ent_reg.async_get(t)
        if entry and entry.device_id:
            ids.add(entry.device_id)
            keys |= _device_keys(dev_reg.async_get(entry.device_id))
    return ids, keys


def all_devices(hass: HomeAssistant) -> list[dr.DeviceEntry]:
    """Every device entry – iterating the registry gives entries in new Home Assistant versions, ids in old ones."""
    reg = dr.async_get(hass)
    return [d for x in reg.devices if (d := x if isinstance(x, dr.DeviceEntry) else reg.async_get(x)) is not None]


def _same_phone_devices(hass: HomeAssistant, trackers: list[str]) -> set[str]:
    """The trackers' own devices plus every other device that shares a device key with one of them."""
    ids, keys = _tracker_devices(hass, trackers)
    if keys:
        ids |= {d.id for d in all_devices(hass) if _device_keys(d) & keys}
    return ids


def _bermuda_rooms(hass: HomeAssistant, devices: set[str]) -> list[str]:
    """Bermuda area sensors on the same device as a tracker, or on a Bermuda device of the same phone."""
    ent_reg = er.async_get(hass)
    return sorted(
        e.entity_id
        for d in devices
        for e in er.async_entries_for_device(ent_reg, d)
        if e.platform == "bermuda" and e.domain == "sensor" and e.entity_id.endswith("_area")
    )


def _linked_trackers(hass: HomeAssistant, devices: set[str], own: list[str]) -> list[str]:
    """Other device_trackers of the same phone (e.g. Bermuda's tracker for a Private BLE Device)."""
    ent_reg = er.async_get(hass)
    return sorted(
        e.entity_id
        for d in devices
        for e in er.async_entries_for_device(ent_reg, d)
        if e.domain == "device_tracker" and e.entity_id not in own
    )


def scanner_areas(hass: HomeAssistant) -> dict[str, str]:
    """Bluetooth scanner address → area of the device behind it.

    Remote scanners (Shelly, ESPHome …) are registered as Bluetooth config entries whose unique id is the scanner
    address and whose data names the source device; a local adapter has its own device under its entry."""
    dev_reg = dr.async_get(hass)
    out: dict[str, str] = {}
    for entry in hass.config_entries.async_entries("bluetooth"):
        address = (entry.unique_id or "").upper()
        if not address:
            continue
        devices = []
        if source_device := (entry.data or {}).get("source_device_id"):
            devices.append(dev_reg.async_get(source_device))
        devices += dr.async_entries_for_config_entry(dev_reg, entry.entry_id)
        area = next((d.area_id for d in devices if d is not None and d.area_id), None)
        if area:
            out[address] = area
    return out


def _person(hass: HomeAssistant, entity_id: str, household: bool, extra: dict[str, Any]) -> Person:
    st = hass.states.get(entity_id)
    name = (st.attributes.get("friendly_name") if st else None) or object_id(entity_id).replace("_", " ").title()
    trackers = list(st.attributes.get("device_trackers") or []) if st else []
    trackers += [t for t in extra.get("trackers", []) if t not in trackers]
    devices = _same_phone_devices(hass, trackers)
    rooms = list(extra.get("rooms") or []) or _bermuda_rooms(hass, devices)
    return Person(
        id=object_id(entity_id),
        name=str(name),
        household=household,
        trackers=tuple(trackers),
        rooms=tuple(dict.fromkeys(rooms)),
        faces=tuple(extra.get("faces") or [name]),  # default: Frigate face named like the person
        lock_users=tuple(extra.get("lock_users") or [name]),
        plates=tuple(extra.get("plates") or ()),
        linked=tuple(_linked_trackers(hass, devices, trackers)),
    )


def build_setup(hass: HomeAssistant, options: dict[str, Any], info: dict[str, EntityInfo]) -> Setup:
    people = options.get(CONF_PEOPLE) or {}
    persons = [_person(hass, p, True, people.get(p, {})) for p in options.get(CONF_PERSONS) or []]
    persons += [_person(hass, p, False, people.get(p, {})) for p in options.get(CONF_VISITORS) or []]

    area_list = list(ar.async_get(hass).async_list_areas())
    areas = {a.id: a.name for a in area_list}
    area_floors = {a.id: a.floor_id for a in area_list if a.floor_id}
    floors = {f.floor_id: f.name for f in fr.async_get(hass).async_list_floors()}
    cameras = {
        object_id(eid): i.area
        for eid, i in info.items()
        if eid.startswith("camera.") and i.platform == "frigate" and i.area
    }
    # Nuki over MQTT: lock entity unique id "<lock id>_lock" – only to name the lock in reasons
    lock_names = {
        e.unique_id.removesuffix("_lock").upper(): e.entity_id
        for e in er.async_get(hass).entities.values()
        if e.domain == "lock" and e.platform == "mqtt" and e.unique_id.endswith("_lock")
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
        lock_names=lock_names,
        home=(float(lat), float(lon)) if lat is not None and lon is not None else None,
        ignored=frozenset(options.get(CONF_IGNORED) or ()),
        scanner_areas=scanner_areas(hass),
        area_floors=area_floors,
        floors=floors,
        timings=Timings(arrival_grace=60.0 * float(options.get(CONF_ARRIVAL_GRACE, DEFAULT_ARRIVAL_GRACE))),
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
            key=info.key if info else None,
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
        reported=state.last_reported.timestamp(),
    )


def snapshot(hass: HomeAssistant, info: dict[str, EntityInfo], options: dict[str, Any]) -> dict[str, Signal]:
    guest_wifi = frozenset(options.get(CONF_GUEST_WIFI) or ())
    out: dict[str, Signal] = {}
    for st in hass.states.async_all(DOMAINS):
        if (s := to_signal(st, info.get(st.entity_id), guest_wifi)) is not None:
            out[s.entity_id] = s
    return out
