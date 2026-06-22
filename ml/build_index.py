"""Step 4 — Precompute one vector per verse: the semantic search index.

Stacks every verse's L2-normalized embedding into a single float32 matrix so that
search at request time is a single matrix-vector product (cosine similarity).
"""
from __future__ import annotations

import json

import numpy as np

from . import config
from .embedding import EmbeddingModel


def build():
    if not config.VERSES_JSON.exists():
        raise FileNotFoundError(
            f"{config.VERSES_JSON} not found — run prepare_data first."
        )

    config.ensure_dirs()
    model = EmbeddingModel.load()
    verses = json.loads(config.VERSES_JSON.read_text(encoding="utf-8"))

    matrix = model.embed_many([v["text"] for v in verses])
    np.save(config.VERSE_VECTORS_NPY, matrix)

    meta_keys = ("id", "slug", "book", "testament", "chapter", "verse", "ref", "text")
    meta = [{k: v[k] for k in meta_keys} for v in verses]
    config.VERSE_META_JSON.write_text(
        json.dumps(meta, ensure_ascii=False), encoding="utf-8"
    )
    return matrix.shape


def main() -> None:
    shape = build()
    print(f"   verse matrix: {shape[0]} verses x {shape[1]} dims")
    print(f"   -> {config.VERSE_VECTORS_NPY}")
    print(f"   -> {config.VERSE_META_JSON}")


if __name__ == "__main__":
    main()
