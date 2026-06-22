"""Step 2 — Train the custom Malagasy Subword/BPE tokenizer.

A Byte-Pair-Encoding tokenizer learns recurring subword units from the corpus,
so Malagasy morphology (prefixes/suffixes such as `man-`, `mi-`, `-ana`, `-ny`)
is captured without an external dictionary. Saved to artifacts/models/tokenizer.json.
"""
from __future__ import annotations

from . import config


def build():
    from tokenizers import Tokenizer
    from tokenizers.models import BPE
    from tokenizers.normalizers import NFC, Lowercase, Sequence
    from tokenizers.pre_tokenizers import Whitespace
    from tokenizers.trainers import BpeTrainer

    if not config.CORPUS_TXT.exists():
        raise FileNotFoundError(
            f"{config.CORPUS_TXT} not found — run prepare_data first."
        )

    config.ensure_dirs()
    tokenizer = Tokenizer(BPE(unk_token="<unk>"))
    tokenizer.normalizer = Sequence([NFC(), Lowercase()])
    tokenizer.pre_tokenizer = Whitespace()

    trainer = BpeTrainer(
        vocab_size=config.VOCAB_SIZE,
        min_frequency=config.MIN_FREQUENCY,
        special_tokens=config.SPECIAL_TOKENS,
        show_progress=True,
    )
    tokenizer.train([str(config.CORPUS_TXT)], trainer)
    tokenizer.save(str(config.TOKENIZER_JSON))
    return tokenizer


def main() -> None:
    tokenizer = build()
    vocab = tokenizer.get_vocab_size()
    sample = tokenizer.encode("ny fitiavan'Andriamanitra sy ny famonjena").tokens
    print(f"   vocab size: {vocab}")
    print(f"   sample tokens: {sample}")
    print(f"   -> {config.TOKENIZER_JSON}")


if __name__ == "__main__":
    main()
