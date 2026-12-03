#!/usr/bin/env bash
# Arranque rápido en macOS / Linux
set -euo pipefail
cd "$(dirname "$0")/.."
python3 -m app.main
