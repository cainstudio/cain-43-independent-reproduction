#!/bin/sh
# QUICK INTEGRITY CHECK (target: 30 s). Offline, Python 3.10+ standard library only.
# Integrity only: NOT a reproduction, NOT a scientific replication. See RESEARCHER_START_HERE.md.
cd "$(dirname "$0")" || exit 2
PY="${PYTHON:-python3}"
command -v "$PY" >/dev/null 2>&1 || { echo "FAIL: $PY not found (need Python 3.10+)"; exit 2; }
exec "$PY" -I tools/verify_quick.py "$@"
