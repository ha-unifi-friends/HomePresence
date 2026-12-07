# Changelog

## 0.4.0-beta.9
- Card: icon buttons in the header (labels on wide cards, icons only on narrow ones); the layer chips sit behind a Layers button (open or closed is kept per user) and carry icons.
- Person details and the lights-off list open as a dialog over the plan: focus moves into it, Escape or a tap beside it closes it; the person dialog shows a picture and a probability bar.
- Devices and persons on the plan work with the keyboard (Tab, Enter toggles or opens, Shift+Enter details) and have screen reader labels and a larger touch area; a toggled device pulses until its state changes; haptic feedback on toggle, long press and lights off.
- Loading spinner, error with Retry, and an empty floor offers Draw floor plan to admins; animations respect reduced motion.
- Persons & devices tab: Unsaved changes marker with Discard, text typed but not yet added is saved too, saving shows progress and a toast, leaving the tab or page with unsaved changes asks first; tabs work with the arrow keys and stay at the top while scrolling.

## 0.4.0-beta.8
- Floor plan page: second tab Persons & devices (admins) – household and visitors, and per person extra trackers, room sensors, Frigate faces, lock users and licence plates, next to the sources found automatically and the person's tracked devices. Same settings as Configure; saving reloads the integration.

## 0.4.0-beta.7
- Background image: Rotate 90° turns it a quarter clockwise around its middle (0, 90, 180, 270°) – for scans or photos of a plan that lie on their side.

## 0.4.0-beta.6
- Outer wall: a corner snaps to a right angle – it lines up with the neighbouring corners while drawing and dragging (within 0.35 m, or when the wall is less than 5° off straight).
- Rooms reach to the middle of their inner walls: two neighbouring rooms share one thick wall line (as thick as Inner walls) instead of two thin edges with a gap.

## 0.4.0-beta.5
- Floor plan view: every device of an area appears in its room in an even grid (pinned ones at their pin), coloured by state (a light in its colour, open windows highlighted). Tap toggles lights, switches, fans and helpers; other devices and a long press open their details – locks, covers and alarms are never switched from the plan.
- Rooms turn yellow while a light is on and get a stronger outline while somebody is there.
- Persons live on the plan: picture or initials in their room (tap: where, why, how sure, which devices), guests as +N, phones and watches next to their person. Who is away moves into the away zone (with the HA zone name), leaving and arriving people wait at its edge; unknown persons stay greyed in the house – never away.
- Layer chips (lights, windows & doors, climate, media, persons, tracked devices, alarm, BT scanners, other sensors), kept per user in the browser; card options floor, filters, exclude, alarm_colors, alarm_panel, area_colors, device_lines, lights_off, lights_off_options.
- Alarmo (read only, through its own API): sensors get a ring in the colours of their modes (filled = watched now, thin = not now, dashed = bypassed, red and pulsing = open while armed), legend, alarm panel tile – nothing is ever armed or disarmed.
- Lights off where nobody is: card button with a list to confirm (only the confirmed lights can go off), button entity and service homepresence.lights_off_unoccupied (floor_id, exclude_areas, exclude_labels, grace_minutes, include_outdoor, dry_run, entity_id) – only areas known to be empty; unknown areas, recent motion, label presence_keep_on, outdoor areas and light groups are left alone. Area sensors show known and last_motion.
- Room by Bluetooth fingerprint: Calibrate on the card records how every scanner hears a device at a tapped spot (30 s, median per scanner). With samples, the three nearest samples decide the room; it changes after two equal results at least 5 s apart (Configure → General) or at once when very sure. Rooms without samples, far or unsure results and Bermuda's "away" keep Bermuda in charge. The person sensor shows room_source, room_confidence and the nearest samples.
- Live data for the card over the WebSocket (homepresence/map/subscribe_live); samples: record_sample, list_samples, delete_sample (admins).

## 0.4.0-beta.4
- Rooms side by side: drawing, moving and resizing snap a room's edge to the neighbour's edge one inner wall away, to edges in line and to the outer wall; without a neighbour close by the grid applies.
- Rooms of different areas can no longer overlap or come closer than one inner wall – an edge stops at the neighbour. Rectangles of the same area (L shape) may still overlap.
- Inner walls (m) per floor, default 0.15; Even gaps sets the gaps between neighbouring rooms (e.g. of an imported plan) to exactly that.

## 0.4.0-beta.3
- Floor plan editor: Save, Cancel and Versions in the top bar.
- Every save is a version (the last 30 per floor, a deleted plan too); Versions lists them, Load puts one into the editor and Save makes it current again.
- Drawing rooms: after a rectangle is drawn the area tool stays active with it selected, so it can be moved and resized right away – no more jump to the device list. Devices come with the Devices tool (for the room just drawn).
- Several rectangles of one area are shown as one room with a single outline; a rectangle completely inside another is dropped on save.
- Scale tool: draw a line along a known length (e.g. a wall), enter the real length – the whole plan is resized.
- Background image upload (PNG, JPEG, WebP, SVG, up to 10 MB): stored in .storage/homepresence_plans, shown only to logged-in users; unused images are removed.
- SVG import: an SVG in the HomePresence format brings the outer wall, rooms (also L shaped) and the scale; rooms named like an area are assigned automatically, the others can be picked; the SVG can become the background. The editor offers an example SVG with instructions for an AI assistant to convert an old plan.
- The view now shows the background image too.

## 0.4.0-beta.2
- Floor plan in the sidebar: admins find 'Floor plan' in the sidebar – the plan on a page of its own, no dashboard or card needed. Switch it off under Configure → General → Floor plan in the sidebar.
- The floor can be picked on the plan when the card has no fixed floor.
- The floor plan page and card are in English for now, whatever the language of Home Assistant.

## 0.4.0-beta.1
- Floor plan (preview): a card that comes with the integration (custom:homepresence-floor-card) – no separate install. Draw the outer wall, areas as rectangles (several make an L shape, outdoor areas marked), an away zone and an optional background image from /local/ per Home Assistant floor.
- Place devices: after an area is drawn, its devices are listed (all areas, type filter, search); drag them onto the plan or tap one and then the plan.
- Windows, doors and locks snap to the nearest wall within 0.5 m and move along with it; open ones are highlighted.
- Stored in .storage/homepresence.map and kept across restarts; only admins can save or delete a plan.

## 0.3.0-beta.10
- Arrival grace: a household member coming home stays arriving until an entrance door opened and closed (or after Arrival grace (minutes), default 5, 0 = off) – Bluetooth through the wall no longer puts them into a room early. A state restored after a restart never starts it.
- During the arrival grace the tracker's room is only shown as candidate_area (not area_id or last_area); new attribute arrival_grace_until.
- Strangers = people seen outside minus known people who may be out there (arriving, in the arrival grace, leaving, located outside, face recognised outside, just came in); the reason names who was matched.
- A new Bluetooth room replaces the previous one only after 60 s – no more room jumps every minute.
- Entrance doors: a door that is open but not closed again no longer ends an arrival.

## 0.3.0-beta.9
- UniFi Protect: 'person detected' of each camera counts as a person in the camera's area (recognised by its translation key, not the entity id), held for 60 s after Protect ends its event or reconnects.
- UniFi Protect: the doorbell ring sensor is no longer taken for presence.
- UniFi Protect licence plates from the vehicle event: own plate (OCR alternatives from 85 %, O/0 and I/1, one character off) means arriving for 5 min; the event time counts, not a restart.
- Nuki keypad over Nuki's own MQTT: an unlock with a code or an assigned fingerprint names the person – add the code id (or lock id:code id) to the person's lock users.
- Each area occupancy sensor is put into its area once, so area_entities() finds it (e.g. all lights off except where somebody is).
- Set-up hint for cameras without an area; licence plates no longer appear in reasons.

## 0.3.0-beta.8
- Why? Every entity has a reason attribute with the sources and their age; areas say when a motion hold ends.
- Every change is written to the logbook with its reason.
- New action homepresence.explain returns the full derivation of an entity.
- Ready-made dashboard card: docs/dashboard.md.

## 0.3.0-beta.7
- Guests: only sure signs count in the state (visitors, cameras, guest Wi-Fi, guest mode, activity while everybody is surely away). Presence in rooms nobody can explain is shown as 'possible' only.
- Possible guests per floor: presence must last 5 minutes and no household member may be on that floor now or in the last 10 minutes.

## 0.3.0-beta.6
- Bermuda: the room sensor of a Private BLE Device phone is found automatically (Bermuda creates its own device with the same identifier).
- Without Bermuda: room from the Bluetooth scanner that hears the phone best – only while the tracker reported in the last 2 minutes.
- Bermuda's own tracker for the same phone is not a second witness and is never suggested as belonging to the person.

## 0.3.0-beta.5
- Trackers count less when their last update is old, and several trackers of the same kind no longer add up to 99 % (a frozen laptop tracker kept a person 'home' with full weight).
- Set-up hints in the suggestions: sensors without an area, people with GPS only, trackers that stopped reporting.

## 0.3.0-beta.4
- Domain is now homepresence (two other repositories already use home_presence). Remove HomePresence and set it up again; entity ids stay sensor.homepresence_…

## 0.3.0-beta.3
- Repairs: a chosen entity that no longer exists shows up under Settings → System → Repairs and is removed with one click.
- Diagnostics download without names, faces, licence plates, lock users or positions.
- Brand icons for the integration (light and dark).

## 0.3.0-beta.2
- Simpler set-up: no Frigate MQTT prefix field any more (Frigate's default `frigate` is used); the outside camera
  zones moved to the options (*Configure → General*), as they are only needed for cameras that also see the street.

## 0.3.0-beta.1
- New name: **HomePresence** (domain `home_presence`, entities `sensor.homepresence_…`). Replaces
  0.2.0-beta.1 "Advanced Presence" – remove that one and set HomePresence up again.
- README: installation from the Home Assistant Marketplace; works well with Advanced Presence Detection.

## 0.2.0-beta.1
- First beta.
- Location per person: area, home, arriving, leaving or away – with a probability in % (`probability`,
  `home_probability`, `evidence`) and a `…_at_home_probability` sensor; the weight of each tracker is learned from
  facts over time.
- Patterns: guests in the house (named visitors, rooms nobody of the household is in, inside cameras, guest Wi-Fi,
  activity while away, guest mode), strangers outside, house and area occupancy.
- Frigate: person counts per camera and zone; with MQTT faces and licence plates with score
  (`events` and `tracked_object_update`), own car or face outside → arriving, zones named like areas, faces known to
  Frigate as named guests, loitering time of strangers.
- Auto patterns as suggestions: noisy sensors, device belongs to a person, stationary devices.
- Entities become `unavailable` when an evaluation fails or the integration is unloaded – no stale values.
