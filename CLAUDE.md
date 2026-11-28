# HomePresence – notes for Claude sessions

Home Assistant custom integration (HACS / Marketplace), domain `homepresence`, entities `*.homepresence_*`.
Who is where (area · home · arriving · leaving · away, with a probability in %), guests, strangers, house and area
occupancy. Concept and rules: `docs/CONCEPT.md` (German). User-facing text: `README.md`.

## Layout
- `custom_components/homepresence/core/` – the logic, **pure Python, never imports Home Assistant**.
  `engine.py` (one evaluation), `persons.py` (where is who + probability), `probability.py` (likelihood ratios),
  `areas.py`, `patterns.py` (guests, strangers, house), `learning.py` (auto patterns), `hints.py` (set-up hints),
  `frigate.py` (MQTT objects), `classify.py` (entity → signal kind, HA standards only), `model.py`.
- `custom_components/homepresence/*.py` – the HA glue: `discovery.py` (registries/states → core), `coordinator.py`,
  entities, `config_flow.py`, `repairs.py`, `diagnostics.py`.
- `tests/core/` – scenario tests of the core; `tests/integration/` – tests in a test Home Assistant.

## Rules
- Every behaviour change comes with a test. Run before every commit:
  `ruff check . && ruff format --check . && pytest -q` (set-up: `pip install -r requirements_test.txt`).
- Nothing house-specific in code: no names, rooms or entity ids of a real installation. Signals are recognised only
  by HA standards (domain, device_class, source_type, platform).
- Counts are lower bounds ("at least N"); a person without sources is *unknown*, never *away*.
- If an evaluation fails, raise `UpdateFailed` – entities must become `unavailable`, never keep a stale value.
- Privacy: never write IRKs, tokens, GPS coordinates, face names or licence plates into code, tests, logs, commits
  or diagnostics. Data read from a real Home Assistant (e.g. via an MCP server) stays out of the repository.
- The integration never arms or disarms an alarm and never unlocks anything.
- Translations: `strings.json` = `translations/en.json`; keep `translations/de.json` complete.
- Commit messages and release notes in English; talk to the owner in German (Swiss: "ss", no "ß").

## Releases (beta channel like Family Quest, via GitHub pre-releases)
- `python3 tools/release.py 0.3.0-beta.N "note" ["note" …]` – checks tests, writes the version into `manifest.json`,
  puts the notes on top of `CHANGELOG.md`, commits on main and pushes. Also bump `version` in `pyproject.toml`
  (PEP 440, e.g. `0.3.0b6`).
- The workflow `.github/workflows/release.yaml` sees the new manifest version on main, sets the tag `v<version>` and
  creates the GitHub release (pre-release when the version contains "-"). No tag needs to be pushed.
- A version without "-" (e.g. `0.3.0`) is a stable release.
- `tests/test_release.py` checks that the manifest version is the top changelog entry.
