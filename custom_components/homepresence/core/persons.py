"""Where is each person? Room · home · arriving · leaving · away · unknown – with a probability in %.

Order of evidence (first match wins):
1. **Room** – recognised face on an inside camera (zone named like an area wins over the camera's area), room
   sensor (Bermuda) → that area.
2. **Leaving** – was inside, an entrance door opened after the last room evidence, and since then the person is
   only seen by lagging sources (Wi-Fi/Bluetooth still connected) while GPS or the room sensor already says "gone".
3. **Inside** – Wi-Fi or Bluetooth tracker home, or an unlock with the person's own code → home.
4. **GPS home only** – coming from away this is **arriving** until an entry is confirmed (entrance door, Wi-Fi,
   room) or `arriving_max` passes; otherwise home.
5. **Entered** – was arriving (face outside, own car, GPS) and an entrance door opened since → home; kept for
   `entered_hold` even without other sources.
6. **Approaching** – GPS closer than `approach_radius_m` and getting closer, face on an outside camera, or the
   person's licence plate recognised → arriving.
7. **Remembered** – a person without trackers (child without phone) who was last seen at home by a fact (face,
   entry, own code) stays home for `memory_hold`, with a probability that fades towards 50 %.
8. Otherwise away (with the GPS zone, e.g. "work") or, without any usable source, unknown.

Arrival grace: a household member who comes home (away → home at run time) stays arriving until an entrance door opened
and closed, or `arrival_grace` passed – Bluetooth hears the phone through the wall minutes before the person is in.
The reported room is kept as `candidate_area` only. A new Bluetooth room replaces the previous one after `room_settle`.

The probability is computed independently from the decision (probability.py): `home_probability` from all sources,
`probability` for the state that is shown.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import dataclass, field

from .fingerprint import FINGERPRINT, RoomGuess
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
    TrackedObject,
    ago,
)
from .nuki import lock_user_match
from .probability import (
    LR_DEFAULT,
    LR_GPS_FAR,
    LR_GPS_INACCURATE,
    LR_LOCK,
    LR_OUTSIDE,
    ROOM_SURE,
    combine,
    lr_face,
    pct,
)

# learned likelihood ratio of a source: (entity_id, kind, says_home) → ratio or None (not enough facts yet)
LearnedLR = Callable[[str, Kind, bool], float | None]

FAR_M = 5000.0
FACT_AWAY_M = 2000.0
GPS_INACCURATE_M = 100.0
BLE_SOURCE_FRESH_S = 120.0  # the strongest scanner of a Bluetooth tracker places a person only this long
RECENT_KEEP_S = 3600.0  # how long the rooms a person was in are remembered
ENTRY_SETTLE = 60.0  # door movements this soon after an entry belong to the entry, not to leaving
STALE_DECISION_S = 12 * 3600.0  # a GPS tracker without update for longer does not decide any more
FACT_FRESH_S = 2 * 3600.0  # "far away" is a fact for learning only with a recent fix
# age of the last update → weight of a tracker (1 = full, then linear between the points)
AGE_WEIGHT = ((6 * 3600.0, 1.0), (24 * 3600.0, 0.5), (72 * 3600.0, 0.2))
AGE_WEIGHT_MIN = 0.1
SECOND_SOURCE = 0.25  # further trackers of the same kind mostly repeat the first – they count a quarter


def age_weight(age_s: float) -> float:
    """1 while fresh, then down to AGE_WEIGHT_MIN – an iPhone at home overnight still counts almost fully."""
    prev_t, prev_w = AGE_WEIGHT[0]
    if age_s <= prev_t:
        return 1.0
    for t, w in AGE_WEIGHT[1:]:
        if age_s <= t:
            return prev_w + (w - prev_w) * (age_s - prev_t) / (t - prev_t)
        prev_t, prev_w = t, w
    return AGE_WEIGHT_MIN


def tracker_factors(trackers: list[Signal], now: float) -> dict[str, float]:
    """Weight per tracker: its age, and only the freshest tracker of a kind counts fully (they are not independent:
    three Companion-App trackers of one person say the same thing three times)."""
    out: dict[str, float] = {}
    seen: set[Kind] = set()
    for s in trackers:  # freshest first
        f = age_weight(max(0.0, now - s.reported_at))
        if s.kind in seen:
            f *= SECOND_SOURCE
        seen.add(s.kind)
        out[s.entity_id] = f
    return out


def distance_m(a: tuple[float, float], b: tuple[float, float]) -> float:
    lat1, lon1, lat2, lon2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((lat2 - lat1) / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2
    return 2 * 6_371_000 * math.asin(math.sqrt(h))


@dataclass(slots=True)
class _Memory:
    state: str = UNKNOWN
    since: float = 0.0
    arriving_since: float | None = None
    entered_at: float | None = None
    last_area: str | None = None
    last_room_at: float = 0.0
    recent: dict[str, float] = field(default_factory=dict)  # area → last time located there
    last_fact_home: float | None = None
    distance: float | None = None
    grace_since: float | None = None  # arrival grace: came home, not through an entrance door yet
    pending: tuple[str, float] | None = None  # a new Bluetooth room and since when it is reported


class PersonLocator:
    """Keeps a little memory per person (previous state, last area, last GPS distance, last fact)."""

    def __init__(self) -> None:
        self._mem: dict[str, _Memory] = {}

    def locate(
        self,
        person: Person,
        signals: dict[str, Signal],
        doors: list[Signal],
        objects: list[TrackedObject],
        setup: Setup,
        now: float,
        learned: LearnedLR | None = None,
        fingerprint: RoomGuess | None = None,
    ) -> PersonResult:
        t = setup.timings
        mem = self._mem.setdefault(person.id, _Memory())
        res = PersonResult(id=person.id, name=person.name, household=person.household, state=UNKNOWN)
        lrs: list[float] = []
        facts_home: list[str] = []
        facts_away: list[str] = []

        def weigh(source: str, kind: Kind | None, says_home: bool, default: float, factor: float = 1.0) -> None:
            lr = (learned(source, kind, says_home) if learned and kind else None) or default
            lr = lr**factor  # factor < 1 pulls the ratio towards ×1 (= says nothing)
            lrs.append(lr)
            notes = []
            if (sig := signals.get(source)) is not None:
                notes.append(ago(now - sig.reported_at))
            if factor < 0.99:
                notes.append(f"weight {factor:.0%}")
            note = f" ({', '.join(notes)})" if notes else ""
            res.evidence.append(f"{source}: {'home' if says_home else 'away'} ×{lr:.2g}{note}")

        def seen(entity_id: str) -> str:
            sig = signals.get(entity_id)
            return f"{entity_id} ({ago(now - sig.reported_at)})" if sig is not None else entity_id

        trackers = [signals[e] for e in person.trackers if e in signals and signals[e].available]
        trackers.sort(key=lambda s: s.reported_at, reverse=True)  # freshest first
        factors = tracker_factors(trackers, now)
        gps_all = [s for s in trackers if s.kind is Kind.GPS]
        # decisions use live GPS trackers only; a laptop or old phone that stopped reporting must not decide
        gps = [s for s in gps_all if now - s.reported_at <= STALE_DECISION_S] or gps_all[:1]
        local = [s for s in trackers if s.kind in (Kind.ROUTER, Kind.BLE)]
        local_home = [s for s in local if s.state == "home"]
        gps_home = [s for s in gps if s.state == "home"]
        zone = next((s.state for s in gps if s.state not in ("home", "not_home")), None)
        for s in local:
            weigh(s.entity_id, s.kind, s.state == "home", LR_DEFAULT[(s.kind, s.state == "home")], factors[s.entity_id])

        # --- GPS distance and weight -------------------------------------------------------------------------
        dist = None
        for s in gps_all:
            lat, lon = s.attrs.get("latitude"), s.attrs.get("longitude")
            d = None
            if setup.home and isinstance(lat, (int, float)) and isinstance(lon, (int, float)):
                d = distance_m((float(lat), float(lon)), setup.home)
                dist = d if dist is None else dist
            acc = s.attrs.get("gps_accuracy")
            if s.state == "home":
                inaccurate = isinstance(acc, (int, float)) and acc > GPS_INACCURATE_M
                lr = LR_GPS_INACCURATE if inaccurate else LR_DEFAULT[(Kind.GPS, True)]
                weigh(s.entity_id, Kind.GPS, True, lr, factors[s.entity_id])
            else:
                lr = LR_GPS_FAR if d and d > FAR_M else LR_DEFAULT[(Kind.GPS, False)]
                weigh(s.entity_id, Kind.GPS, False, lr, factors[s.entity_id])
                fresh_fix = now - s.fresh_at <= FACT_FRESH_S
                if (
                    fresh_fix
                    and d is not None
                    and d > FACT_AWAY_M
                    and not (isinstance(acc, (int, float)) and acc > d / 4)
                ):
                    facts_away.append(s.entity_id)

        # --- room evidence -----------------------------------------------------------------------------------
        room: tuple[str, str, float] | None = None  # (area, source, how sure the room is)
        room_sensors_valid = False
        fresh = [o for o in objects if now - o.last_seen <= t.face_ttl]
        my_faces = [o for o in fresh if o.label == "person" and o.face in person.faces]
        for o in my_faces:
            area = setup.object_area(o)
            if area and not setup.object_outside(o):
                room = (area, f"face:{o.camera}", ROOM_SURE["face"] * (o.score if o.score else 1.0))
                weigh(f"face:{o.camera}", None, True, lr_face(o.score))
                facts_home.append(f"face:{o.camera}")
                break
        for e in person.rooms:
            s = signals.get(e)
            if s is None or not s.available:
                continue
            in_room = s.state.lower() not in NO_ROOM
            weigh(e, Kind.ROOM, in_room, LR_DEFAULT[(Kind.ROOM, in_room)])
            if not in_room:
                continue
            room_sensors_valid = True
            area = s.attrs.get("area_id") or setup.area_of_name(s.state)
            if area and room is None:
                room = (str(area), e, ROOM_SURE["room"])
        # Bluetooth fingerprint (calibrated samples): better than Bermuda in calibrated areas; it has its own hysteresis
        # – only while the room sensor says "in a room" (or there is none): never against Bermuda's "away"
        face = room is not None and room[1].startswith("face:")
        heard_inside = room_sensors_valid if person.rooms else True
        fp_area = fingerprint.room(room[0] if room else None) if fingerprint is not None else None
        if fp_area and not face and heard_inside:
            room = (fp_area, FINGERPRINT, ROOM_SURE["fingerprint"])
        # fallback without a room sensor: the area of the Bluetooth scanner that hears the phone best – only when
        # fresh: Home Assistant keeps the old scanner until another one is clearly stronger (minutes late)
        if room is None and not person.rooms:
            for s in local:
                if s.kind is not Kind.BLE or s.state != "home" or now - s.reported_at > BLE_SOURCE_FRESH_S:
                    continue
                area = setup.scanner_areas.get(str(s.attrs.get("source") or "").upper())
                if area:
                    room = (area, f"{s.entity_id}@scanner", ROOM_SURE["ble_source"])
                    break
        # hysteresis: a Bluetooth room jumps between neighbouring rooms – a new room must stay `room_settle`
        prev_area = mem.state if mem.state not in (HOME, ARRIVING, LEAVING, AWAY, UNKNOWN) else None
        settling = False
        if room and prev_area and room[0] != prev_area and not room[1].startswith("face:") and room[1] != FINGERPRINT:
            if mem.pending is None or mem.pending[0] != room[0]:
                mem.pending = (room[0], now)
            if now - mem.pending[1] < t.room_settle:
                res.candidate_area = room[0]
                room = (prev_area, room[1], room[2])
                settling = True
        else:
            mem.pending = None

        outside_face = next((o for o in my_faces if setup.object_outside(o)), None)
        if outside_face:
            weigh(f"face:{outside_face.camera}", None, True, LR_OUTSIDE)
        plate = next(
            (
                o
                for o in objects
                if o.label == "car"
                and o.plate
                and _plate_match((o.plate, *o.candidates), person.plates)
                and now - o.last_seen <= t.plate_ttl
            ),
            None,
        )
        if plate:
            weigh(f"plate:{plate.camera}", None, True, LR_OUTSIDE)

        unlock = next(
            (
                s
                for s in signals.values()
                if s.kind is Kind.LOCK
                and s.on
                and now - s.changed <= t.lock_ttl
                and lock_user_match(str(s.attrs.get("changed_by") or s.attrs.get("user") or ""), person.lock_users)
            ),
            None,
        )
        if unlock:
            weigh(unlock.entity_id, None, True, LR_LOCK)
            facts_home.append(unlock.entity_id)

        # --- approaching -------------------------------------------------------------------------------------
        approaching = (
            dist is not None
            and dist <= t.approach_radius_m
            and mem.distance is not None
            and mem.distance - dist >= t.approach_step_m
        )
        prev = mem.state
        if (  # still approaching: arriving before, within the radius and not moving away again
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
            if mem.distance is None or abs(mem.distance - dist) >= t.approach_step_m:
                mem.distance = dist  # keep the reference point while waiting, so slow progress still adds up

        was_inside = prev not in (ARRIVING, LEAVING, AWAY, UNKNOWN)
        door_at = max((d.changed for d in doors if d.state == "on" or now - d.changed <= t.leaving_max), default=None)
        gps_gone = bool(gps) and not gps_home
        room_gone = bool(person.rooms) and not room_sensors_valid
        room_available = any(signals[e].available for e in person.rooms if e in signals)
        entered_now = (
            prev == ARRIVING and mem.arriving_since is not None and any(d.changed >= mem.arriving_since for d in doors)
        )
        # far away by a GPS fix that is newer than the last entry (a lagging fix does not undo an entry)
        far = dist is not None and dist > t.approach_radius_m and any(s.fresh_at > (mem.entered_at or 0.0) for s in gps)

        # --- decision ----------------------------------------------------------------------------------------
        p_state: float | None = None  # probability of a transitional state (arriving/leaving)
        if room:
            state = room[0]
            res.sources.append(room[1])
            if room[1] == FINGERPRINT and fingerprint is not None:
                src = f"Bluetooth fingerprint ({fingerprint.confidence:.0%} sure)"
            else:
                src = (
                    seen(room[1])
                    if room[1] in signals
                    else room[1].replace("@scanner", " – strongest Bluetooth scanner")
                )
            res.reasons.append(f"in {setup.areas.get(room[0], room[0])}: {src}")
            if settling and res.candidate_area:
                res.reasons.append(f"maybe moving to {setup.areas.get(res.candidate_area, res.candidate_area)}")
        elif (
            was_inside
            and door_at is not None
            and door_at >= mem.last_room_at
            and (mem.entered_at is None or door_at > mem.entered_at + ENTRY_SETTLE)
            and now - door_at <= t.leaving_max
            and (gps_gone or (room_gone and not local_home))
        ) or (prev == LEAVING and gps_gone and local_home and now - mem.since <= 3 * t.leaving_max):
            state, p_state = LEAVING, 0.7
            res.reasons.append("entrance door opened, then gone from GPS/room; Wi-Fi/Bluetooth not yet")
        elif local_home or unlock:
            state = HOME
            res.sources += [s.entity_id for s in local_home] + ([unlock.entity_id] if unlock else [])
            res.reasons.append(
                "at home: " + ", ".join(seen(s.entity_id) for s in local_home)
                if local_home
                else f"unlocked with own code: {seen(unlock.entity_id)}"  # type: ignore[union-attr]
            )
        elif gps_home:
            res.sources += [s.entity_id for s in gps_home]
            if prev in (AWAY, ARRIVING):
                start = mem.arriving_since if mem.arriving_since is not None else now
                mem.arriving_since = start
                entered = any(d.changed >= start for d in doors)
                if entered or now - start > t.arriving_max:
                    state = HOME
                    res.reasons.append("GPS home, entrance door opened" if entered else "GPS home for a while")
                    if entered:
                        mem.entered_at = now
                else:
                    state, p_state = ARRIVING, 0.75
                    res.reasons.append("GPS home, not inside yet")
            else:
                state = HOME
                res.reasons.append("GPS home: " + ", ".join(seen(s.entity_id) for s in gps_home))
        elif entered_now or (mem.entered_at is not None and now - mem.entered_at <= t.entered_hold and not far):
            state = HOME
            if entered_now:
                mem.entered_at = now
                facts_home.append("entrance")
            weigh("entrance", None, True, LR_LOCK if entered_now else 4.0)
            res.reasons.append("came in through an entrance door after arriving")
        elif approaching or outside_face or plate:
            state = ARRIVING
            if outside_face:
                res.sources.append(f"face:{outside_face.camera}")
                res.reasons.append(f"face recognised at {outside_face.camera}")
                p_state = outside_face.score or 0.8
            if plate:
                res.sources.append(f"plate:{plate.camera}")
                res.reasons.append(f"own car at {plate.camera}")  # the plate itself stays out of reasons
                p_state = max(p_state or 0, plate.score or 0.85)
            if approaching and not (outside_face or plate):
                res.reasons.append(f"{round(dist or 0)} m away and getting closer")
                p_state = 0.6 + 0.3 * (1 - (dist or 0) / t.approach_radius_m)
        elif not trackers and mem.last_fact_home is not None and now - mem.last_fact_home <= t.memory_hold:
            state = HOME
            age = now - mem.last_fact_home
            lrs.append(math.exp(math.log(lr_face(0.9)) * (1 - age / t.memory_hold)))  # fades to ×1 = 50 %
            res.evidence.append(f"last seen at home {round(age / 60)} min ago")
            res.reasons.append(f"last seen at home {round(age / 60)} min ago, no tracker")
        elif trackers or room_available:
            state = AWAY
            res.sources += [s.entity_id for s in trackers]
            res.reasons.append(
                f"in zone {zone}: {seen(gps[0].entity_id)}"
                if zone and gps
                else "no source sees the person at home: " + ", ".join(seen(s.entity_id) for s in trackers[:3])
            )
        else:
            state = UNKNOWN
            res.reasons.append("no usable source")

        # --- arrival grace -----------------------------------------------------------------------------------
        # Coming home, a phone is heard by Bluetooth through the wall minutes before the person is inside. Until an
        # entrance door opened and closed (or `arrival_grace` passed) the person stays arriving – and may be the
        # person an outside camera sees. Only a change from away at run time starts it, never a restored state.
        # Household only: a visitor's phone at home makes them a named guest right away.
        if t.arrival_grace > 0 and person.household and state not in (AWAY, LEAVING, UNKNOWN):
            if prev == AWAY or (mem.grace_since is not None and state == ARRIVING):
                mem.grace_since = now  # still on the way in: the grace counts from the last "not inside yet"
            if mem.grace_since is not None:
                g = mem.grace_since
                through_door = any(d.state == "off" and d.changed > g for d in doors)
                inside_for_sure = unlock is not None or (room is not None and room[1].startswith("face:"))
                if through_door or inside_for_sure or now - g > t.arrival_grace:
                    mem.grace_since = None
                    if through_door:
                        mem.entered_at = now
                elif state != ARRIVING:
                    res.candidate_area = room[0] if room else res.candidate_area
                    res.reasons.insert(0, "coming home – not through an entrance door yet")
                    state, room = ARRIVING, None
        else:
            mem.grace_since = None
        if mem.grace_since is not None:
            res.grace_until = mem.grace_since + t.arrival_grace
        if room and state == room[0]:
            mem.last_area, mem.last_room_at = room[0], now
            mem.recent[room[0]] = now
        for a in [a for a, at in mem.recent.items() if now - at > RECENT_KEEP_S]:
            del mem.recent[a]

        # --- memory ------------------------------------------------------------------------------------------
        if state == ARRIVING:
            if mem.arriving_since is None:
                mem.arriving_since = now
        else:
            mem.arriving_since = None
        if state in (AWAY, LEAVING) or far:
            mem.entered_at = None
            mem.last_fact_home = None
        if facts_home:
            mem.last_fact_home = now
        if state != prev:
            mem.state, mem.since = state, now

        # --- probability -------------------------------------------------------------------------------------
        p_home = combine(lrs)
        if state == UNKNOWN:
            p = None
        elif state == AWAY:
            p = None if p_home is None else 1 - p_home
        elif state in (ARRIVING, LEAVING):
            p = p_state if p_state is not None else p_home
        elif state == HOME:
            p = p_home
        else:  # an area
            p = None if p_home is None else p_home * room[2] if room else p_home
        res.home_probability = pct(p_home)
        res.probability = pct(p)
        res.confidence = "high" if (p or 0) >= 0.9 else "medium" if (p or 0) >= 0.7 else "low"

        res.reason = "; ".join(res.reasons)
        res.state = state
        res.area = state if state not in (HOME, ARRIVING, LEAVING, AWAY, UNKNOWN) else None
        res.zone = zone if state == AWAY else None
        res.since = mem.since
        res.last_area = mem.last_area
        res.recent_areas = dict(mem.recent)
        res.entered_at = mem.entered_at
        res.facts = {"home": facts_home, "away": facts_away}
        return res

    # ------------------------------------------------------------------------------------- persistence
    def dump(self) -> dict:
        return {
            k: {"state": m.state, "since": m.since, "last_area": m.last_area, "last_fact_home": m.last_fact_home}
            for k, m in self._mem.items()
        }

    def load(self, data: dict) -> None:
        for k, v in (data or {}).items():
            self._mem[k] = _Memory(
                state=v.get("state", UNKNOWN),
                since=v.get("since", 0.0),
                last_area=v.get("last_area"),
                last_fact_home=v.get("last_fact_home"),
            )


_LOOKALIKE = str.maketrans("OQI", "001")  # characters OCR mixes up: O/Q ↔ 0, I ↔ 1


def _norm(plate: str) -> str:
    return "".join(ch for ch in plate.upper() if ch.isalnum()).translate(_LOOKALIKE)


def _one_edit(a: str, b: str) -> bool:
    """a and b differ by at most one inserted, removed or replaced character."""
    if abs(len(a) - len(b)) > 1:
        return False
    if len(a) > len(b):
        a, b = b, a
    i = 0
    while i < len(a) and a[i] == b[i]:
        i += 1
    return a[i + (len(a) == len(b)) :] == b[i + 1 :]


def _plate_match(seen: tuple[str, ...], mine: tuple[str, ...]) -> bool:
    """Any reading of the plate (OCR alternatives included) equals one of the person's plates or plate names; the
    plate as read (the first reading) may also be one character off, for plates of 6 characters or more."""
    readings = [_norm(x) for x in seen if x]
    if not readings:
        return False
    return any(p in readings or (len(p) >= 6 and _one_edit(p, readings[0])) for p in map(_norm, mine))
