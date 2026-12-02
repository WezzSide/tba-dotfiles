#!/usr/bin/env bash
set -euo pipefail
TBA_PACKAGE_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
exec python3 "$TBA_PACKAGE_DIR/scripts/tba_desktop.py" install "$@"
