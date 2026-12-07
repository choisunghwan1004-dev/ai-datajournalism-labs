#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
[ -f data/Korea_Japan_Integrated_V1.2.sqlite ] || { echo 'Extract the full P2 ZIP (database required).'; exit 1; }
if [ ! -x .venv-web/bin/python ]; then
  "${PYTHON_BIN:-python3}" -m venv .venv-web
fi
PY=.venv-web/bin/python
if ! "$PY" -c 'import numpy,pandas,scipy,sklearn' >/dev/null 2>&1; then
  "$PY" -m pip install -r requirements-stat.txt
fi
exec "$PY" -u web_start.py "$@"
