"""Run the whole AI pipeline in order.

    python -m ml.run_all
"""
from __future__ import annotations

import time

from . import (
    build_index,
    prepare_data,
    train_embeddings,
    train_intent,
    train_tokenizer,
)

STEPS = [
    ("1/5  Prepare data        ", prepare_data.main),
    ("2/5  Train BPE tokenizer  ", train_tokenizer.main),
    ("3/5  Train Word2Vec       ", train_embeddings.main),
    ("4/5  Build search index   ", build_index.main),
    ("5/5  Train intent model   ", train_intent.main),
]


def main() -> None:
    print("=" * 60)
    print(" Mpanampy Mpitandrina AI — building the brain")
    print("=" * 60)
    started = time.perf_counter()
    for name, fn in STEPS:
        print(f"\n==> {name}")
        t0 = time.perf_counter()
        fn()
        print(f"   ({time.perf_counter() - t0:.1f}s)")
    print("\n" + "=" * 60)
    print(f" Done in {time.perf_counter() - started:.1f}s. Run `npm run all`.")
    print("=" * 60)


if __name__ == "__main__":
    main()
