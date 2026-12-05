"""Which entity is which kind of signal – from HA standards only (domain, device class, source_type, platform).

Nothing house-specific: no names, no rooms. An entity that fits no rule is not used.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from .model import Kind

_DOOR_CLASSES = frozenset({"door", "garage_door", "opening"})
_PRESENCE_CLASSES = frozenset({"occupancy", "presence"})


def classify(
    entity_id: str,
    *,
    device_class: str | None = None,
    platform: str | None = None,
    attrs: Mapping[str, Any] | None = None,
    key: str | None = None,
) -> Kind | None:
    """`key` is the entity's translation_key – language-independent, unlike the entity id."""
    attrs = attrs or {}
    domain, _, object_id = entity_id.partition(".")

    if domain == "device_tracker":
        source = str(attrs.get("source_type") or "").lower()
        if source == "gps":
            return Kind.GPS
        if source == "router":
            return Kind.ROUTER
        if source in ("bluetooth_le", "bluetooth"):
            return Kind.BLE
        return None

    if domain == "binary_sensor":
        if platform == "unifiprotect":
            # UniFi Protect: "person detected" (no device class) is a camera signal; the doorbell ring sensor has
            # device class occupancy but says nothing about presence; camera motion stays motion
            if key == "person_detected":
                return Kind.CAMERA
            return Kind.MOTION if device_class == "motion" else None
        if device_class == "motion":
            return Kind.MOTION
        if device_class in _PRESENCE_CLASSES:
            # Frigate's camera/zone "person occupancy" is a camera signal, not a room sensor
            if platform == "frigate":
                return Kind.CAMERA if "person" in object_id else None
            return Kind.PRESENCE
        if device_class in _DOOR_CLASSES:
            return Kind.DOOR
        return None

    if domain == "lock":
        return Kind.LOCK

    if domain == "sensor":
        if platform == "bermuda" and object_id.endswith("_area"):
            return Kind.ROOM
        if platform == "frigate" and object_id.endswith("_person_count"):
            return Kind.CAMERA
        return None

    if domain == "event":
        if platform == "unifiprotect" and key == "vehicle":
            return Kind.PLATE  # vehicle event with the recognised licence plate
        return None

    return None
