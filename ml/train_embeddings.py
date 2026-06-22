"""Step 3 — Train Word2Vec embeddings over the subword tokens.

Each verse is tokenized by the BPE tokenizer, and Word2Vec (skip-gram) learns a
dense vector per subword. Verses/queries are later embedded as the mean of their
subword vectors (see ml/embedding.py), which is what powers semantic search.
"""
from __future__ import annotations

from . import config


def _load_sentences(tokenizer) -> list[list[str]]:
    sentences: list[list[str]] = []
    with config.CORPUS_TXT.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                sentences.append(tokenizer.encode(line).tokens)
    return sentences


def build():
    from gensim.models import Word2Vec
    from tokenizers import Tokenizer

    if not config.TOKENIZER_JSON.exists():
        raise FileNotFoundError(
            f"{config.TOKENIZER_JSON} not found — run train_tokenizer first."
        )

    config.ensure_dirs()
    tokenizer = Tokenizer.from_file(str(config.TOKENIZER_JSON))
    sentences = _load_sentences(tokenizer)

    model = Word2Vec(
        sentences=sentences,
        vector_size=config.VECTOR_SIZE,
        window=config.WINDOW,
        min_count=config.W2V_MIN_COUNT,
        sg=config.W2V_SG,
        epochs=config.W2V_EPOCHS,
        workers=config.W2V_WORKERS,
    )
    # Persist only the word vectors (KeyedVectors) — all that inference needs.
    # This drops the optimizer state, halving disk/RAM for serving.
    model.wv.save(str(config.WORD2VEC_MODEL))
    return model.wv, len(sentences)


def main() -> None:
    wv, n = build()
    print(f"   trained on {n} verses; vocabulary: {len(wv)} subwords")
    try:
        sims = wv.most_similar("finoana", topn=5)
        print(f"   neighbours of 'finoana': {[w for w, _ in sims]}")
    except KeyError:
        pass  # 'finoana' may be split into subwords; that's fine.
    print(f"   -> {config.WORD2VEC_MODEL}")


if __name__ == "__main__":
    main()
