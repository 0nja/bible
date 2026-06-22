"""Central paths and hyper-parameters for the AI pipeline.

Everything is derived from the project root so the code runs the same whether it
is launched from the repo root, from `ml/`, or by uvicorn.
"""
from __future__ import annotations

from pathlib import Path

# --- Directories -----------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Source data: the original baiboly-json folders (note the original spelling).
SOURCE_DIRS = {
    "taloha": PROJECT_ROOT / "Testameta taloha",   # Old Testament (39 books)
    "vaovao": PROJECT_ROOT / "Testameta vaovao",    # New Testament (27 books)
}
TESTAMENT_LABEL = {
    "taloha": "Testamenta Taloha",
    "vaovao": "Testamenta Vaovao",
}

# Generated artifacts (git-ignored, rebuilt by `npm run train`).
ARTIFACTS_DIR = PROJECT_ROOT / "artifacts"
DATA_DIR = ARTIFACTS_DIR / "data"
MODELS_DIR = ARTIFACTS_DIR / "models"

# --- Generated data files --------------------------------------------------
CORPUS_TXT = DATA_DIR / "corpus.txt"          # one normalized verse per line (tokenizer training)
VERSES_JSON = DATA_DIR / "verses.json"        # flat verse database
VERSES_CSV = DATA_DIR / "verses.csv"          # same, CSV form
BOOKS_JSON = DATA_DIR / "books.json"          # ordered book metadata

# --- Model artifacts -------------------------------------------------------
TOKENIZER_JSON = MODELS_DIR / "tokenizer.json"
# Inference uses only the KeyedVectors (word vectors), not the full trainable
# Word2Vec model — smaller on disk and lighter in RAM (économe).
WORD2VEC_MODEL = MODELS_DIR / "word2vec.kv"
VERSE_VECTORS_NPY = MODELS_DIR / "verse_vectors.npy"   # float32 (N, VECTOR_SIZE), L2-normalized
VERSE_META_JSON = MODELS_DIR / "verse_meta.json"       # row-aligned metadata for the matrix
INTENT_MODEL = MODELS_DIR / "intent_clf.joblib"        # {clf, labels}

# --- Hyper-parameters ------------------------------------------------------
# Tokenizer (Subword/BPE)
VOCAB_SIZE = 8000
MIN_FREQUENCY = 2
SPECIAL_TOKENS = ["<unk>", "<pad>"]

# Word2Vec embeddings (trained on subword tokens)
VECTOR_SIZE = 100
WINDOW = 5
W2V_MIN_COUNT = 2
W2V_EPOCHS = 20
W2V_SG = 1          # 1 = skip-gram (better for a small corpus), 0 = CBOW
W2V_WORKERS = 4

# Intent classifier
INTENT_CONFIDENCE_FLOOR = 0.45   # below this we flag the prediction as uncertain

# --- Intents ---------------------------------------------------------------
# The three user intents from the project scope.
INTENT_TORITENY = "toriteny"          # wants a structured sermon
INTENT_FANAZAVANA = "fanazavana"      # wants an explanation
INTENT_FAMPAHEREZANA = "fampaherezana"  # wants comfort / encouragement
INTENTS = [INTENT_TORITENY, INTENT_FANAZAVANA, INTENT_FAMPAHEREZANA]

INTENT_LABELS_MG = {
    INTENT_TORITENY: "Toriteny voarindra",
    INTENT_FANAZAVANA: "Fanazavana",
    INTENT_FAMPAHEREZANA: "Fampaherezana",
}


def ensure_dirs() -> None:
    """Create the artifact directories if they do not exist yet."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
