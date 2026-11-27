"""Version and changelog belong together."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_manifest_version_is_top_of_changelog():
    version = json.loads((ROOT / "custom_components/advanced_presence/manifest.json").read_text())["version"]
    first = next(line for line in (ROOT / "CHANGELOG.md").read_text().splitlines() if line.startswith("## "))
    assert first == f"## {version}"
