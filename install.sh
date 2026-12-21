#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
command -v python3 >/dev/null || { echo "Python 3.10+ required. See docs/20-smart-installer.md"; exit 1; }
exec python3 scripts/manage.py install "$@"
