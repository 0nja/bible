"""EmbeddingModel — the bridge between the BPE tokenizer and Word2Vec.

A piece of text is turned into a single L2-normalized vector by:
    text --(normalize)--> subword tokens --(Word2Vec)--> mean vector --> /||v||

Because both the verse index and any user query go through the *same* subword
tokenizer, Malagasy morphology (prefixes/suffixes like `man-`, `mi-`, `-ana`)
is shared across known and unseen words. Cosine similarity then measures meaning.
"""
from __future__ import annotations

import numpy as np

from . import config
from .text_utils import normalize


class EmbeddingModel:
    def __init__(self, tokenizer, kv):
        self.tokenizer = tokenizer
        self.kv = kv  # gensim KeyedVectors (word vectors only)
        self.dim = int(kv.vector_size)

    @classmethod
    def load(cls, tokenizer_path=None, kv_path=None) -> "EmbeddingModel":
        # Heavy deps imported lazily so `import ml.embedding` stays cheap.
        from gensim.models import KeyedVectors
        from tokenizers import Tokenizer

        tok = Tokenizer.from_file(str(tokenizer_path or config.TOKENIZER_JSON))
        kv = KeyedVectors.load(str(kv_path or config.WORD2VEC_MODEL), mmap="r")
        return cls(tok, kv)

    def tokenize(self, text: str) -> list[str]:
        return self.tokenizer.encode(normalize(text)).tokens

    def embed_tokens(self, tokens: list[str]) -> np.ndarray:
        kv = self.kv
        vecs = [kv[t] for t in tokens if t in kv]
        if not vecs:
            return np.zeros(self.dim, dtype=np.float32)
        v = np.mean(vecs, axis=0).astype(np.float32)
        norm = float(np.linalg.norm(v))
        return v / norm if norm > 0.0 else v

    def embed_text(self, text: str) -> np.ndarray:
        """Return one L2-normalized vector for a verse or query."""
        return self.embed_tokens(self.tokenize(text))

    def embed_many(self, texts: list[str]) -> np.ndarray:
        """Stack embeddings for many texts into a (N, dim) float32 matrix."""
        if not texts:
            return np.zeros((0, self.dim), dtype=np.float32)
        return np.vstack([self.embed_text(t) for t in texts]).astype(np.float32)
