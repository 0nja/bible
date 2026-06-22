#!/usr/bin/env bash
# Optional: install the real Malagasy neural voice (MMS-TTS) — CPU PyTorch.
# Heavier than the base install (~1 GB on disk). The app works without it
# (espeak fallback); this just makes the voice a genuine Malagasy voice.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
PY="$ROOT/.venv/bin/python"

echo "============================================================"
echo " Installing real Malagasy voice (MMS-TTS, CPU)"
echo "============================================================"

echo ""
echo "==> [1/2] CPU PyTorch + transformers"
"$PY" -m pip install "torch>=2.2" --index-url https://download.pytorch.org/whl/cpu
"$PY" -m pip install "transformers>=4.40,<5.0"

echo ""
echo "==> [2/2] Pre-downloading facebook/mms-tts-mlg (~150 MB)"
"$PY" -m ml.download_tts

echo ""
echo "Done. Restart the app with:  npm run all"
