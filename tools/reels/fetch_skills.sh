#!/usr/bin/env bash
# Fetch the four third-party animation skills at the commits that were reviewed on 2026-12-19.
# Never run their install hooks; nothing here touches a personal machine: run it in CI or a cloud sandbox.
set -euo pipefail
cd "$(dirname "$0")/../.."
mkdir -p third_party
pin() {  # name repo commit
  local dir="third_party/$1"
  if [ ! -d "$dir/.git" ]; then git clone -q "https://github.com/$2" "$dir"; fi
  git -C "$dir" fetch -q origin "$3" 2>/dev/null || true
  git -C "$dir" -c advice.detachedHead=false checkout -q "$3"
  echo "$1 @ $(git -C "$dir" rev-parse --short HEAD)"
}
pin papercraft       xikhar/papercraft          0419b9c66057f4aa0a2a6e32846393755433b123
pin pixelcore        xikhar/pixelcore           8c77ab403d5a7bcc9e23e34b65d0e24f82d043ac
pin cpp-3d-styles    petergpt/cpp-3d-styles     839fc738a85513fc7bd14fb36076029e3d6ac89f
pin explainer-video  doorlessai/explainer-video 47369c4ae24036b039a5edf14ee260b03a516355
# Papercraft loads three.js from a CDN: vendor the same pinned version from npm instead.
if [ ! -f third_party/vendor/three.module.js ]; then
  mkdir -p third_party/vendor && (cd third_party/vendor && npm pack -q three@0.187.0 >/dev/null && tar xzf three-0.187.0.tgz && cp package/build/three.module.js package/build/three.core.js . && rm -rf package three-0.187.0.tgz)
fi
# Explainer kit: its two runtime deps only, no install scripts.
(cd third_party/explainer-video && npm install --ignore-scripts --no-audit --no-fund >/dev/null)
