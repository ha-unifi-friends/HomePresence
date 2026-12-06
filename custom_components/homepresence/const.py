"""Constants of HomePresence."""

from __future__ import annotations

from datetime import timedelta
from typing import Final

DOMAIN: Final = "homepresence"
NAME: Final = "HomePresence"

CONF_PERSONS: Final = "persons"  # household (person entities)
CONF_VISITORS: Final = "visitors"  # regular visitors (person entities)
CONF_OUTSIDE_AREAS: Final = "outside_areas"
CONF_ENTRANCES: Final = "entrances"
CONF_GUEST_WIFI: Final = "guest_wifi"
CONF_FRIGATE_PREFIX: Final = "frigate_prefix"
CONF_OUTSIDE_ZONES: Final = "outside_zones"
CONF_IGNORED: Final = "ignored"
CONF_ARRIVAL_GRACE: Final = "arrival_grace_minutes"  # coming home: arriving until an entrance door opened and closed
DEFAULT_ARRIVAL_GRACE: Final = 5
CONF_FLOOR_PANEL: Final = "floor_plan_panel"  # "Floor plan" in the sidebar (admins only)
DEFAULT_FLOOR_PANEL: Final = True
CONF_FP_CONFIRM: Final = "fingerprint_confirm"  # equal fingerprint results in a row before the room changes
DEFAULT_FP_CONFIRM: Final = 2
CONF_PEOPLE: Final = "people"  # per person extras: {person entity: {trackers, rooms, faces, lock_users}}

DEFAULT_FRIGATE_PREFIX: Final = "frigate"
UPDATE_INTERVAL: Final = timedelta(seconds=20)
SAVE_DELAY: Final = 300

SERVICE_ACCEPT: Final = "accept_suggestion"
SERVICE_DISMISS: Final = "dismiss_suggestion"
SERVICE_EXPLAIN: Final = "explain"
SERVICE_LIGHTS_OFF: Final = "lights_off_unoccupied"
