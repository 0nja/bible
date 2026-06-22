"""Loads the trained AI artifacts once and shares them across requests.

The runtime degrades gracefully: if some artifacts are missing (e.g. the user
hasn't run `npm run setup` yet), the related features report "not ready" instead
of crashing the server. `/api/health` exposes exactly what is available.
"""
from __future__ import annotations

import json
from typing import Optional

import numpy as np

from ml import config


class Runtime:
    def __init__(self) -> None:
        self.embedding = None              # ml.embedding.EmbeddingModel
        self.matrix: Optional[np.ndarray] = None
        self.verse_meta: Optional[list[dict]] = None
        self.verse_lookup: dict[tuple, dict] = {}
        self.books: Optional[list[dict]] = None
        self.intent_clf = None
        self.intent_labels: Optional[list[str]] = None
        self.intent_accuracy: Optional[float] = None
        self.errors: list[str] = []
        self._loaded = False

    # --- status ------------------------------------------------------------
    @property
    def data_ready(self) -> bool:
        return self.books is not None

    @property
    def search_ready(self) -> bool:
        return self.embedding is not None and self.matrix is not None and self.verse_meta is not None

    @property
    def intent_ready(self) -> bool:
        return self.embedding is not None and self.intent_clf is not None

    @property
    def models_ready(self) -> bool:
        return self.search_ready and self.intent_ready

    def status(self) -> dict:
        return {
            "data_ready": self.data_ready,
            "search_ready": self.search_ready,
            "intent_ready": self.intent_ready,
            "models_ready": self.models_ready,
            "verses": 0 if self.verse_meta is None else len(self.verse_meta),
            "books": 0 if self.books is None else len(self.books),
            "errors": self.errors,
        }

    # --- loading -----------------------------------------------------------
    def load(self) -> "Runtime":
        self.errors = []

        # Books metadata (available right after prepare_data).
        if config.BOOKS_JSON.exists():
            self.books = json.loads(config.BOOKS_JSON.read_text(encoding="utf-8"))
        else:
            self.errors.append("books.json missing — run the data step")

        # Embedding model (tokenizer + Word2Vec).
        if config.TOKENIZER_JSON.exists() and config.WORD2VEC_MODEL.exists():
            try:
                from ml.embedding import EmbeddingModel

                self.embedding = EmbeddingModel.load()
            except Exception as exc:  # pragma: no cover - defensive
                self.errors.append(f"embedding load failed: {exc}")
        else:
            self.errors.append("tokenizer/word2vec missing — run the training steps")

        # Verse index (matrix + aligned metadata).
        if config.VERSE_VECTORS_NPY.exists() and config.VERSE_META_JSON.exists():
            try:
                self.matrix = np.load(config.VERSE_VECTORS_NPY)
                self.verse_meta = json.loads(
                    config.VERSE_META_JSON.read_text(encoding="utf-8")
                )
                self.verse_lookup = {
                    (m["slug"], m["chapter"], m["verse"]): m for m in self.verse_meta
                }
            except Exception as exc:  # pragma: no cover - defensive
                self.errors.append(f"verse index load failed: {exc}")
        else:
            self.errors.append("verse index missing — run the build_index step")

        # Intent classifier.
        if config.INTENT_MODEL.exists():
            try:
                import joblib

                bundle = joblib.load(config.INTENT_MODEL)
                self.intent_clf = bundle["clf"]
                self.intent_labels = bundle["labels"]
                self.intent_accuracy = bundle.get("cv_accuracy")
            except Exception as exc:  # pragma: no cover - defensive
                self.errors.append(f"intent model load failed: {exc}")
        else:
            self.errors.append("intent model missing — run the train_intent step")

        self._loaded = True
        return self


_runtime: Optional[Runtime] = None


def get_runtime() -> Runtime:
    global _runtime
    if _runtime is None:
        _runtime = Runtime().load()
    return _runtime


def reload_runtime() -> Runtime:
    """Re-read artifacts from disk (handy after re-training without restart)."""
    global _runtime
    _runtime = Runtime().load()
    return _runtime
