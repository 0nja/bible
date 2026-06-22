"""Semantic search + verse/book lookup helpers."""
from __future__ import annotations

from typing import Optional

import numpy as np

from ml.text_utils import normalize

from ..runtime import Runtime


def semantic_search(
    rt: Runtime,
    query: str,
    top_k: int = 8,
    exclude_ids: Optional[set[int]] = None,
) -> list[dict]:
    """Return the verses most related in meaning to *query* (cosine similarity)."""
    if not rt.search_ready or not query.strip():
        return []

    q = rt.embedding.embed_text(query)
    if not np.any(q):
        return []

    scores = rt.matrix @ q  # rows are L2-normalized -> dot == cosine
    exclude = exclude_ids or set()

    # Grab a few extra so exclusions don't shrink the result below top_k.
    k = min(len(scores), top_k + len(exclude) + 5)
    cand = np.argpartition(-scores, k - 1)[:k]
    cand = cand[np.argsort(-scores[cand])]

    results: list[dict] = []
    for i in cand:
        meta = rt.verse_meta[int(i)]
        if meta["id"] in exclude:
            continue
        results.append({**meta, "score": round(float(scores[int(i)]), 4)})
        if len(results) >= top_k:
            break
    return results


def lookup_verse(rt: Runtime, slug: str, chapter: int, verse: int) -> Optional[dict]:
    return rt.verse_lookup.get((slug, chapter, verse))


def lookup_passage(
    rt: Runtime, slug: str, chapter: int, v_start: int, v_end: int
) -> list[dict]:
    """Return every verse from v_start to v_end (inclusive) that exists."""
    if v_end < v_start:
        v_start, v_end = v_end, v_start
    out: list[dict] = []
    for v in range(v_start, v_end + 1):
        found = rt.verse_lookup.get((slug, chapter, v))
        if found:
            out.append(dict(found))
    return out


def match_book(rt: Runtime, text: str) -> Optional[str]:
    """Best-effort resolution of a free-text book name to its slug."""
    if not rt.books:
        return None
    t = normalize(text).replace("-", " ").strip()
    if not t:
        return None

    best_slug: Optional[str] = None
    best_len = -1
    for b in rt.books:
        candidates = (
            normalize(b["name"]).replace("-", " "),
            b["slug"].replace("-", " "),
        )
        for cand in candidates:
            if t == cand:
                return b["slug"]
            if cand in t or t in cand:
                if len(cand) > best_len:
                    best_slug, best_len = b["slug"], len(cand)
    return best_slug
