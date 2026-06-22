"""Server-side speech synthesis — real Malagasy voice with graceful fallback.

Two local engines, no paid cloud:
  * **MMS-TTS** (facebook/mms-tts-mlg) — Meta's genuine Malagasy neural voice,
    runs on CPU (needs torch+transformers; install via `npm run setup:voice`).
  * **espeak-ng** — tiny offline fallback. No Malagasy voice, so it uses
    Indonesian/Malay (`id`/`ms`) — same Austronesian family, a phonetic match.

The browser then runs the returned WAV through a Web Audio amplifier (EQ/reverb…).
"""
from __future__ import annotations

import io
import shutil
import subprocess
import wave as wave_mod

ESPEAK = shutil.which("espeak-ng") or shutil.which("espeak")
MMS_MODEL = "facebook/mms-tts-mlg"

# Voice menu shown in the UI. "mlg" = real Malagasy (MMS); the rest are espeak.
VOICES = [
    {"id": "mlg", "label": "Malagasy (MMS-TTS) — tena malagasy"},
    {"id": "id", "label": "Indoneziana — lehilahy"},
    {"id": "id+m3", "label": "Indoneziana — feo malefaka"},
    {"id": "id+f3", "label": "Indoneziana — vehivavy"},
    {"id": "ms", "label": "Malay — lehilahy"},
    {"id": "ms+f2", "label": "Malay — vehivavy"},
    {"id": "sw", "label": "Swahili"},
    {"id": "es", "label": "Espaniola"},
]
ALLOWED_ESPEAK = {"id", "ms", "sw", "es"}
DEFAULT_VOICE = "mlg"

_mms = None  # cached (model, tokenizer, torch)


# --- availability ----------------------------------------------------------
def espeak_available() -> bool:
    return ESPEAK is not None


def mms_available() -> bool:
    try:
        import torch  # noqa: F401
        import transformers  # noqa: F401

        return True
    except Exception:
        return False


def available() -> bool:
    return espeak_available() or mms_available()


# --- WAV helper ------------------------------------------------------------
def _floats_to_wav(samples, sample_rate: int) -> bytes:
    import numpy as np

    pcm = (np.clip(np.asarray(samples, dtype="float32"), -1.0, 1.0) * 32767).astype("<i2")
    buf = io.BytesIO()
    with wave_mod.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(int(sample_rate))
        w.writeframes(pcm.tobytes())
    return buf.getvalue()


# --- engines ---------------------------------------------------------------
def _load_mms():
    global _mms
    if _mms is None:
        import torch
        from transformers import AutoTokenizer, VitsModel

        model = VitsModel.from_pretrained(MMS_MODEL)
        model.eval()
        tok = AutoTokenizer.from_pretrained(MMS_MODEL)
        _mms = (model, tok, torch)
    return _mms


def synth_mms(text: str) -> bytes:
    model, tok, torch = _load_mms()
    inputs = tok(text[:4000], return_tensors="pt")
    with torch.no_grad():
        waveform = model(**inputs).waveform[0].cpu().numpy()
    return _floats_to_wav(waveform, model.config.sampling_rate)


def synth_espeak(text: str, voice="id", rate=150, pitch=50, amplitude=100, gap=0) -> bytes:
    if not ESPEAK:
        raise RuntimeError("espeak-ng is not installed")
    base = (voice or "").split("+")[0]
    v = voice if base in ALLOWED_ESPEAK else "id"
    rate = max(80, min(400, int(rate)))
    pitch = max(0, min(99, int(pitch)))
    amplitude = max(0, min(200, int(amplitude)))
    gap = max(0, min(50, int(gap)))
    cmd = [ESPEAK, "-v", v, "-s", str(rate), "-p", str(pitch), "-a", str(amplitude), "-g", str(gap), "--stdout", text[:4000]]
    proc = subprocess.run(cmd, capture_output=True, timeout=30)
    if proc.returncode != 0 or not proc.stdout:
        raise RuntimeError(proc.stderr.decode("utf-8", "ignore")[:200] or "espeak-ng failed")
    return proc.stdout


def synthesize(text: str, voice="mlg", rate=150, pitch=50, amplitude=100, gap=0) -> bytes:
    """Dispatch to MMS for Malagasy, else espeak. Falls back if a voice is unavailable."""
    text = (text or "").strip()
    if not text:
        raise RuntimeError("empty text")

    if (voice or "").startswith("mlg"):
        if mms_available():
            return synth_mms(text)
        # MMS not installed yet → use the espeak approximation instead.
        return synth_espeak(text, "id", rate, pitch, amplitude, gap)
    return synth_espeak(text, voice, rate, pitch, amplitude, gap)
