# Changelog

## 0.2.0
- Probability in % per person (`probability`, `home_probability`, `evidence`) and a `…_at_home_probability`
  sensor; likelihood ratio per source, learned from facts over time.
- Frigate: `tracked_object_update` (faces and licence plates with score), cars with own plate → arriving, zones named
  like areas, zone counters without area, faces known to Frigate as named guests, loitering time of strangers.
- Entry after arriving keeps "home" for 10 minutes; children seen by face stay home with a fading probability.

## 0.1.0
- First version: location per person (area · home · arriving · leaving · away), guests, strangers, house and area
  occupancy, guest mode, learned suggestions (noisy sensors, device belongs to person, stationary devices).
- Entities become `unavailable` when an evaluation fails or the integration is unloaded.
