#!/usr/bin/env bash
# Bundle Lit into the floor plan card – only needed to update Lit, not to use or change the card.
# The card stays one plain ES module without a build step; Lit sits between the two marker lines.
#   tools/vendor_lit.sh [lit version]      (needs node/npx; downloads lit and esbuild into a temp dir)
set -euo pipefail
VERSION="${1:-3.3.3}"
CARD="$(cd "$(dirname "$0")/.." && pwd)/custom_components/homepresence/frontend/homepresence-floor-card.js"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
cd "$TMP"
npm init -y >/dev/null
npm install --silent "lit@$VERSION" esbuild@0.25 >/dev/null
echo 'export { LitElement, html, css, svg, nothing } from "lit";' > entry.js
npx esbuild entry.js --bundle --minify --format=iife --global-name=__hpLit --legal-comments=none --outfile=lit.js
python3 - "$CARD" "$VERSION" lit.js <<'PY'
import pathlib, re, sys
card, version, lit = pathlib.Path(sys.argv[1]), sys.argv[2], pathlib.Path(sys.argv[3]).read_text().strip()
start = f"// --- lit {version} (Copyright Google LLC, BSD-3-Clause) – vendored by tools/vendor_lit.sh, do not edit ---"
block = f"{start}\n{lit}\n// --- end lit ---"
text = card.read_text()
text, n = re.subn(r"// --- lit .*?// --- end lit ---", lambda _m: block, text, count=1, flags=re.S)
if n != 1:
    sys.exit("markers not found")
card.write_text(text)
PY
echo "Lit $VERSION bundled into $CARD"
