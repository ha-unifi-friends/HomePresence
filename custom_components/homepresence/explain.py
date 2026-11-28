"""Transparency: why is a HomePresence entity in its state?

- `changes()` – one plain-language line per state change, written to the logbook (event `homepresence_change`).
- `explain()` – the full derivation of one entity, returned by the service `homepresence.explain`.
"""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er

from .const import DOMAIN
from .core.model import UNKNOWN, PersonResult, Result


def iso(ts: float | None) -> str | None:
    return datetime.fromtimestamp(ts, UTC).isoformat() if ts else None


EVENT_CHANGE = f"{DOMAIN}_change"


def _person_state(p: PersonResult, areas: dict[str, str]) -> str:
    if p.area:
        return areas.get(p.area, p.area)
    return "unknown" if p.state == UNKNOWN else p.state


def changes(old: Result | None, new: Result, areas: dict[str, str]) -> list[tuple[str, str, str]]:
    """(entity domain, unique id suffix, message) for everything that changed since the last evaluation."""
    if old is None:
        return []
    out: list[tuple[str, str, str]] = []
    for pid, p in new.persons.items():
        before = old.persons.get(pid)
        if before is None or before.state != p.state:
            pct = f" ({p.probability} %)" if p.probability is not None else ""
            out.append(("sensor", f"person_{pid}", f"{p.name}: {_person_state(p, areas)}{pct} – {p.reason}"))
    for aid, a in new.areas.items():
        before = old.areas.get(aid)
        if before is not None and before.occupied != a.occupied:
            out.append(
                ("binary_sensor", f"area_{aid}", f"{a.name} {'occupied' if a.occupied else 'free'} – {a.reason}")
            )
    if old.house.state != new.house.state:
        out.append(("binary_sensor", "house_occupied", f"house {new.house.state} – {'; '.join(new.house.reasons)}"))
    if old.guests.count != new.guests.count:
        why = "; ".join(new.guests.reasons) or "no sure sign of guests any more"
        out.append(("sensor", "guests", f"{new.guests.count} guests – {why}"))
    if old.strangers.count != new.strangers.count:
        why = "; ".join(new.strangers.reasons) or "nobody unknown outside any more"
        out.append(("sensor", "strangers", f"{new.strangers.count} strangers nearby – {why}"))
    return out


def explain(hass: HomeAssistant, coordinator: Any, entity_id: str) -> dict[str, Any]:
    """Everything behind one HomePresence entity."""
    entry = er.async_get(hass).async_get(entity_id)
    if entry is None or entry.platform != DOMAIN:
        raise ValueError(f"{entity_id} is not a HomePresence entity")
    key = (entry.unique_id or "").removeprefix(f"{coordinator.config_entry.entry_id}_")
    data: Result | None = coordinator.data
    if data is None:
        return {"entity_id": entity_id, "error": "no evaluation yet"}
    setup = coordinator.engine.setup
    out: dict[str, Any] = {"entity_id": entity_id, "evaluated_at": iso(data.at)}

    pid = key.removeprefix("person_").removeprefix("home_probability_")
    if key.startswith(("person_", "home_probability_")) and pid in data.persons:
        p = data.persons[pid]
        out |= {
            "person": p.name,
            "state": _person_state(p, setup.areas),
            "reason": p.reason,
            "probability": p.probability,
            "home_probability": p.home_probability,
            "confidence": p.confidence,
            "since": iso(p.since),
            "rule": "first match wins: room → leaving → Wi-Fi/Bluetooth/own code → GPS home (arriving until an entry) "
            "→ entered → approaching / face / own car → remembered → away / unknown",
            "evidence": p.evidence,
            "how_the_percentage_is_made": "start 50 %, every source multiplies the odds by its ratio (×); "
            "older or duplicate trackers count less (weight); result kept within 1–99 %",
            "reasons": p.reasons,
            "sources": p.sources,
            "last_area": setup.areas.get(p.last_area, p.last_area) if p.last_area else None,
            "rooms_last_hour": {setup.areas.get(a, a): iso(t) for a, t in p.recent_areas.items()},
            "distance_m": p.distance_m,
            "zone": p.zone,
        }
    elif key.startswith("area_") and key.removeprefix("area_") in data.areas:
        a = data.areas[key.removeprefix("area_")]
        names = {p.id: p.name for p in setup.persons}
        out |= {
            "area": a.name,
            "occupied": a.occupied,
            "reason": a.reason,
            "until": iso(a.until),
            "details": a.details,
            "people": [names.get(p, p) for p in a.people],
            "camera_count": a.count,
            "outside": a.outside,
            "floor": setup.zone_name(setup.zone(a.area)),
            "rule": "occupied by motion (holds 5 min), steady presence, a camera seeing a person, "
            "or a person located here",
        }
    elif key in ("guests", "guests_present"):
        g = data.guests
        out |= {
            "count": g.count,
            "possible": g.possible,
            "reasons": g.reasons,
            "possible_reasons": g.possible_reasons,
            "estimates": g.estimates,
            "rule": "count = the highest sure method (visitors, cameras, guest Wi-Fi, activity while everybody "
            "is surely away, guest mode); rooms nobody can explain only make 'possible'",
        }
    elif key in ("strangers", "strangers_nearby"):
        s = data.strangers
        out |= {
            "count": s.count,
            "reasons": s.reasons,
            "cameras": s.cameras,
            "zones": s.zones,
            "since": iso(s.since),
            "longest_s": s.longest_s,
            "rule": "persons outside without a known face after 10 s, minus people arriving",
        }
    elif key in ("house", "house_occupied", "household_home"):
        h = data.house
        out |= {
            "state": h.state,
            "household_home": h.household_home,
            "arriving": h.arriving,
            "reasons": h.reasons,
            "rule": "occupied when somebody of the household is home, guests are there or something happens "
            "inside; empty only when everybody is away and nothing happens inside; otherwise unknown",
        }
    elif key == "suggestions":
        out["suggestions"] = [
            {"kind": s.kind, "entity_id": s.entity_id, "person": s.person, "detail": s.detail} for s in data.suggestions
        ]
    else:
        out["note"] = "nothing to explain for this entity"
    return out
