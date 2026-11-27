"""Publish a beta or a stable version of Advanced Presence through HACS.

HACS installs exactly one integration per repository, so – unlike the Family Quest apps – the beta cannot live next
to the stable version in its own folder. Instead every version is a git tag with a GitHub release:

    python3 tools/release.py 0.2.0-beta.2 "What is new" ["more" …]   → pre-release (beta)
    python3 tools/release.py 0.2.0 "What is new" ["more" …]          → stable release

The script writes the version into manifest.json, puts the notes on top of CHANGELOG.md, commits on main, tags
`v<version>` and pushes both. The workflow .github/workflows/release.yaml then creates the GitHub release – marked as
pre-release when the version contains a "-" (beta, rc …).

In HACS a beta is offered only with *Show beta versions* switched on for Advanced Presence (⋮ → Redownload /
Settings). Stable users stay on the last stable release.

Add --no-push to prepare commit and tag without pushing. The work tree must be clean and the tests green.
Release notes are written in English (they appear in HACS and on GitHub).
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "custom_components" / "advanced_presence" / "manifest.json"
CHANGELOG = ROOT / "CHANGELOG.md"
VERSION = re.compile(r"^\d+\.\d+\.\d+(-(beta|rc)\.\d+)?$")


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, check=True, capture_output=True, text=True).stdout.strip()


def main(argv: list[str]) -> None:
    push = "--no-push" not in argv
    args = [a for a in argv if a != "--no-push"]
    if len(args) < 2 or not VERSION.match(args[0]):
        sys.exit(__doc__)
    version, notes = args[0], args[1:]
    if git("status", "--porcelain"):
        sys.exit("work tree not clean – commit first")
    if git("rev-parse", "--abbrev-ref", "HEAD") != "main":
        sys.exit("releases are made from main")
    if f"v{version}" in git("tag", "--list").split():
        sys.exit(f"tag v{version} exists already")
    if subprocess.run([sys.executable, "-m", "pytest", "-q"], cwd=ROOT).returncode:
        sys.exit("tests failed – no release")

    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    manifest["version"] = version
    MANIFEST.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    log = CHANGELOG.read_text(encoding="utf-8")
    head, _, rest = log.partition("\n## ")
    entry = f"## {version}\n" + "".join(f"- {n}\n" for n in notes)
    new = f"{head.rstrip()}\n\n{entry}" + (f"\n## {rest}" if rest else "")
    CHANGELOG.write_text(new, encoding="utf-8")

    kind = "beta" if "-" in version else "stable"
    git("add", str(MANIFEST), str(CHANGELOG))
    git("commit", "-m", f"Advanced Presence {version} ({kind})")
    git("tag", "-a", f"v{version}", "-m", f"Advanced Presence {version}")
    if push:
        git("push", "origin", "main")
        git("push", "origin", f"v{version}")
        print(f"pushed main and v{version} – the release workflow creates the GitHub {kind} release")
    else:
        print(f"prepared v{version} – push with: git push origin main v{version}")


if __name__ == "__main__":
    main(sys.argv[1:])
