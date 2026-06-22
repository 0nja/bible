"""Step 1 — Flatten the baiboly-json books into training artifacts.

Outputs (in artifacts/data/):
  * corpus.txt   — one normalized verse per line (for the BPE tokenizer)
  * verses.json  — flat verse database [{id, slug, book, testament, order, chapter, verse, ref, text}]
  * verses.csv   — same database, CSV form
  * books.json   — ordered metadata for the 66 books
"""
from __future__ import annotations

import csv
import json

from . import config
from .text_utils import normalize


def _iter_books():
    """Yield (slug, testament, meta, chapters_dict) for every book file."""
    for testament, folder in config.SOURCE_DIRS.items():
        if not folder.exists():
            raise FileNotFoundError(f"Source folder missing: {folder}")
        for path in sorted(folder.glob("*.json")):
            data = json.loads(path.read_text(encoding="utf-8"))
            meta = data.get("meta", {})
            chapters = {k: v for k, v in data.items() if k != "meta"}
            yield path.stem, testament, meta, chapters


def build() -> dict:
    config.ensure_dirs()

    verses: list[dict] = []
    books: list[dict] = []

    for slug, testament, meta, chapters in _iter_books():
        name = meta.get("name") or slug.replace("-", " ").title()
        order = int(meta.get("order", 9999))
        verse_count = 0

        for chap in sorted(chapters, key=lambda c: int(c)):
            chap_verses = chapters[chap]
            if not isinstance(chap_verses, dict):
                continue
            for vnum in sorted(chap_verses, key=lambda v: int(v)):
                text = chap_verses[vnum]
                if not isinstance(text, str) or not text.strip():
                    continue
                verses.append(
                    {
                        "slug": slug,
                        "book": name,
                        "testament": testament,
                        "order": order,
                        "chapter": int(chap),
                        "verse": int(vnum),
                        "ref": f"{name} {chap}:{vnum}",
                        "text": text.strip(),
                    }
                )
                verse_count += 1

        books.append(
            {
                "slug": slug,
                "name": name,
                "testament": testament,
                "testament_label": config.TESTAMENT_LABEL[testament],
                "order": order,
                "chapters": int(meta.get("chapter_number", len(chapters))),
                "verses": verse_count,
            }
        )

    # Canonical ordering by the dataset's own `order` field.
    verses.sort(key=lambda v: (v["order"], v["chapter"], v["verse"]))
    for i, v in enumerate(verses):
        v["id"] = i
    books.sort(key=lambda b: b["order"])

    _write_outputs(verses, books)
    return {"books": len(books), "verses": len(verses)}


def _write_outputs(verses: list[dict], books: list[dict]) -> None:
    config.VERSES_JSON.write_text(
        json.dumps(verses, ensure_ascii=False), encoding="utf-8"
    )
    config.BOOKS_JSON.write_text(
        json.dumps(books, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    with config.VERSES_CSV.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["id", "slug", "book", "testament", "order", "chapter", "verse", "ref", "text"],
        )
        writer.writeheader()
        writer.writerows(verses)

    with config.CORPUS_TXT.open("w", encoding="utf-8") as f:
        for v in verses:
            line = normalize(v["text"])
            if line:
                f.write(line + "\n")


def main() -> None:
    stats = build()
    print(f"   prepared {stats['verses']} verses across {stats['books']} books")
    print(f"   -> {config.CORPUS_TXT}")
    print(f"   -> {config.VERSES_JSON}")
    print(f"   -> {config.VERSES_CSV}")
    print(f"   -> {config.BOOKS_JSON}")


if __name__ == "__main__":
    main()
