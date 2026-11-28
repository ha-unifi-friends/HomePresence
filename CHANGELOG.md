# Changelog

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
