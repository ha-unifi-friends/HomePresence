"""Data model of the presence core.

The core never imports Home Assistant. The integration turns HA states into `Signal`s, the core turns them into a
`Result`. Everything here is plain data so the logic can be tested without a running Home Assistant.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any


class Kind(StrEnum):
    """What a signal can tell. Derived from domain, device class and integration (see classify.py)."""

    GPS = "gps"  # device_tracker with source_type gps (companion app)
    ROUTER = "router"  # device_tracker with source_type router (UniFi, Fritz!Box, …)
    BLE = "ble"  # device_tracker with source_type bluetooth_le (Private BLE Device, iBeacon, Bermuda)
    ROOM = "room"  # sensor whose state is an area (Bermuda area sensor)
    MOTION = "motion"  # binary_sensor motion (PIR – short pulses)
    PRESENCE = "presence"  # binary_sensor occupancy / presence (mmWave – steady while somebody is there)
    DOOR = "door"  # binary_sensor door / garage_door / opening
    LOCK = "lock"  # lock (state + changed_by)
    CAMERA = "camera"  # person count of a camera or camera zone (Frigate sensor.*_person_count)
    GUEST_DEVICES = "guest_devices"  # number of clients on a guest Wi-Fi (UniFi WLAN client sensor)


# HA states that mean "this source says nothing right now"
NO_VALUE = frozenset({"unavailable", "unknown", "none", ""})
# states of a room sensor that mean "not in any room"
NO_ROOM = NO_VALUE | frozenset({"not_home", "away", "home"})


@dataclass(frozen=True, slots=True)
class Signal:
    """One Home Assistant entity at one moment."""

    entity_id: str
    kind: Kind
    state: str
    changed: float  # last_changed as UNIX timestamp
    area: str | None = None  # area_id of the entity (or its device)
    attrs: Mapping[str, Any] = field(default_factory=dict)

    @property
    def available(self) -> bool:
        return self.state.lower() not in NO_VALUE

    @property
    def on(self) -> bool:
        if self.kind is Kind.LOCK:
            return self.state == "unlocked"
        if self.kind is Kind.CAMERA or self.kind is Kind.GUEST_DEVICES:
            return self.count > 0
        return self.state == "on"

    @property
    def count(self) -> int:
        try:
            return max(0, int(float(self.state)))
        except (TypeError, ValueError):
            return 1 if self.state == "on" else 0


@dataclass(frozen=True, slots=True)
class Person:
    """A person the integration follows. `id` is the object id of the HA person entity."""

    id: str
    name: str
    household: bool = True  # False = regular visitor (grandparents, nanny, cleaner …)
    trackers: tuple[str, ...] = ()  # device_tracker entity ids
    rooms: tuple[str, ...] = ()  # room sensors (Bermuda *_area)
    faces: tuple[str, ...] = ()  # face names in Frigate
    lock_users: tuple[str, ...] = ()  # values of a lock's changed_by / user attribute

    @property
    def sources(self) -> tuple[str, ...]:
        return self.trackers + self.rooms


@dataclass(frozen=True, slots=True)
class Timings:
    motion_hold: float = 300  # an area stays occupied this long after the last motion
    presence_settle: float = 30  # a presence sensor must be on this long before it counts for guests
    face_ttl: float = 120  # a recognised face places a person for this long
    lock_ttl: float = 180  # an unlock by a known user counts as entry for this long
    arriving_max: float = 600  # longest "arriving" without an entry before it becomes "home"
    leaving_max: float = 600  # longest "leaving" before it becomes "away"
    approach_radius_m: float = 1000  # closer than this and getting closer = arriving
    approach_step_m: float = 50  # minimum progress between two GPS fixes to count as approaching
    stranger_grace: float = 10  # Frigate needs a moment to recognise a face
    empty_settle: float = 1800  # house empty this long before learning treats activity as noise


@dataclass(frozen=True, slots=True)
class Setup:
    persons: tuple[Person, ...] = ()
    areas: Mapping[str, str] = field(default_factory=dict)  # area_id → name
    outside_areas: frozenset[str] = frozenset()  # garden, driveway, street …
    outside_zones: frozenset[str] = frozenset()  # Frigate zones that are outside
    entrances: frozenset[str] = frozenset()  # door entities that lead outside; empty = every door inside
    camera_areas: Mapping[str, str] = field(default_factory=dict)  # Frigate camera name → area_id
    home: tuple[float, float] | None = None  # latitude, longitude of zone.home
    ignored: frozenset[str] = frozenset()  # sensors that must not count for house and guests (noisy)
    timings: Timings = field(default_factory=Timings)

    def area_of_name(self, name: str) -> str | None:
        """A room sensor reports the area name; map it back to its id (case-insensitive)."""
        if name in self.areas:
            return name
        low = name.strip().lower()
        for aid, aname in self.areas.items():
            if aname.lower() == low:
                return aid
        return None

    def is_outside(self, area: str | None) -> bool:
        return area is not None and area in self.outside_areas


@dataclass(frozen=True, slots=True)
class TrackedPerson:
    """A person object Frigate is tracking right now."""

    id: str
    camera: str
    zones: tuple[str, ...]
    face: str | None
    first_seen: float
    last_seen: float


# ------------------------------------------------------------------------------------------------- results

# person states besides an area id
HOME = "home"  # in the house, room unknown
ARRIVING = "arriving"
LEAVING = "leaving"
AWAY = "away"
UNKNOWN = "unknown"
STATUSES = (HOME, ARRIVING, LEAVING, AWAY, UNKNOWN)


@dataclass(slots=True)
class PersonResult:
    id: str
    name: str
    household: bool
    state: str  # area id or one of STATUSES
    area: str | None = None
    zone: str | None = None  # GPS zone when away (e.g. "work")
    confidence: str = "low"  # high · medium · low
    sources: list[str] = field(default_factory=list)
    reasons: list[str] = field(default_factory=list)
    since: float = 0.0
    last_area: str | None = None
    distance_m: float | None = None

    @property
    def inside(self) -> bool:
        """In the house or on the property (an area or 'home')."""
        return self.state not in (ARRIVING, LEAVING, AWAY, UNKNOWN)


@dataclass(slots=True)
class AreaResult:
    area: str
    name: str
    outside: bool
    occupied: bool = False
    people: list[str] = field(default_factory=list)  # person ids located here
    count: int = 0  # people seen by cameras here (0 = no camera)
    sources: list[str] = field(default_factory=list)


@dataclass(slots=True)
class GuestResult:
    count: int = 0
    visitors: list[str] = field(default_factory=list)  # named visitors (person ids)
    estimates: dict[str, int] = field(default_factory=dict)  # per method
    reasons: list[str] = field(default_factory=list)


@dataclass(slots=True)
class StrangerResult:
    count: int = 0
    cameras: list[str] = field(default_factory=list)
    since: float | None = None
    reasons: list[str] = field(default_factory=list)


@dataclass(slots=True)
class HouseResult:
    state: str = UNKNOWN  # occupied · empty · unknown
    household_home: int = 0
    arriving: list[str] = field(default_factory=list)
    reasons: list[str] = field(default_factory=list)


@dataclass(slots=True)
class Suggestion:
    kind: str  # belongs_to · stationary · noisy
    entity_id: str
    person: str | None = None
    detail: str = ""


@dataclass(slots=True)
class Result:
    at: float
    persons: dict[str, PersonResult] = field(default_factory=dict)
    areas: dict[str, AreaResult] = field(default_factory=dict)
    guests: GuestResult = field(default_factory=GuestResult)
    strangers: StrangerResult = field(default_factory=StrangerResult)
    house: HouseResult = field(default_factory=HouseResult)
    suggestions: list[Suggestion] = field(default_factory=list)
