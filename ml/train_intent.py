"""Step 5 — Train the lightweight intent neural network (scikit-learn MLP).

Each seed phrase is embedded with the shared EmbeddingModel (same space as the
verses), then a small Multi-Layer Perceptron (a real feed-forward neural network,
trained by back-propagation) learns to map a message to one of three intents:
toriteny / fanazavana / fampaherezana.

This is the "lightweight neural network" from the project scope. It runs entirely
on the CPU, needs no deep-learning framework (no TensorFlow/PyTorch) and trains in
a couple of seconds — deliberately économe in memory and install size.
"""
from __future__ import annotations

import numpy as np

from . import config
from .embedding import EmbeddingModel
from .intents_seed import SEED


def build():
    import joblib
    from sklearn.model_selection import cross_val_score
    from sklearn.neural_network import MLPClassifier

    config.ensure_dirs()
    model = EmbeddingModel.load()

    X_rows: list[np.ndarray] = []
    y: list[str] = []
    for intent, phrases in SEED.items():
        for phrase in phrases:
            X_rows.append(model.embed_text(phrase))
            y.append(intent)
    X = np.vstack(X_rows).astype(np.float32)
    y = np.array(y)

    def make_clf():
        # Small 2-layer perceptron; alpha is L2 regularization to avoid overfitting
        # the tiny seed set. Adam optimizer, CPU only.
        return MLPClassifier(
            hidden_layer_sizes=(64, 32),
            activation="relu",
            alpha=1e-2,
            max_iter=4000,
            random_state=0,
        )

    # Quick sanity score (small dataset, so this is indicative only).
    try:
        scores = cross_val_score(make_clf(), X, y, cv=4)
        cv = float(scores.mean())
    except Exception:
        cv = float("nan")

    clf = make_clf().fit(X, y)
    joblib.dump(
        {
            "clf": clf,
            "labels": sorted(set(y.tolist())),
            "dim": model.dim,
            "cv_accuracy": None if cv != cv else round(cv, 4),  # NaN-safe
        },
        config.INTENT_MODEL,
    )
    return cv, len(y)


def main() -> None:
    cv, n = build()
    print(f"   trained on {n} seed phrases across {len(config.INTENTS)} intents")
    if cv == cv:  # not NaN
        print(f"   4-fold CV accuracy: {cv:.2%}")
    print(f"   -> {config.INTENT_MODEL}")


if __name__ == "__main__":
    main()
