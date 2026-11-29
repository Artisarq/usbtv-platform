#!/usr/bin/env bash
# Empaqueta el repositorio en releases/usbtv-platform-<VERSION>.zip con su SHA-256.
set -euo pipefail
cd "$(dirname "$0")/.."
V=$(cat VERSION); OUT=releases/usbtv-platform-$V.zip
mkdir -p releases; rm -f "$OUT" "$OUT.sha256"
python3 compatibility/engine.py init >/dev/null && python3 compatibility/engine.py export compatibility/compat.json >/dev/null
find . -name __pycache__ -type d -prune -exec rm -rf {} +
N=$(basename "$PWD"); ( cd .. && zip -qr "$N/$OUT" "$N" -x "$N/build/*" "$N/.git/*" "$N/releases/*.zip" "$N/releases/*.sha256" '*.db' '*/__pycache__/*' '*/node_modules/*' )
sha256sum "$OUT" | tee "$OUT.sha256"
