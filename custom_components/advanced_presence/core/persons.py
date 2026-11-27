"""Where is each person? Room · home · arriving · leaving · away · unknown.

Order of evidence (first match wins):
1. **Room** – a recognised face on an inside camera, a room sensor (Bermuda) → that area.
2. **Leaving** – was inside, an entrance door opened after the last room evidence, and since then the person is
   only seen by lagging sources (router/BLE still connected) while GPS or the room sensor already says "gone".
3. **Inside** – router or BLE tracker home, or an unlock by the person's lock user → home (room unknown).
4. **GPS home only** – coming from away this is **arriving** until an entry is confirmed (entrance door, Wi-Fi,
   room) or `arriving_max` passes; otherwise home.
5. **Approaching** – GPS not home but closer than `approach_radius_m` and getting closer, or the face recognised on
   an outside camera → arriving.
6. Otherwise away (with the GPS zone, e.g. "work") or, without any usable source, unknown.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from .model import (
    ARRIVING,
    AWAY,
    HOME,
    LEAVING,
    NO_ROOM,
    UNKNOWN,
    Kind,
    Person,
    PersonResult,
    Setup,
    Signal,
    TrackedPerson,
)


def distance_m(a: tuple[float, float], b: tuple[float, float]) -> float:
    lat1, lon1, lat2, lon2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((lat2 - lat1) / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2
    return 2 * 6_371_000 * math.asin(math.sqrt(h))


@dataclass(slots=True)
class _Memory:
    state: str = UNKNOWN
    since: float = 0.0
    arriving_since: float | None = None
    last_area: str | None = None
    last_room_at: float = 0.0
    distance: float | None = None


class PersonLocator:
    """Keeps a little memory per person (previous state, last area, last GPS distance)."""

    def __init__(self) -> None:
        self._mem: dict[str, _Memory] = {}

    def locate(
        self,
        person: Person,
        signals: dict[str, Signal],
        doors: list[Signal],
        faces: list[TrackedPerson],
        setup: Setup,
        now: float,
    ) -> PersonResult:
        t = setup.timings
        mem = self._mem.setdefault(person.id, _Memory())
        res = PersonResult(id=person.id, name=person.name, household=person.household, state=UNKNOWN)

        trackers = [signals[e] for e in person.trackers if e in signals and signals[e].available]
        gps = [s for s in trackers if s.kind is Kind.GPS]
        local = [s for s in trackers if s.kind in (Kind.ROUTER, Kind.BLE)]
        local_home = [s for s in local if s.state == "home"]
        gps_home = [s for s in gps if s.state == "home"]
        zone = next((s.state for s in gps if s.state not in ("home", "not_home")), None)

        # --- room evidence -------------------------------------------------------------------------------
        room: tuple[str, str] | None = None  # (area, source)
        room_sensors_valid = False
        for f in faces:
            area = setup.camera_areas.get(f.camera)
            if f.face in person.faces and now - f.last_seen <= t.face_ttl and area and not setup.is_outside(area):
                room = (area, f"face:{f.camera}")
                break
        for e in person.rooms:
            s = signals.get(e)
            if s is None or s.state.lower() in NO_ROOM:
                continue
            room_sensors_valid = True
            area = s.attrs.get("area_id") or setup.area_of_name(s.state)
            if area and room is None:
                room = (str(area), e)
        if room:
            mem.last_area, mem.last_room_at = room[0], now

        outside_face = next(
            (
                f
                for f in faces
                if f.face in person.faces
                and now - f.last_seen <= t.face_ttl
                and (setup.is_outside(setup.camera_areas.get(f.camera)) or set(f.zones) & setup.outside_zones)
            ),
            None,
        )

        unlock = next(
            (
                s
                for s in signals.values()
                if s.kind is Kind.LOCK
                and s.on
                and now - s.changed <= t.lock_ttl
                and str(s.attrs.get("changed_by") or s.attrs.get("user") or "") in person.lock_users
            ),
            None,
        )

        # --- GPS distance --------------------------------------------------------------------------------
        dist = None
        if setup.home:
            for s in gps:
                lat, lon = s.attrs.get("latitude"), s.attrs.get("longitude")
                if isinstance(lat, (int, float)) and isinstance(lon, (int, float)):
                    dist = distance_m((float(lat), float(lon)), setup.home)
                    break
        approaching = (
            dist is not None
            and dist <= t.approach_radius_m
            and mem.distance is not None
            and mem.distance - dist >= t.approach_step_m
        )
        prev = mem.state
        # still approaching: arriving before, within the radius and not moving away again
        if (
            not approaching
            and prev == ARRIVING
            and dist is not None
            and dist <= t.approach_radius_m
            and (mem.distance is None or dist <= mem.distance + t.approach_step_m)
            and mem.arriving_since is not None
            and now - mem.arriving_since <= t.arriving_max
        ):
            approaching = True
        if dist is not None:
            res.distance_m = round(dist)
            # keep the reference point while waiting for the next fix, so slow progress still adds up
            if mem.distance is None or abs(mem.distance - dist) >= t.approach_step_m:
                mem.distance = dist

        was_inside = prev not in (ARRIVING, LEAVING, AWAY, UNKNOWN)
        door_at = max((d.changed for d in doors if d.state == "on" or now - d.changed <= t.leaving_max), default=None)
        gps_gone = bool(gps) and not gps_home
        room_gone = bool(person.rooms) and not room_sensors_valid
        room_available = any(signals[e].available for e in person.rooms if e in signals)

        # --- decision ------------------------------------------------------------------------------------
        if room:
            state = room[0]
            conf = "high" if (local_home or gps_home or room[1].startswith("face")) else "medium"
            res.sources.append(room[1])
            res.reasons.append(f"room from {room[1]}")
        elif (
            was_inside
            and door_at is not None
            and door_at >= mem.last_room_at
            and now - door_at <= t.leaving_max
            and (gps_gone or (room_gone and not local_home))
        ) or (prev == LEAVING and gps_gone and local_home and now - mem.since <= 3 * t.leaving_max):
            state, conf = LEAVING, "medium"
            res.reasons.append("entrance door opened, then gone from GPS/room; Wi-Fi/Bluetooth not yet")
        elif local_home or unlock:
            state = HOME
            conf = "high" if len(local_home) + len(gps_home) + (1 if unlock else 0) > 1 else "medium"
            res.sources += [s.entity_id for s in local_home] + ([unlock.entity_id] if unlock else [])
            res.reasons.append("connected at home" if local_home else "unlocked with own code")
        elif gps_home:
            res.sources += [s.entity_id for s in gps_home]
            if prev in (AWAY, ARRIVING):
                start = mem.arriving_since if mem.arriving_since is not None else now
                mem.arriving_since = start
                entered = any(d.changed >= start for d in doors)
                if entered or now - start > t.arriving_max:
                    state, conf = HOME, "medium" if entered else "low"
                    res.reasons.append("GPS home, entrance door opened" if entered else "GPS home for a while")
                else:
                    state, conf = ARRIVING, "medium"
                    res.reasons.append("GPS home, not inside yet")
            else:
                state, conf = HOME, "low"
                res.reasons.append("GPS home")
        elif approaching or outside_face:
            state, conf = ARRIVING, "medium"
            if outside_face:
                res.sources.append(f"face:{outside_face.camera}")
                res.reasons.append(f"face recognised at {outside_face.camera}")
            else:
                res.reasons.append(f"{round(dist or 0)} m away and getting closer")
        elif trackers or room_available:
            state, conf = AWAY, "high" if gps else ("medium" if trackers else "low")
            res.sources += [s.entity_id for s in trackers]
            res.reasons.append(f"in zone {zone}" if zone else "no source sees the person at home")
        else:
            state, conf = UNKNOWN, "low"
            res.reasons.append("no usable source")

        if state == ARRIVING:
            if mem.arriving_since is None:
                mem.arriving_since = now
        else:
            mem.arriving_since = None
        if state != prev:
            mem.state, mem.since = state, now

        res.state = state
        res.area = state if state not in (HOME, ARRIVING, LEAVING, AWAY, UNKNOWN) else None
        res.zone = zone if state == AWAY else None
        res.confidence = conf
        res.since = mem.since
        res.last_area = mem.last_area
        return res

    # ------------------------------------------------------------------------------------- persistence
    def dump(self) -> dict:
        return {k: {"state": m.state, "since": m.since, "last_area": m.last_area} for k, m in self._mem.items()}

    def load(self, data: dict) -> None:
        for k, v in (data or {}).items():
            self._mem[k] = _Memory(
                state=v.get("state", UNKNOWN), since=v.get("since", 0.0), last_area=v.get("last_area")
            )
