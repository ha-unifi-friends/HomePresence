# Dashboard: "Who is where – and why"

A **Markdown card** – no extra card to install. *Dashboard → Edit → Add card → Markdown → Show code editor*, paste:

```yaml
type: markdown
title: HomePresence
content: |
  ### People
  {%- for s in states.sensor
       | selectattr('entity_id', 'search', '^sensor\.homepresence_')
       | selectattr('attributes.status', 'defined') %}
  **{{ s.name | replace('HomePresence ', '') }}** – {{ s.state }}
  {%- if s.attributes.probability is not none %} · {{ s.attributes.probability }} %{% endif %}
  <br><small>{{ s.attributes.reason }}</small>
  {%- endfor %}

  ### Occupied areas
  {%- for s in states.binary_sensor
       | selectattr('entity_id', 'search', '^binary_sensor\.homepresence_')
       | selectattr('attributes.area_id', 'defined')
       | selectattr('state', 'eq', 'on') %}
  **{{ s.name | replace('HomePresence ', '') | replace(' occupied', '') | replace(' belegt', '') }}**
  {%- if s.attributes.people %} – {{ s.attributes.people | join(', ') }}{% endif %}
  <br><small>{{ s.attributes.reason }}</small>
  {%- else %}
  nobody anywhere
  {%- endfor %}

  ### House
  {%- set g = states.sensor.homepresence_guests %}
  {%- set f = states.sensor.homepresence_strangers %}
  {%- set h = states.binary_sensor.homepresence_house_occupied %}
  House: **{{ h.state }}** <small>{{ h.attributes.reason }}</small><br>
  Guests: **{{ g.state }}**{% if g.attributes.possible %} (possibly {{ g.attributes.possible }} more){% endif %}
  <small>{{ g.attributes.reason }}</small><br>
  Strangers nearby: **{{ f.state }}** <small>{{ f.attributes.reason }}</small>
```

If your entity ids differ (renamed entities), adjust the three `states.…homepresence_…` lines at the end.

## More detail

- **Attributes:** every HomePresence entity has `reason` (one sentence). Persons also have `evidence` (each source
  with its weight and age), areas `details` and `until` (when a motion hold ends).
- **Logbook:** every change is written with its reason, e.g. *"Garten occupied – motion 1 min ago: … – holds in 4 min"*
  or *"SS: arriving (75 %) – GPS home, not inside yet"*. Open an entity → *Logbook*, or *Logbook* in the sidebar.
- **Explain:** *Developer tools → Actions → HomePresence: Explain*, pick an entity, *Perform action*. The response
  shows the whole derivation: every source with its age and weight, the rule that applied, the rooms of the last hour.
