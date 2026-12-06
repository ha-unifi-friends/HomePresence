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
    CAMERA = "camera"  # person count of a camera or zone (Frigate), or "person detected" on/off (UniFi Protect)
    PLATE = "plate"  # vehicle event with a recognised licence plate (UniFi Protect event.*_vehicle)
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
    updated: float | None = None  # last_updated (attributes too, e.g. a new GPS fix); None = same as changed
    reported: float | None = None  # last_reported (also when nothing changed); None = same as updated

    @property
    def fresh_at(self) -> float:
        return self.updated if self.updated is not None else self.changed

    @property
    def reported_at(self) -> float:
        return self.reported if self.reported is not None else self.fresh_at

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


def ago(seconds: float) -> str:
    """Plain-language age: "just now", "40 s ago", "3 min ago", "2 h ago", "3 d ago"."""
    s = max(0.0, seconds)
    if s < 10:
        return "just now"
    if s < 90:
        return f"{round(s)} s ago"
    if s < 90 * 60:
        return f"{round(s / 60)} min ago"
    if s < 36 * 3600:
        return f"{round(s / 3600)} h ago"
    return f"{round(s / 86400)} d ago"


def within(seconds: float) -> str:
    """Plain-language time ahead: "in 40 s", "in 3 min"."""
    s = max(0.0, seconds)
    return f"in {round(s)} s" if s < 90 else f"in {round(s / 60)} min"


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
    plates: tuple[str, ...] = ()  # licence plates (or Frigate known-plate names) of the person's cars
    linked: tuple[str, ...] = ()  # other trackers of the same phone (e.g. Bermuda's) – not the person's sources

    @property
    def sources(self) -> tuple[str, ...]:
        return self.trackers + self.rooms


@dataclass(frozen=True, slots=True)
class Timings:
    motion_hold: float = 300  # an area stays occupied this long after the last motion
    face_ttl: float = 120  # a recognised face places a person for this long
    lock_ttl: float = 180  # an unlock by a known user counts as entry for this long
    arriving_max: float = 600  # longest "arriving" without an entry before it becomes "home"
    leaving_max: float = 600  # longest "leaving" before it becomes "away"
    approach_radius_m: float = 1000  # closer than this and getting closer = arriving
    approach_step_m: float = 50  # minimum progress between two GPS fixes to count as approaching
    stranger_grace: float = 10  # Frigate needs a moment to recognise a face
    detection_hold: float = 60  # a camera's "person detected" counts this long after it ends (or drops out)
    plate_ttl: float = 300  # a recognised licence plate means "arriving" for this long
    entered_hold: float = 600  # after a confirmed entry, home is kept this long without other sources
    arrival_grace: float = 300  # after coming home: arriving until an entrance door opened and closed (0 = off)
    room_settle: float = 60  # a Bluetooth room must stay this long before it replaces the previous room
    memory_hold: float = 7200  # a person without trackers stays "home" this long after the last fact
    empty_settle: float = 1800  # house empty this long before learning treats activity as noise


@dataclass(frozen=True, slots=True)
class Setup:
    persons: tuple[Person, ...] = ()
    areas: Mapping[str, str] = field(default_factory=dict)  # area_id → name
    outside_areas: frozenset[str] = frozenset()  # garden, driveway, street …
    outside_zones: frozenset[str] = frozenset()  # Frigate zones that are outside
    entrances: frozenset[str] = frozenset()  # door entities that lead outside; empty = every door inside
    camera_areas: Mapping[str, str] = field(default_factory=dict)  # Frigate camera name → area_id
    lock_names: Mapping[str, str] = field(default_factory=dict)  # Nuki lock id (upper) → HA lock entity id
    home: tuple[float, float] | None = None  # latitude, longitude of zone.home
    ignored: frozenset[str] = frozenset()  # sensors that must not count for house and guests (noisy)
    scanner_areas: Mapping[str, str] = field(default_factory=dict)  # Bluetooth scanner address (upper) → area_id
    area_floors: Mapping[str, str] = field(default_factory=dict)  # area_id → floor_id (areas without floor: absent)
    floors: Mapping[str, str] = field(default_factory=dict)  # floor_id → name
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

    def zone(self, area: str | None) -> str | None:
        """The floor of an area – None means "the whole house" (no floors set up, or this area has none)."""
        return self.area_floors.get(area) if area else None

    def zone_name(self, zone: str | None) -> str:
        return self.floors.get(zone, zone) if zone else "house"

    def is_outside(self, area: str | None) -> bool:
        return area is not None and area in self.outside_areas

    def object_area(self, obj: TrackedObject) -> str | None:
        """Where a Frigate object is: a zone named like an area wins over the camera's area."""
        for z in obj.zones:
            if aid := self.area_of_name(z) or self.area_of_name(z.replace("_", " ")):
                return aid
        return self.camera_areas.get(obj.camera)

    def object_outside(self, obj: TrackedObject) -> bool:
        return self.is_outside(self.object_area(obj)) or bool(set(obj.zones) & self.outside_zones)

    def signal_area(self, s: Signal) -> str | None:
        """Area of a signal; Frigate zone counters (sensor.<zone>_person_count) often have none – use the name."""
        if s.area or s.kind is not Kind.CAMERA:
            return s.area
        oid = s.entity_id.partition(".")[2]
        for suffix in ("_person_count", "_person_occupancy"):
            if oid.endswith(suffix):
                base = oid.removesuffix(suffix)
                return self.area_of_name(base) or self.area_of_name(base.replace("_", " "))
        return None


@dataclass(frozen=True, slots=True)
class TrackedObject:
    """A person or a car Frigate is tracking right now."""

    id: str
    label: str  # person · car
    camera: str
    zones: tuple[str, ...]
    face: str | None  # recognised face (persons)
    score: float | None  # recognition score of face or plate
    plate: str | None  # recognised plate or known-plate name (cars)
    first_seen: float
    last_seen: float
    candidates: tuple[str, ...] = ()  # further readings of the plate (OCR alternatives)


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
    reason: str = ""  # one sentence: why this state
    since: float = 0.0
    last_area: str | None = None
    distance_m: float | None = None
    recent_areas: dict[str, float] = field(default_factory=dict)  # area → last time the person was located there
    candidate_area: str | None = None  # room a tracker reports during the arrival grace (not taken yet)
    grace_until: float | None = None  # end of the arrival grace (None = not in it)
    entered_at: float | None = None  # last confirmed entry through an entrance door (or own code)
    probability: int | None = None  # % that the state is right
    home_probability: int | None = None  # % that the person is at home (house or property)
    evidence: list[str] = field(default_factory=list)  # each source with its weight
    facts: dict[str, list[str]] = field(default_factory=dict)  # "home"/"away" → sources (for learning)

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
    details: list[str] = field(default_factory=list)  # each source in plain language, with its age
    reason: str = ""  # one sentence: why occupied or free
    until: float | None = None  # occupied only by motion hold: when it turns free unless something new happens
    known: bool = False  # something can tell here (a working motion / presence / camera sensor, or a located person)
    last_motion: float | None = None  # last motion in this area (start or end of a pulse)


@dataclass(slots=True)
class GuestResult:
    count: int = 0
    visitors: list[str] = field(default_factory=list)  # named visitors (person ids)
    faces: list[str] = field(default_factory=list)  # faces Frigate knows that belong to no configured person
    estimates: dict[str, int] = field(default_factory=dict)  # per method (sure ones and "rooms")
    reasons: list[str] = field(default_factory=list)
    possible: int = 0  # guests that might be there (steady presence nobody can explain) – not in count
    possible_reasons: list[str] = field(default_factory=list)


@dataclass(slots=True)
class StrangerResult:
    count: int = 0
    cameras: list[str] = field(default_factory=list)
    zones: list[str] = field(default_factory=list)
    since: float | None = None
    longest_s: int = 0  # longest time one unknown person has been around (loitering)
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
