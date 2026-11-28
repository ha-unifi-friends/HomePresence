"""Diagnostics download – enough to understand a decision, without names, faces, plates or positions.

People are numbered (person_1, person_2 …) instead of named; entity ids of persons, trackers and room sensors are
replaced by their kind; Frigate face names, licence plates, lock users and GPS coordinates never leave the house.
"""

from __future__ import annotations

from collections import Counter
from typing import Any

from homeassistant.core import HomeAssistant

from .const import CONF_PEOPLE, CONF_PERSONS, CONF_VISITORS
from .coordinator import PresenceConfigEntry
from .discovery import snapshot
from .repairs import missing_sources


def _anon(text: str, names: dict[str, str]) -> str:
    for real, alias in names.items():
        text = text.replace(real, alias)
    return text


async def async_get_config_entry_diagnostics(hass: HomeAssistant, entry: PresenceConfigEntry) -> dict[str, Any]:
    coord = entry.runtime_data
    setup = coord.engine.setup
    options = dict(entry.options)

    # every real name or id that could appear in a text → an alias
    names: dict[str, str] = {}
    for i, p in enumerate(setup.persons, 1):
        alias = f"person_{i}"
        for real in (p.id, p.name, *p.faces, *p.plates, *p.lock_users, *p.trackers, *p.rooms):
            if real and len(real) > 1:
                names[real] = f"{alias}:{real.split('.', 1)[0]}" if "." in real else alias
    names = dict(sorted(names.items(), key=lambda kv: -len(kv[0])))  # longest first: "anna_wifi" before "anna"

    signals = snapshot(hass, coord.info, options)
    result = coord.data
    persons = {}
    if result is not None:
        for p in result.persons.values():
            persons[_anon(p.id, names)] = {
                "household": p.household,
                "state": p.state if not p.area else "area",
                "probability": p.probability,
                "home_probability": p.home_probability,
                "confidence": p.confidence,
                "sources": [_anon(s, names) for s in p.sources],
                "evidence": [_anon(s, names) for s in p.evidence],
                "reasons": [_anon(s, names) for s in p.reasons],
            }

    return {
        "options": {
            "household": len(options.get(CONF_PERSONS) or []),
            "visitors": len(options.get(CONF_VISITORS) or []),
            "outside_areas": len(setup.outside_areas),
            "entrances": len(setup.entrances) or "automatic",
            "guest_wifi": len(options.get("guest_wifi") or []),
            "outside_zones": len(setup.outside_zones),
            "ignored": len(setup.ignored),
            "persons_with_extras": len(options.get(CONF_PEOPLE) or {}),
        },
        "setup": {
            "areas": len(setup.areas),
            "cameras_with_area": len(setup.camera_areas),
            "home_location_known": setup.home is not None,
            "persons": [
                {
                    "id": _anon(p.id, names),
                    "household": p.household,
                    "trackers": len(p.trackers),
                    "room_sensors": len(p.rooms),
                    "faces": len(p.faces),
                    "plates": len(p.plates),
                    "lock_users": len(p.lock_users),
                }
                for p in setup.persons
            ],
        },
        "signals": dict(Counter(s.kind.value for s in signals.values())),
        "frigate_objects": dict(
            Counter(o.label for o in coord.engine.frigate.active(coord.data.at if coord.data else 0))
        ),
        "missing_sources": len(missing_sources(hass, options)),
        "last_update_success": coord.last_update_success,
        "result": None
        if result is None
        else {
            "persons": persons,
            "guests": {
                "count": result.guests.count,
                "possible": result.guests.possible,
                "estimates": result.guests.estimates,
            },
            "strangers": result.strangers.count,
            "house": result.house.state,
            "areas_occupied": sum(1 for a in result.areas.values() if a.occupied),
            "suggestions": dict(Counter(s.kind for s in result.suggestions)),
        },
        "learning": {
            "noisy_candidates": len(coord.engine.learner.noise),
            "trackers_followed": len(coord.engine.learner.tracker_moves),
            "sources_with_reliability": len(coord.engine.learner.reliability),
        },
    }
