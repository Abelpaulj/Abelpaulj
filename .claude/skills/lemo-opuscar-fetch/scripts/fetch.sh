#!/usr/bin/env sh
# Fetch Lemo-Opuscar at a pinned, reviewed commit (sparse) for use in a CI render job.
# Usage: fetch.sh <dest-dir> [style-slug ...]
# Never commit the fetched folder: its docs are CC BY-NC 4.0 (see SKILL.md).
set -eu
REPO=https://github.com/lemomo-ai/lemo-opuscar.git
PIN=${LEMO_OPUSCAR_PIN:-439b98a}   # reviewed 2026-11-30; move only after reviewing the diff
DEST=${1:?usage: fetch.sh <dest-dir> [style-slug ...]}; shift || true
if [ ! -d "$DEST/.git" ]; then
  git clone --quiet --filter=blob:none --no-checkout "$REPO" "$DEST"
fi
cd "$DEST"
git sparse-checkout init --no-cone
PATTERNS="/*.md
/core/
/tools/
/package.json
/package-lock.json
/requirements*.txt
/LICENSE
/LICENSES/
/REUSE.toml
/plugin/
/styles/README.md"
for s in "$@"; do PATTERNS="$PATTERNS
/styles/$s/STYLE.md
/styles/$s/demo/"; done
printf '%s\n' "$PATTERNS" | git sparse-checkout set --no-cone --stdin
git fetch --quiet --depth 1 origin "$PIN" 2>/dev/null || git fetch --quiet origin
git checkout --quiet "$PIN"
# Stop the library's own setup.sh from pulling the latest main over our pin.
git config lemo.managed false
echo "lemo-opuscar at $(git rev-parse --short HEAD) in $DEST"
