# HomePresence

**Who is where – and who else is around.** A Home Assistant integration that combines phones, Wi-Fi, Bluetooth
(Bermuda), motion, mmWave presence, doors, locks and Frigate into one clear answer per person, plus patterns like
*guests in the house* and *strangers nearby*. Local, explainable, no cloud, no extra dependencies.

[🇬🇧 English](#english) · [🇩🇪 Deutsch](#deutsch) · [Concept (DE)](docs/CONCEPT.md)

> 🧪 **Beta (0.3.0-beta.1).** Betas are GitHub pre-releases (see *Installation*). For comfort automations (lights,
> heating, greetings, notifications). It does **not** arm or disarm an alarm system.

---

## English

### Entities

| Entity | State | Attributes |
|---|---|---|
| `sensor.homepresence_<person>` | area name · `home` · `arriving` · `leaving` · `away` · *unknown* | `probability` (%), `home_probability` (%), `status`, `area_id`, `zone`, `confidence`, `since`, `last_area`, `candidate_area`, `arrival_grace_until`, `distance_m`, `sources`, `evidence`, `reasons` |
| `sensor.homepresence_<person>_at_home_probability` | % the person is at home | |
| `sensor.homepresence_guests` | number of guests (at least) | `visitors`, `faces`, `estimates`, `reasons` |
| `binary_sensor.homepresence_guests_present` | on / off | |
| `sensor.homepresence_strangers` | unknown people outside | `cameras`, `zones`, `since`, `longest_s`, `reasons` |
| `binary_sensor.homepresence_strangers_nearby` | on / off | |
| `sensor.homepresence_household_at_home` | household members at home | |
| `sensor.homepresence_house` | occupied · empty · *unknown* | `arriving`, `reasons` |
| `binary_sensor.homepresence_house_occupied` | on / off / *unknown* | |
| `binary_sensor.homepresence_<area>_occupied` | one per HA area, put into that area once | `people`, `count`, `sources`, `outside`, `until` |
| `switch.homepresence_guest_mode` | guest mode | |
| `sensor.homepresence_suggestions` | learned suggestions (diagnostic) | `suggestions` |

When an evaluation fails or the integration is unloaded, **every entity becomes `unavailable`** – no stale value.
If an entity you chose is deleted, a **Repair** appears (*Settings → System → Repairs*) and removes it with one
click. The device page offers a **diagnostics download** without names, faces, plates or positions.

### How it decides
Per person, the first matching evidence wins: **room** (face on an inside camera, Bermuda area) → **leaving**
(entrance door, then gone from GPS/room while Wi-Fi still lags) → **home** (Wi-Fi/Bluetooth, own lock code) →
**arriving** (GPS home but not inside yet, or approaching within 1 km, or face on an outside camera) → **away**.
A person without any source (a child without a phone) is *unknown*, never *away*.

**Arrival grace:** coming home, Bluetooth often hears the phone through the wall minutes before the person is inside.
From the change away → home (never from a state restored after a restart) a household member stays **arriving** until
an entrance door opened *and* closed, or for *Arrival grace (minutes)* (default 5, 0 = off). The room the tracker
reports meanwhile is only shown as `candidate_area`, and the person may be the one an outside camera sees – no false
stranger (and no floodlight) on the way in. A new Bluetooth room replaces the previous one only after 60 s.

**Probability in %:** every source has a likelihood ratio (Wi-Fi home ×20, GPS away ×0.07, face inside ×(1+60·score)
…), multiplied on 50 % odds and kept within 1–99 %. It is computed apart from the decision, so conflicting sources
show up as a low percentage. Each tracker's own ratio is learned from facts over time.

**Frigate:** person counts per camera or zone (no set-up), and with MQTT faces with score, licence plates
(Frigate 0.16+ `tracked_object_update`), zones named like areas, outside zones. Own car in the driveway or own face
outside → *arriving*; then an entrance door → *home*. Faces Frigate knows that belong to nobody here → named guests.

**UniFi Protect** (no set-up): *person detected* of each camera counts as one person in the camera's area (the
device's area) – held for 60 s after Protect ends its event or drops out for a moment, so an area does not flicker.
The doorbell's ring sensor is not presence. Licence plates come from the camera's *vehicle* event: own plate (OCR
alternatives with ≥ 85 % confidence, O/0 and I/1 mix-ups, and one character off included) → *arriving*, for 5 min
after the event. Protect gives no face names to
Home Assistant, so faces do not identify anybody here. A camera without an area shows up as a set-up hint.

**Nuki keypad** (Nuki's own MQTT, no set-up): an unlock with a code or an assigned fingerprint names the person –
add the code id (or `lock id:code id`) to the person's *lock users*. Set Nuki's door sensor to *Show as → Door* so it
counts as an entrance.

**Areas in automations:** each area sensor is put into its area when it is created, so `area_entities('kitchen')`
contains it – e.g. *all lights off except where somebody is*. Move or remove it and that choice stays.

Guests and strangers are **lower bounds** from several methods (named visitors, steady presence in rooms nobody of
the household is in, inside camera counts, guest Wi-Fi devices, activity while everybody is away, guest mode).
Strangers = people seen outside − known people who may be out there (arriving, in the arrival grace, leaving, located
outside, face recognised outside, or just came in); the `reason` says who was matched. Details: [docs/CONCEPT.md](docs/CONCEPT.md).

### Why? – transparency
- Every entity has a `reason` attribute: one sentence with the sources and their age, e.g. *"motion 2 min ago:
  binary_sensor.driveway – holds in 3 min"*. Persons add `evidence` (each source with weight and age), areas
  `details` and `until`.
- Every change is written to the **logbook** with its reason.
- **`homepresence.explain`** (Developer tools → Actions) returns the full derivation of one entity.
- A ready-made **dashboard card** ("who is where – and why"): [docs/dashboard.md](docs/dashboard.md).

### Bluetooth: home and room
1. **Private BLE Device** (core integration) with the iPhone's IRK gives a Bluetooth tracker – a reliable *home*
   even when the phone drops Wi-Fi. Assign it under *Configure → Sources of a person*.
2. **Bermuda** (Marketplace) adds the **room**. It picks up Private BLE Device phones by itself and creates its own
   device for them; HomePresence finds that device's `sensor.…_area` through the shared device identifier – no
   assignment needed.
3. Without Bermuda, HomePresence takes the area of the **Bluetooth scanner that hears the phone best** (a Shelly or
   ESPHome proxy with an area) – only while the tracker reported in the last 2 minutes, and with less certainty
   (0.6 instead of 0.8), because Home Assistant switches to a nearer scanner only after a while.

Bermuda's own tracker for the same phone is not counted as a second witness, and it is never suggested as "belongs
to" the person.

### Auto patterns
It learns – from facts only, as suggestions you accept or dismiss – which motion sensors fire while the house is
empty (pets, robots), which unassigned Wi-Fi/Bluetooth device belongs to whom, and which devices never leave
(TV, speaker). The same list shows set-up hints: sensors without an area, people with GPS only, trackers that
stopped reporting. Services: `homepresence.accept_suggestion`, `homepresence.dismiss_suggestion`.

### Installation
1. **Marketplace** (Home Assistant 2026.11+): *Settings → Marketplace → ⋮ → Add from a GitHub link* →
   `https://github.com/ha-unifi-friends/HomePresence`.
   **HACS:** ⋮ → *Custom repositories* → the same link, type *Integration*.
2. Download **HomePresence**. For a beta, switch on *Show beta versions* and choose the newest `-beta` version –
   without it only stable releases are offered. Restart Home Assistant.
3. *Settings → Devices & services → Add integration → HomePresence*: choose the household, regular visitors,
   outside areas and (optionally) entrance doors and guest Wi-Fi counters. Everything else is found from the areas.
   *Configure → General* adds *Arrival grace (minutes)* (default 5) and camera zones that are outside.
4. Optional per person (*Configure → Sources of a person*): extra trackers, room sensors, Frigate face names, lock
   users, licence plates. The same settings, with the devices found for each person, are on the tab *Persons & devices*
   of the **Floor plan** page in the sidebar (admins).

Requirements: Home Assistant 2025.1 or newer. Frigate faces and outside persons need the MQTT integration.

### Floor plan (preview)
The integration brings its own page and card – nothing extra to install. Admins find **Floor plan** in the sidebar
(switch it off under *Configure → General*). To put the plan into a dashboard, add a card of type
`custom:homepresence-floor-card` (option `floor: <floor id>`; without it the floor can be picked on the card).

1. **Draw** (admins: *Edit*): choose the floor and a grid of 0.25 or 0.5 m, tap the corners of the outer wall, drag
   rectangles for your areas – several rectangles of one area become one room (L shape); the new one stays selected so
   it can be adjusted right away. Rooms dock to their neighbours with one inner wall between them (*Inner walls*,
   default 0.15 m) and never overlap; *Even gaps* evens out the gaps of an imported plan. Mark garden or terrace as *outdoor* and drag the *away zone* outside the house.
   *Scale*: draw a line along something you know (a wall of a room) and enter its real length – the whole plan is
   resized.
2. **Background:** upload an image of your old plan (PNG, JPEG, WebP or SVG; stored in `.storage/homepresence_plans`
   and shown only to logged-in users) or use a file from `/local/…`, turn it with *Rotate 90°* if it lies on its side,
   then trace it and fix the size with *Scale*.
3. **Import an SVG plan:** an SVG in the HomePresence format brings the outer wall, the rooms and the scale; rooms named
   like your areas are assigned automatically. *Download the example SVG* in the editor – it describes the format for
   an AI assistant: give it the example, your old plan and the list of your area names, and import its result.
4. **Devices** (tool *Devices*): the devices of the room just drawn (filter by type, search, *all areas*); drag them
   onto the plan, or tap one and then the plan. Windows, doors and locks snap to the nearest wall and move along with it.
5. **Save** (top bar) stores everything in `.storage/homepresence.map`; every save is a version (*Versions*: the last 30
   per floor, load one and save it to go back).

**View.** Every device of an area appears in its room in an even grid (pinned ones at their pin); the icon shows its
state (a light in its colour, an open window highlighted). Tap toggles lights, switches, fans and helpers; everything
else – and a long press – opens its details. A lock, cover or alarm is never switched from the plan. Rooms turn yellow
while a light is on and get a stronger outline while somebody is there. Persons are shown as their picture or initials
in their room (tap: where, why, how sure, which devices), guests as *+N*, their phones and watches next to them. Who is
away moves into the away zone with the name of the HA zone under it; leaving and arriving people wait at its edge.
*Layers* opens chips that switch layers on and off (lights, windows & doors, climate, media, persons, tracked devices, alarm, BT scanners,
other sensors); the choice is kept per user in the browser. With [Alarmo](https://github.com/nielsfaber/alarmo) the
sensors get a ring in the colours of the modes that use them (filled = watched now, thin = not now, dashed = bypassed,
red and pulsing = open while armed) and the alarm panel sits in the corner (tap = details) – HomePresence only reads
Alarmo through its own API and never arms or disarms anything.

**Lights off where nobody is.** The button on the card (with a list to confirm first), the button entity and the
service `homepresence.lights_off_unoccupied` turn off lights only in areas HomePresence *knows* to be empty: areas
nobody can tell about, with motion in the last `grace_minutes` (5), with the label `presence_keep_on` or outdoors
(unless `include_outdoor`) keep their lights. Options: `floor_id`, `exclude_areas`, `exclude_labels`, `dry_run`; the
response lists what went off and why the rest stayed on.

**Calibration (room by Bluetooth fingerprint).** *Calibrate* (admins): pick a phone or watch, put it at a spot, step
away and tap that spot on the plan – for 30 s the integration records how strongly every Bluetooth scanner hears it
(a sample). Record a few spots in every room; rooms without samples are outlined. From then on the room of that device is
the one whose samples look most alike (the three nearest samples vote); it changes only after two equal results in a
row (*Configure → General*) or at once when very sure. Rooms without samples and unsure results keep Bermuda's room.
The person sensor shows `room_source` (fingerprint, bermuda, …), `room_confidence` and the nearest samples.

Card options (YAML): `floor`, `title`, `filters` (default layers), `exclude` (entity ids and labels),
`alarm_colors` (e.g. `{away: "#2196f3", night: "#9c27b0", always_on: "#4caf50"}`), `alarm_panel`, `area_colors`
(`both`, `lights`, `presence`, `none`), `device_lines`, `lights_off` (false hides the button), `lights_off_options`
(`grace_minutes`, `exclude_areas`, `exclude_labels`, `include_outdoor`).

### Works well with Advanced Presence Detection
[Advanced Presence Detection](https://github.com/Vicingtosh/Advanced-Presence-Detection) keeps *one room* occupied
while someone sits still (motion plus controls like a closed door, a running TV, a bed sensor). Its sensor is a
`binary_sensor` with `device_class: occupancy`, so HomePresence uses it automatically as steady presence in that area:
better room occupancy here, and guest counting without mmWave sensors. HomePresence answers *who* is where in the whole
house; Advanced Presence Detection answers *whether* a single room is in use.

---

## Deutsch

**Wer ist wo – und wer ist sonst noch da.** Eine Home-Assistant-Integration, die Handys, WLAN, Bluetooth (Bermuda),
Bewegung, mmWave-Präsenz, Türen, Schlösser und Frigate zu einer klaren Antwort pro Person zusammenführt, dazu Muster
wie *Gäste im Haus* und *Fremde in der Nähe*. Lokal, erklärbar, ohne Cloud.

- **Pro Person:** Raum · `home` · `arriving` · `leaving` · `away` – mit **Wahrscheinlichkeit in %**, Quellen und Gründen.
- **Frigate:** Personen pro Kamera/Zone, Gesichter mit Score, Kennzeichen (eigenes Auto → kommt heim), Fremde draussen.
- **UniFi Protect:** «Person erkannt» pro Kamera (mit 60 s Haltezeit), Kennzeichen aus dem Fahrzeug-Event (eigenes Auto
  → kommt heim). Ohne Einrichtung; Kameras brauchen einen Bereich.
- **Nuki-Keypad** (eigenes MQTT von Nuki): Code oder zugeordneter Finger nennt die Person – Code-ID (oder
  `Schloss-ID:Code-ID`) bei den *Schloss-Benutzern* der Person eintragen. Den Türsensor auf «Anzeigen als → Tür» stellen.
- **Ankunfts-Kulanz:** Wer heimkommt, bleibt `arriving`, bis eine Eingangstür auf- und zugegangen ist (oder 5 min,
  einstellbar unter *Konfigurieren → Allgemein*) – das Handy, das man durch die Wand hört, setzt niemanden zu früh in
  einen Raum, und die Aussenkamera meldet dabei keinen Fremden. Ein neuer Bluetooth-Raum gilt erst nach 60 s.
- **Bereiche in Automationen:** jeder Bereichssensor liegt in seinem Bereich – z. B. «alle Lichter aus, ausser wo jemand ist».
- **Muster:** Gäste (mindestens N, mit Namen, wenn bekannt), Fremde draussen, Haus belegt/leer, jeder Bereich belegt.
- **Auto-Muster:** lernt laute Sensoren, Gerät → Person und stationäre Geräte – nur als Vorschlag.
- **Robust:** schlägt eine Auswertung fehl, sind alle Entitäten `unavailable` statt mit altem Wert.
- **Kein Alarm:** schaltet nie etwas scharf oder unscharf.

**Grundriss (Vorschau, vorerst nur Englisch):** Admins finden **Floor plan** in der Seitenleiste (abschaltbar unter *Konfigurieren →
Allgemein*); für ein Dashboard gibt es die Karte `custom:homepresence-floor-card` – beides liefert die Integration selbst
aus. *Edit*: Stockwerk und Raster wählen, Aussenwand antippen, Rechtecke für die Bereiche aufziehen (mehrere eines
Bereichs werden ein Raum, L-Form; das neue bleibt zum Anpassen gewählt; Räume docken mit einer Innenwand Abstand an
den Nachbarn an und überlappen nie, *Even gaps* gleicht die Abstände an), Garten/Terrasse = *Outdoor*, Away-Zone ausserhalb
des Hauses. *Scale*: Linie über eine bekannte Strecke ziehen, echte Länge eingeben – der ganze Plan wird umgerechnet.
Hintergrund: alten Plan hochladen (PNG, JPEG, WebP, SVG; nur für angemeldete Benutzer sichtbar) und nachzeichnen.
*Import SVG floor plan*: ein SVG im HomePresence-Format bringt Aussenwand, Räume und Massstab mit, gleichnamige Bereiche
werden automatisch zugeordnet – das Muster-SVG im Editor enthält die Anleitung für einen KI-Assistenten (Muster + alter
Plan + Liste der Bereichsnamen übergeben). Werkzeug *Devices*: Geräte auf den Plan ziehen; Fenster, Türen und Schlösser
rasten an der Wand ein. *Save* oben; jedes Speichern ist eine Version (*Versions*, die letzten 30 pro Stockwerk).
Ansicht: Geräte erscheinen in ihrem Raum (Antippen schaltet Licht/Schalter/Ventilator, sonst und bei langem Druck
Details; Schlösser, Storen und Alarm nie), Räume werden gelb bei Licht und deutlicher umrandet, wenn jemand da ist;
Personen mit Bild oder Initialen im Raum, Abwesende wandern in die Away-Zone (mit HA-Zone), Ebenen-Chips hinter *Layers* (pro Benutzer gespeichert). Bedienbar mit Tastatur (Enter schaltet, Shift+Enter Details).
Tab *Persons & devices* auf derselben Seite (Admins): Haushalt/Besucher und pro Person Tracker, Raumsensoren, Gesichter,
Schloss-Benutzer und Kennzeichen – wie *Konfigurieren*, mit den gefundenen Geräten der Person.
Alarmo wird nur gelesen: Ringe in den Farben der Modi, Panel in der Ecke. *Lights off* bzw. der Dienst
`homepresence.lights_off_unoccupied` schaltet Licht nur in Bereichen aus, die sicher leer sind (nicht bei unbekannter
Anwesenheit, Bewegung in den letzten 5 min, Label `presence_keep_on`, aussen). *Calibrate*: Gerät hinlegen, Stelle im
Plan antippen, 30 s Aufnahme; mit ein paar Proben pro Raum bestimmt der Bluetooth-Fingerprint den Raum (Räume ohne
Proben und unsichere Ergebnisse: weiter Bermuda).

Installation wie oben (Marketplace → «Add from a GitHub link», oder HACS → Benutzerdefinierte Repositories).
Passt gut zu [Advanced Presence Detection](https://github.com/Vicingtosh/Advanced-Presence-Detection): deren
Raum-Sensoren nimmt HomePresence automatisch als stetige Präsenz. Das Konzept mit allen Regeln und der Roadmap steht in
[docs/CONCEPT.md](docs/CONCEPT.md).

---

## Releases

Betas and stable versions are published with `python3 tools/release.py <version> "note" …` (a new version in the
manifest on main is enough – the workflow sets the tag) – `0.3.0-beta.1` becomes
a pre-release (beta channel in HACS), `0.3.0` a stable release. See the script for details.

## Development

```bash
pip install -r requirements_test.txt
pytest            # core scenarios + integration tests in a test Home Assistant
ruff check . && ruff format --check .
```

The logic lives in `custom_components/homepresence/core/` and does not import Home Assistant.

MIT License
