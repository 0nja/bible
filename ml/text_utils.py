"""Lightweight Malagasy text utilities shared across the pipeline and backend.

No heavy dependencies here — pure stdlib so it imports instantly.
"""
from __future__ import annotations

import re
import unicodedata

# Smart punctuation found in the source JSON (curly quotes, non-breaking spaces).
_PUNCT_MAP = {
    "’": "'",  # ’ right single quote (very common: an'i, amin'ny)
    "‘": "'",  # ‘
    "“": '"',  # “
    "”": '"',  # ”
    " ": " ",  # non-breaking space
    "–": "-",  # en dash
    "—": "-",  # em dash
}
_PUNCT_RE = re.compile("|".join(map(re.escape, _PUNCT_MAP)))
_WS_RE = re.compile(r"\s+")
_WORD_RE = re.compile(r"[a-zA-Zàâäèéêëîïôöùûü']+", re.UNICODE)


def normalize(text: str) -> str:
    """Normalize a verse/query for tokenization and embedding.

    Lowercases, unifies smart punctuation, NFC-normalizes and collapses spaces.
    The original (display) text is kept untouched in the verse database.
    """
    if not text:
        return ""
    text = unicodedata.normalize("NFC", text)
    text = _PUNCT_RE.sub(lambda m: _PUNCT_MAP[m.group()], text)
    text = text.lower()
    return _WS_RE.sub(" ", text).strip()


def words(text: str) -> list[str]:
    """Crude word tokenizer (used for keyword extraction, not for the model)."""
    return _WORD_RE.findall(normalize(text))


# A practical set of Malagasy function/stop words — kept small and high-signal.
MALAGASY_STOPWORDS: frozenset[str] = frozenset(
    """
    ny sy dia izy izay no ka fa ary hoe ho an amin tamin amin'ny an'i an'ny tao teo
    ao eo eto any aty izany izao izy ireo ireny ity io ilay iny raha satria mba koa
    kosa nefa na sady aho ianao isika izahay izaho ianareo azy anao anareo anay
    aminy taminy aminao taminao taminareo eny rehefa rehetra dia ve angaha tsy
    efa mbola mihitsy ihany indrindra hatramin'ny hatramin avy noho araka toy
    aoka enga anie tcompa amin'izay tamin'izay
    """.split()
)


def keywords(text: str, limit: int = 8) -> list[str]:
    """Content words from a query/verse, de-duplicated, stopwords removed."""
    out: list[str] = []
    seen: set[str] = set()
    for w in words(text):
        if len(w) <= 2 or w in MALAGASY_STOPWORDS or w in seen:
            continue
        seen.add(w)
        out.append(w)
        if len(out) >= limit:
            break
    return out


# --- Bible reference detection --------------------------------------------
# Matches "Jaona 3:16", "1 Korintianina 13:4", "Lioka 15:11-24", "Salamo 23:1-6".
# The book is captured as the 1-3 word-tokens immediately before the numbers
# (an optional leading "1/2/3" for books like "1 Korintianina"), so leading
# request words ("manaova toriteny ... avy amin'ny") are not swallowed.
# Groups: 1 = book text, 2 = chapter, 3 = start verse, 4 = end verse (optional).
_REF_RE = re.compile(
    r"([1-3]\s+)?"
    r"([A-Za-zÀ-ÿ'’\-]+(?:\s+[A-Za-zÀ-ÿ'’\-]+){0,2})"
    r"\s+(\d{1,3})\s*:\s*(\d{1,3})"
    r"(?:\s*[-–—]\s*(\d{1,3}))?",
    re.UNICODE,
)


def find_reference(text: str):
    """Return (book_text, chapter, verse_start, verse_end) for a verse reference.

    Supports single verses ("Jaona 3:16") and ranges ("Lioka 15:11-24").
    For a single verse, verse_end == verse_start. Resolving *book_text* to a
    canonical slug is done by the backend (it owns the book list).
    """
    m = _REF_RE.search(text or "")
    if not m:
        return None
    lead = (m.group(1) or "").strip()
    book = (f"{lead} " if lead else "") + m.group(2).strip(" '’-")
    chapter = int(m.group(3))
    v_start = int(m.group(4))
    v_end = int(m.group(5)) if m.group(5) else v_start
    if v_end < v_start:
        v_end = v_start
    return book.strip(), chapter, v_start, v_end
