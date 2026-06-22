"""FastAPI server for Mpanampy Mpitandrina AI.

Run from the project root:
    uvicorn backend.app.main:app --reload --port 8000
Interactive docs: http://localhost:8000/docs
"""
from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware

from ml import config

from .runtime import get_runtime, reload_runtime
from .schemas import GenerateRequest, IntentRequest, SearchRequest, TTSRequest
from .services import conversation, speech, system
from .services.intent import classify_intent
from .services.search import lookup_verse, semantic_search
from .services.sermon import generate

NOT_READY_MSG = (
    "Tsy mbola voaofana ny modely. Mampandehana `npm run setup` (na `npm run train`) "
    "aloha. / Models are not trained yet — run `npm run setup` first."
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Warm the artifacts at startup (never fatal if missing).
    try:
        get_runtime()
    except Exception:  # pragma: no cover - defensive
        pass
    yield


app = FastAPI(
    title="Mpanampy Mpitandrina AI",
    description="Pastoral Assistant AI for the Malagasy Bible — semantic search, "
    "intent classification and toriteny generation, with no external LLM.",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


def _require(flag: bool) -> None:
    if not flag:
        raise HTTPException(status_code=503, detail=NOT_READY_MSG)


@app.get("/")
def root():
    return {
        "name": "Mpanampy Mpitandrina AI",
        "docs": "/docs",
        "endpoints": ["/api/health", "/api/books", "/api/verse/{slug}/{chapter}/{verse}",
                      "/api/search", "/api/intent", "/api/generate"],
    }


@app.get("/api/health")
def health():
    rt = get_runtime()
    return {
        "status": "ok",
        **rt.status(),
        "intents": config.INTENTS,
        "tts_available": speech.available(),
        "tts_mms": speech.mms_available(),
        "tts_voices": speech.VOICES,
    }


@app.post("/api/tts")
def api_tts(req: TTSRequest):
    if not speech.available():
        raise HTTPException(
            status_code=503,
            detail="Tsy voapetraka ny espeak-ng. Alefaso: sudo apt install espeak-ng",
        )
    try:
        wav = speech.synthesize(req.text, req.voice, req.rate, req.pitch, req.amplitude, req.gap)
    except Exception as exc:  # pragma: no cover - defensive
        raise HTTPException(status_code=500, detail=f"tts error: {exc}")
    return Response(content=wav, media_type="audio/wav")


@app.get("/api/system")
def system_metrics():
    """Live CPU/RAM/GPU + dataset/model stats for the home-screen monitor."""
    rt = get_runtime()
    kv_len = len(rt.embedding.kv) if rt.embedding else 0
    components = [rt.data_ready, rt.embedding is not None, rt.matrix is not None, rt.intent_clf is not None]
    learning = round(sum(1 for c in components if c) / len(components) * 100)
    return {
        "device": "CPU",  # inference runs on CPU (no CUDA) — GPU shown for info only
        "system": system.stats(),
        "dataset": {
            "verses": len(rt.verse_meta) if rt.verse_meta else 0,
            "books": len(rt.books) if rt.books else 0,
        },
        "model": {
            "subword_vocab": kv_len,
            "vector_dims": rt.embedding.dim if rt.embedding else 0,
            "intents": rt.intent_labels or config.INTENTS,
            "intent_accuracy": rt.intent_accuracy,  # 0..1 or None (retrain to populate)
            "tts_mms": speech.mms_available(),
        },
        "learning_percent": learning,
        "models_ready": rt.models_ready,
    }


@app.post("/api/admin/reload")
def reload_models():
    """Re-read artifacts from disk (after re-training, without restarting)."""
    return reload_runtime().status()


@app.get("/api/books")
def books():
    rt = get_runtime()
    _require(rt.data_ready)
    return {"count": len(rt.books), "books": rt.books}


@app.get("/api/verse/{slug}/{chapter}/{verse}")
def verse(slug: str, chapter: int, verse: int):
    rt = get_runtime()
    _require(rt.search_ready)
    found = lookup_verse(rt, slug, chapter, verse)
    if not found:
        raise HTTPException(status_code=404, detail=f"Verse not found: {slug} {chapter}:{verse}")
    return found


@app.post("/api/search")
def search(req: SearchRequest):
    rt = get_runtime()
    _require(rt.search_ready)
    return {"query": req.query, "results": semantic_search(rt, req.query, top_k=req.top_k)}


@app.post("/api/intent")
def intent(req: IntentRequest):
    rt = get_runtime()
    _require(rt.intent_ready)
    return classify_intent(rt, req.text)


@app.post("/api/generate")
def api_generate(req: GenerateRequest):
    rt = get_runtime()
    _require(rt.models_ready)

    forced = req.intent in config.INTENTS

    # Small talk (greeting, thanks, "who are you"…) -> a conversational reply,
    # not a verse. Skipped when the user explicitly forced a content intent.
    if not forced:
        chat = conversation.reply_for(req.message)
        if chat:
            return {
                "kind": "chat",
                "message": req.message,
                "intent": "resaka",
                "intent_label": "Resaka",
                "reply": chat,
            }

    detection = classify_intent(rt, req.message)
    chosen = req.intent if forced else detection["intent"]

    sermon = generate(rt, req.message, chosen, top_k=req.top_k)
    return {
        "kind": "sermon",
        "message": req.message,
        "intent": sermon["intent"],
        "intent_label": sermon["intent_label"],
        "intent_forced": forced,
        "detection": detection,
        "title": sermon["title"],
        "theme": sermon["theme"],
        "key_verse": sermon["key_verse"],
        "passage": sermon["passage"],
        "verses": sermon["verses"],
        "sections": sermon["sections"],
    }
