"""Pre-download the real Malagasy neural voice (MMS-TTS) so the first /api/tts
request is instant. Needs torch + transformers (see scripts/install_voice.sh).

    python -m ml.download_tts
"""
from __future__ import annotations


def main() -> None:
    from transformers import AutoTokenizer, VitsModel

    print("Downloading facebook/mms-tts-mlg (real Malagasy voice, ~150 MB)…")
    VitsModel.from_pretrained("facebook/mms-tts-mlg")
    AutoTokenizer.from_pretrained("facebook/mms-tts-mlg")
    print("Done — the Malagasy voice is ready. Restart with: npm run all")


if __name__ == "__main__":
    main()
