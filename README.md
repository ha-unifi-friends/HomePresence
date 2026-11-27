# Advanced Presence

**Who is where – and who else is around.** A Home Assistant integration that combines phones, Wi-Fi, Bluetooth
(Bermuda), motion, mmWave presence, doors, locks and Frigate into one clear answer per person, plus patterns like
*guests in the house* and *strangers nearby*. Local, explainable, no cloud, no extra dependencies.

[🇬🇧 English](#english) · [🇩🇪 Deutsch](#deutsch) · [Concept (DE)](docs/CONCEPT.md)

> ⚠️ **Early version (0.1).** For comfort automations (lights, heating, greetings, notifications). It does **not**
> arm or disarm an alarm system.

---

## English

### Entities

| Entity | State | Attributes |
|---|---|---|
| `sensor.advanced_presence_<person>` | area name · `home` · `arriving` · `leaving` · `away` · *unknown* | `status`, `area_id`, `zone`, `confidence`, `since`, `last_area`, `distance_m`, `sources`, `reasons` |
| `sensor.advanced_presence_guests` | number of guests (at least) | `visitors`, `estimates`, `reasons` |
| `binary_sensor.advanced_presence_guests_present` | on / off | |
| `sensor.advanced_presence_strangers` | unknown people outside | `cameras`, `since`, `reasons` |
| `binary_sensor.advanced_presence_strangers_nearby` | on / off | |
| `sensor.advanced_presence_household_at_home` | household members at home | |
| `sensor.advanced_presence_house` | occupied · empty · *unknown* | `arriving`, `reasons` |
| `binary_sensor.advanced_presence_house_occupied` | on / off / *unknown* | |
| `binary_sensor.advanced_presence_<area>_occupied` | one per HA area | `people`, `count`, `sources`, `outside` |
| `switch.advanced_presence_guest_mode` | guest mode | |
| `sensor.advanced_presence_suggestions` | learned suggestions (diagnostic) | `suggestions` |

When an evaluation fails or the integration is unloaded, **every entity becomes `unavailable`** – no stale value.

### How it decides
Per person, the first matching evidence wins: **room** (face on an inside camera, Bermuda area) → **leaving**
(entrance door, then gone from GPS/room while Wi-Fi still lags) → **home** (Wi-Fi/Bluetooth, own lock code) →
**arriving** (GPS home but not inside yet, or approaching within 1 km, or face on an outside camera) → **away**.
A person without any source (a child without a phone) is *unknown*, never *away*.

Guests and strangers are **lower bounds** from several methods (named visitors, steady presence in rooms nobody of
the household is in, inside camera counts, guest Wi-Fi devices, activity while everybody is away, guest mode).
Strangers are people on outside cameras without a known face, after a short grace period, not counting people who
are just arriving. Details: [docs/CONCEPT.md](docs/CONCEPT.md).

### Auto patterns
It learns – from facts only, as suggestions you accept or dismiss – which motion sensors fire while the house is
empty (pets, robots), which unassigned Wi-Fi/Bluetooth device belongs to whom, and which devices never leave
(TV, speaker). Services: `advanced_presence.accept_suggestion`, `advanced_presence.dismiss_suggestion`.

### Installation
1. HACS → ⋮ → *Custom repositories* → `https://github.com/ha-unifi-friends/AdvancedPresenceSensor`, type *Integration*.
2. Install **Advanced Presence**, restart Home Assistant.
3. *Settings → Devices & services → Add integration → Advanced Presence*: choose the household, regular visitors,
   outside areas and (optionally) entrance doors and guest Wi-Fi counters. Everything else is found from the areas.
4. Optional per person (*Configure → Sources of a person*): extra trackers, room sensors, Frigate face names, lock users.

Requirements: Home Assistant 2025.1 or newer. Frigate faces and outside persons need the MQTT integration.

---

## Deutsch

**Wer ist wo – und wer ist sonst noch da.** Eine Home-Assistant-Integration, die Handys, WLAN, Bluetooth (Bermuda),
Bewegung, mmWave-Präsenz, Türen, Schlösser und Frigate zu einer klaren Antwort pro Person zusammenführt, dazu Muster
wie *Gäste im Haus* und *Fremde in der Nähe*. Lokal, erklärbar, ohne Cloud.

- **Pro Person:** Raum · `home` · `arriving` · `leaving` · `away` – mit Sicherheit, Quellen und Gründen.
- **Muster:** Gäste (mindestens N, mit Namen, wenn bekannt), Fremde draussen, Haus belegt/leer, jeder Bereich belegt.
- **Auto-Muster:** lernt laute Sensoren, Gerät → Person und stationäre Geräte – nur als Vorschlag.
- **Robust:** schlägt eine Auswertung fehl, sind alle Entitäten `unavailable` statt mit altem Wert.
- **Kein Alarm:** schaltet nie etwas scharf oder unscharf.

Installation wie oben (HACS → Benutzerdefinierte Repositories). Das Konzept mit allen Regeln und der Roadmap steht in
[docs/CONCEPT.md](docs/CONCEPT.md).

---

## Development

```bash
pip install -r requirements_test.txt
pytest            # core scenarios + integration tests in a test Home Assistant
ruff check . && ruff format --check .
```

The logic lives in `custom_components/advanced_presence/core/` and does not import Home Assistant.

MIT License
