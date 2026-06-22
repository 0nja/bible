#!/usr/bin/env bash
# One-shot setup: install Python deps (in a venv), train the AI pipeline, install the frontend.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

VENV="$ROOT/.venv"
PY="$VENV/bin/python"

echo "============================================================"
echo " Mpanampy Mpitandrina AI — setup"
echo "============================================================"

echo ""
echo "==> [1/4] Installing root tooling (concurrently, for 'npm run all')"
npm install

echo ""
echo "==> [2/4] Creating Python virtualenv (.venv) + installing deps"
if [ ! -d "$VENV" ]; then
  python3 -m venv "$VENV" || {
    echo ""
    echo "!! Could not create the virtualenv."
    echo "!! On Debian/Ubuntu run:  sudo apt install python3-venv python3-full"
    echo "!! then re-run:           npm run setup"
    exit 1
  }
fi
"$PY" -m pip install --upgrade pip
"$PY" -m pip install -r requirements.txt

echo ""
echo "==> [3/4] Training the AI pipeline (python -m ml.run_all)"
"$PY" -m ml.run_all

echo ""
echo "==> [4/4] Installing frontend dependencies (npm install)"
npm --prefix frontend install

echo ""
echo "============================================================"
echo " Setup complete.  Start everything with:  npm run all"
echo "   backend  -> http://localhost:8000  (docs at /docs)"
echo "   frontend -> http://localhost:5173"
echo "============================================================"
