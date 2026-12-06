"""Bluetooth for the fingerprint: which address a phone uses now, and how strongly each scanner hears it.

Only public Home Assistant APIs: `bluetooth.async_scanner_devices_by_address`. Phones rotate their address; the
current one comes from the Bermuda area sensor (`current_mac`) or the Private BLE Device tracker (`current_address`).
"""

from __future__ import annotations

import time
from collections.abc import Iterable

from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er

FRESH_S = 30.0  # an advertisement older than this says nothing about where the phone is now
ADDRESS_ATTRS = ("current_mac", "current_address")


def _monotonic() -> float:
    try:
        from bluetooth_data_tools import monotonic_time_coarse  # noqa: PLC0415 – comes with HA's bluetooth

        return monotonic_time_coarse()
    except ImportError:  # pragma: no cover
        return time.monotonic()


def address_of(hass: HomeAssistant, entity_ids: Iterable[str]) -> str | None:
    """The address a phone uses right now: from its Bermuda / Private BLE Device entities, else its device."""
    ids = list(entity_ids)
    for eid in ids:
        st = hass.states.get(eid)
        if st is None:
            continue
        for attr in ADDRESS_ATTRS:
            if isinstance(value := st.attributes.get(attr), str) and len(value) == 17:
                return value.upper()
    ents, devs = er.async_get(hass), dr.async_get(hass)
    for eid in ids:
        entry = ents.async_get(eid)
        dev = devs.async_get(entry.device_id) if entry and entry.device_id else None
        for kind, value in dev.connections if dev else ():
            if kind == dr.CONNECTION_BLUETOOTH:
                return value.upper()
    return None


def device_of(hass: HomeAssistant, entity_ids: Iterable[str]) -> str | None:
    """The device id samples are recorded for (the first entity that has a device)."""
    ents = er.async_get(hass)
    for eid in entity_ids:
        entry = ents.async_get(eid)
        if entry and entry.device_id:
            return entry.device_id
    return None


def rssi(hass: HomeAssistant, address: str | None) -> dict[str, float]:
    """Scanner source → RSSI of the latest fresh advertisement of `address` (empty without Bluetooth)."""
    return {src: value for src, (value, _seen) in heard(hass, address).items()}


def heard(hass: HomeAssistant, address: str | None) -> dict[str, tuple[float, float | None]]:
    """Scanner source → (RSSI, when the advertisement was seen) – the time tells a new advertisement from the
    same one read again."""
    if not address or "bluetooth" not in hass.config.components:
        return {}
    from homeassistant.components import bluetooth  # noqa: PLC0415 – only when Bluetooth is set up

    now = _monotonic()
    out: dict[str, tuple[float, float | None]] = {}
    for found in bluetooth.async_scanner_devices_by_address(hass, address, connectable=False):
        seen = getattr(found.scanner, "discovered_device_timestamps", {}).get(found.ble_device.address)
        if seen is not None and now - seen > FRESH_S:
            continue
        if (value := found.advertisement.rssi) is not None:
            out[str(found.scanner.source).upper()] = (float(value), seen)
    return out
