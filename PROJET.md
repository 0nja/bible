# Mpanampy Mpitandrina AI 🧑🏾‍🏫📖

**Pastoral Assistant AI** for the Malagasy Bible (Baiboly). It analyzes the text
and generates **sermon outlines (toriteny)** from a user's intent — using only
**locally trained ML models**, with **no external LLM** (no OpenAI / Gemini /
Claude / Ollama / LLaMA).

It is built on the [`baiboly-json`](./readme.md) dataset (66 books, 31 030 verses).

---

## ✨ Features (in-scope)

| Layer | What it does | Tech |
|------|---------------|------|
| **Chatbot UI** | Ask in Malagasy: a verse, a theme, or a feeling | React + Tailwind |
| **Malagasy NLP** | Custom **Subword/BPE tokenizer** (handles word roots: `man-`, `mi-`, `-ana`…) | HuggingFace `tokenizers` |
| **Semantic search** | Finds verses by **meaning**, not exact keywords | `gensim` Word2Vec |
| **Intent classification** | Detects: *explanation* / *structured sermon* / *comfort* | `scikit-learn` |
| **Toriteny generator** | Assembles Fampidirana → Famakafakana → Fampiharana → Famaranana | Template assembly (no LLM) |

## 🏗️ Architecture (3 independent layers)

```
┌──────────────┐   HTTP/JSON   ┌──────────────────┐   imports   ┌──────────────────┐
│  Frontend    │ ───────────▶  │  Backend (API)   │ ──────────▶ │  Core AI (brain) │
│  React +     │  axios /api   │  FastAPI         │             │  ml/  package    │
│  Tailwind    │ ◀───────────  │  backend/app     │             │  tokenizer +     │
│ (port 5173)  │               │  (port 8000)     │             │  w2v + clf       │
└──────────────┘               └──────────────────┘             └──────────────────┘
```

## 📁 Project layout

```
baiboly-json/
├── Testameta taloha/      # Old Testament JSON (39 books)   ── source data
├── Testameta vaovao/      # New Testament JSON (27 books)   ── source data
│
├── ml/                    # 🧠 Core AI (training + shared inference primitives)
│   ├── config.py          # paths & hyper-parameters
│   ├── text_utils.py      # Malagasy normalization, stopwords, ref parsing
│   ├── embedding.py       # EmbeddingModel: text -> vector (tokenizer + w2v)
│   ├── prepare_data.py    # JSON -> corpus.txt + verses.json + verses.csv
│   ├── train_tokenizer.py # train the BPE tokenizer
│   ├── train_embeddings.py# train Word2Vec on subword tokens
│   ├── build_index.py     # precompute one vector per verse (semantic index)
│   ├── intents_seed.py    # Malagasy seed phrases per intent
│   ├── train_intent.py    # train the scikit-learn classifier
│   └── run_all.py         # run the whole pipeline in order
│
├── backend/app/           # ⚡ FastAPI server
│   ├── main.py            # app + routes + CORS
│   ├── runtime.py         # loads models once (lazy singletons)
│   ├── schemas.py         # request/response models
│   └── services/          # search.py · intent.py · sermon.py
│
├── frontend/              # 💬 React (Vite) chatbot
│   └── src/               # App.jsx · api.js · components/
│
├── artifacts/             # generated at train time (git-ignored)
│   ├── data/              # corpus.txt, verses.json, verses.csv
│   └── models/            # tokenizer.json, word2vec.model, verse vectors, intent_clf.joblib
│
├── scripts/setup.sh       # one-shot installer + trainer
├── requirements.txt       # Python deps
└── package.json           # `npm run all`, `npm run setup`, …
```

---

## 🚀 Quick start

### 0. Prerequisites
- Python **3.10+**  ·  Node **18+** / npm

### 1. One-time setup (install deps + train the models)
```bash
npm run setup
```
This will:
1. `npm install` at the root (installs `concurrently` for `npm run all`)
2. `pip install -r requirements.txt`
3. `python -m ml.run_all` — prepares data and trains tokenizer → embeddings → index → intent classifier (a few minutes on CPU, writes to `artifacts/`)
4. `npm install` inside `frontend/`

> Prefer a virtualenv? `python3 -m venv .venv && source .venv/bin/activate` **before** `npm run setup`.

### 2. Run everything
```bash
npm run all
```
- Backend API → http://localhost:8000  (docs at `/docs`)
- Frontend    → http://localhost:5173

### Useful sub-commands
```bash
npm run train      # re-run the AI pipeline only
npm run backend    # API only (uvicorn, auto-reload)
npm run frontend   # UI only (vite dev server)
```

---

## 🔌 API summary

| Method | Path | Body / params | Returns |
|-------|------|---------------|---------|
| GET  | `/api/health` | – | `{ status, models_ready }` |
| GET  | `/api/books` | – | ordered list of the 66 books |
| GET  | `/api/verse/{slug}/{chapter}/{verse}` | – | a single verse |
| POST | `/api/search` | `{ query, top_k }` | semantically related verses |
| POST | `/api/intent` | `{ text }` | predicted intent + confidence |
| POST | `/api/generate` | `{ message, intent? }` | **detected intent + verses + sermon** |
| POST | `/api/tts` | `{ text, voice, rate, pitch }` | espeak-ng **WAV audio** for the amplifier |

`/api/generate` is the main chatbot endpoint the UI calls.

---

## 🔊 Voice (read-aloud + amplifier)
The UI can **read responses aloud**. The backend synthesizes the text with
**espeak-ng** (`/api/tts`) and the browser runs that audio through a **Web Audio
amplifier rack** with rotary knobs — a real, fully tunable signal chain:

`preamp → drive → Bass/Mid/Treble EQ → compressor → reverb → pan → master`

plus **Rate**, **Pitch**, **Speed** and **Volume** — 12 live sound parameters.
Install espeak-ng on Linux:
```bash
sudo apt install espeak-ng speech-dispatcher
```
> espeak-ng has no Malagasy voice, so the default is **Indonesian/Malay** (`id`/`ms`)
> — same Austronesian family, a close phonetic match. If espeak-ng is missing the
> UI falls back to the browser voice (rate/pitch/volume only).
>
> Custom *voice cloning* (your own recorded voice, in Malagasy) is still **not**
> implemented: off-the-shelf neural cloners don't support Malagasy and need heavy
> models/GPU.

## 🚫 Out of scope (by design)
- Paid cloud LLM APIs (OpenAI, Gemini, Claude)
- Heavy local LLMs (Ollama, LLaMA 3…)

## 📜 Data credit
Bible JSON: `@RaveloMevaSoavina` (see [`readme.md`](./readme.md)).
