# Mpanampy Mpitandrina AI 🧑🏾‍🏫📖

> **Mpanampy AI ho an'ny Mpitandrina** — mandinika ny **Baiboly Malagasy** ka mamorona
> **toriteny**, **fanazavana andinin-teny**, ary **teny fampaherezana**, amin'ny alalan'ny
> **fianarana lalina (deep learning)** mandeha **eto an-toerana amin'ny processeur (CPU)**,
> tsy mila *LLM* ivelany (tsy OpenAI, tsy Gemini, tsy Claude, tsy Ollama).

Miorina amin'ny angon-drakitra [`baiboly-json`](./readme.md) (boky 66, andininy **31 030**).

---

## 📑 Votoatiny

- [Inona no ataony](#-inona-no-ataony)
- [Ny rafitra (architecture)](#️-ny-rafitra-architecture)
- [Ny teknolojia](#-ny-teknolojia-ampiasaina)
- [Fepetra ilaina](#-fepetra-ilaina)
- [Fametrahana (installation)](#-fametrahana-installation)
- [Fampandehanana](#-fampandehanana)
- [Ny pejy telo](#-ny-pejy-telo)
- [Ahoana no fiasan'ny IA](#-ahoana-no-fiasan-ny-ia)
- [Ny feo (voice)](#-ny-feo-voice)
- [API](#-ny-api)
- [Firafitry ny tetikasa](#-firafitry-ny-tetikasa)
- [Tsy tafiditra](#-tsy-tafiditra-amin-ny-tetikasa)

---

## ✨ Inona no ataony

| Sehatra | Asany |
|--------|-------|
| 💬 **Resaka (Chatbot)** | Soraty amin'ny teny malagasy: andinin-teny, lohahevitra, na fihetseham-po |
| 🔎 **Fikarohana araka ny hevitra** | Mahita andinin-teny mifandraika **araka ny dikany**, fa tsy araka ny teny mitovy fotsiny |
| 🧠 **Famantarana ny tanjona** | Mahafantatra raha mila **toriteny**, **fanazavana**, na **fampaherezana** ny mpampiasa |
| 📜 **Mpamorona toriteny** | Manorina toriteny feno: Fampidirana → Famakafakana → Fampiharana → Famaranana |
| 🗣️ **Resaka tsotra** | Mamaly ny fiarahabana (ohatra: *"salama"*) toy ny resaka, fa tsy andinin-teny |
| 🔊 **Feo malagasy** | Mamaky mafy ny valiny amin'ny **feo malagasy tena izy (MMS-TTS)** + amplifier |

---

## 🏗️ Ny rafitra (architecture)

Sehatra telo mahaleo tena (REST API) :

```
┌──────────────┐   HTTP/JSON   ┌──────────────────┐   import   ┌──────────────────┐
│  Frontend    │ ───────────▶  │  Backend (API)   │ ─────────▶ │  Core AI (atidoha)│
│  React +     │  axios /api   │  FastAPI         │            │  ml/  (Python)    │
│  Tailwind    │ ◀───────────  │  (port 8000)     │            │  tokenizer + w2v  │
│ (port 5173)  │               │                  │            │  + MLP + toriteny │
└──────────────┘               └──────────────────┘            └──────────────────┘
```

1. **Frontend** — *React (Vite)* + *Tailwind* : ny tontolo iainan'ny mpampiasa.
2. **Backend** — *FastAPI* : mizara ny API, miantso ny atidoha AI.
3. **Core AI** — skripta *Python* : mampiofana sy mampandeha ny modely rehetra.

---

## 🛠️ Ny teknolojia ampiasaina

**Backend & AI (Python 3.10+)**
- `fastapi` + `uvicorn` — mpizara API haingana
- `tokenizers` (HuggingFace) — **Tokenizer Subword/BPE** manokana ho an'ny teny malagasy
- `gensim` — **Word2Vec** (fikarohana araka ny hevitra)
- `scikit-learn` — **MLP** (réseau de neurones kely, fianarana lalina amin'ny CPU)
- `numpy`, `pandas` — kajy sy angon-drakitra
- *(safidy)* `torch` + `transformers` — **MMS-TTS** ho an'ny feo malagasy

**Frontend (Node 18+)**
- `react`, `react-dom`, `vite`
- `axios` — fifandraisana amin'ny API
- `tailwindcss` — endrika
- `@fortawesome/*` — ireo *icônes*

---

## 💻 Fepetra ilaina

- **Python 3.10+** sy **Node.js 18+ / npm**
- **RAM 8 Go** (mandany ~200 Mo ny rafitra fototra; ~1 Go raha alefa ny feo malagasy MMS)
- **CPU** ihany no ilaina (tsy mila GPU; raha misy GPU dia tsy ampiasaina amin'ny inference)
- Storage: ~200 Mo (fototra) na ~1.2 Go (miaraka amin'ny feo MMS)

> 💡 Ny *deep learning* dia **mandeha tanteraka eo amin'ny solosainao (CPU)**, an-toerana.
> Azonao jerena mivantana ao amin'ny pejy **Fanaraha-maso** ny fampiasana CPU/RAM/VRAM.

---

## 🚀 Fametrahana (installation)

### 1. Pakatra ilaina amin'ny rafitra (indray mandeha)
Eo amin'ny Linux (Ubuntu/Debian) :
```bash
sudo apt install python3-venv python3-full espeak-ng speech-dispatcher
```

### 2. Fametrahana ny tetikasa (mametraka deps + mampiofana ny modely)
```bash
npm run setup
```
Izany dia :
1. `npm install` (root — ho an'ny `npm run all`)
2. Mamorona *virtualenv* `.venv` ka mametraka ny deps Python
3. `python -m ml.run_all` — manomana ny angona sy mampiofana : tokenizer → embeddings → index → MLP *(~30 segondra amin'ny CPU)*
4. `npm install` ao amin'ny `frontend/`

### 3. *(Safidy)* Feo malagasy tena izy (MMS-TTS)
```bash
npm run setup:voice
```
Mametraka `torch` (CPU) + `transformers` ary maka ny modely `facebook/mms-tts-mlg` (~150 Mo).
Mavesatra kokoa (~1 Go), saingy manome **feo malagasy tena izy**. Raha tsy apetraka dia
mampiasa ny feo *espeak* (akaiky) ny rindrambaiko.

---

## ▶️ Fampandehanana

```bash
npm run all
```
- Backend API → http://localhost:8000  (*docs* ao amin'ny `/docs`)
- Frontend    → http://localhost:5173

Baiko hafa :
```bash
npm run train        # mampiofana indray ny modely AI ihany
npm run backend      # ny API ihany (uvicorn)
npm run frontend     # ny tontolo ihany (vite)
npm run setup:voice  # mametraka ny feo malagasy MMS-TTS
```

---

## 🧭 Ny pejy telo

| Pejy | Asany |
|------|-------|
| **Fandraisana** | Pejy fandraisana : fampahafantarana, ohatra, bokotra **Hiresaka** |
| **Resaka** | Ny resaka (chat) : fanontaniana, valiny, tantara, fandrindrana feo |
| **Fanaraha-maso** | Ny mari-pandrefesana : CPU, RAM, VRAM, dataset, **% fianarana** (radar + jauges) |

---

## 🧠 Ahoana no fiasan'ny IA

Dingana 5 (jereo [`ml/`](./ml/)) :

1. **Fanomanana angona** ([`prepare_data.py`](./ml/prepare_data.py)) — manova ny boky JSON ho
   `corpus.txt` + `verses.json` + `verses.csv`.
2. **Tokenizer BPE** ([`train_tokenizer.py`](./ml/train_tokenizer.py)) — mianatra ny *subword*
   malagasy (tovona/tovana toy ny `man-`, `mi-`, `-ana`). Vocab : **8 000**.
3. **Word2Vec** ([`train_embeddings.py`](./ml/train_embeddings.py)) — mamorona *vecteur* ho an'ny
   *subword* tsirairay (vector 100). Izany no ahafahana mikaroka **araka ny hevitra**.
4. **Index fikarohana** ([`build_index.py`](./ml/build_index.py)) — *vecteur* iray isaky ny andininy
   (matrix 31 030 × 100), fikarohana amin'ny *cosine similarity*.
5. **MLP (tanjona)** ([`train_intent.py`](./ml/train_intent.py)) — *réseau de neurones* kely
   (64 → 32) mianatra mamantatra ny tanjona. *Précision* (4-fold CV) : **~95.8 %**.

Ny **mpamorona toriteny** ([`sermon.py`](./backend/app/services/sermon.py)) dia mandrafitra ny
lahateny avy amin'ireo andinin-teny hita (tsy LLM, fa *template* voarindra amin'ny teny malagasy),
ka ny **toriteny** dia mahatratra **~15 minitra** raha avy amin'andalan-teny (ohatra `Lioka 15:11-24`).

Ny **sivana resaka** ([`conversation.py`](./backend/app/services/conversation.py)) dia mahafantatra
ny fiarahabana sy ny resaka tsotra, ka mamaly amin'ny teny fa tsy andinin-teny.

---

## 🔊 Ny feo (voice)

- **Feo malagasy tena izy** : *MMS-TTS* (`facebook/mms-tts-mlg`) avy amin'i Meta, mandeha amin'ny
  **CPU** an-toerana (mila `npm run setup:voice`).
- **Tohana (fallback)** : *espeak-ng* — tsy misy feo malagasy ao, ka mampiasa **Indoneziana/Malay**
  (`id`/`ms`, samy fianakaviana Austronesianina amin'ny malagasy).
- **Amplifier (Web Audio)** : ny feo dia lalovana amin'ny *EQ* (Bass/Mid/Treble), *Reverb*, *Drive*,
  *Compressor*, *Pan*, *Volume*… — *boutons* boribory toy ny *amplificateur*. Atsangana amin'ny
  bokotra **Feo** ao amin'ny pejy Resaka.

---

## 🔌 Ny API

| Method | Lalana | Valiny |
|-------|--------|--------|
| GET  | `/api/health` | toetry ny modely + lisitry ny feo |
| GET  | `/api/system` | CPU / RAM / VRAM / dataset / % fianarana |
| GET  | `/api/books` | lisitry ny boky 66 |
| GET  | `/api/verse/{slug}/{chapter}/{verse}` | andininy iray |
| POST | `/api/search` | andinin-teny mifandraika araka ny hevitra |
| POST | `/api/intent` | ny tanjona voafantatra + *confiance* |
| POST | `/api/generate` | **valiny feno** : resaka *na* toriteny/fanazavana/fampaherezana |
| POST | `/api/tts` | feo *WAV* (MMS-TTS na espeak) |

---

## 📁 Firafitry ny tetikasa

```
baiboly-json/
├── Testameta taloha/      # Testamenta Taloha (boky 39)   ── angona
├── Testameta vaovao/      # Testamenta Vaovao (boky 27)   ── angona
│
├── ml/                    # 🧠 Atidoha AI (fampiofanana + inference)
│   ├── prepare_data.py · train_tokenizer.py · train_embeddings.py
│   ├── build_index.py · train_intent.py · embedding.py · text_utils.py
│   └── run_all.py · download_tts.py
│
├── backend/app/           # ⚡ Mpizara FastAPI
│   ├── main.py · runtime.py · schemas.py
│   └── services/          # search · intent · sermon · conversation · speech · system
│
├── frontend/src/          # 💬 React (Vite)
│   ├── App.jsx · api.js · ampaudio.js · tts.js
│   └── components/        # WelcomeScreen · SystemDashboard · Radar · Gauge · Knob
│                          # VoicePanel · Sidebar · Composer · Message · SermonView · Thinking
│
├── artifacts/             # vokatry ny fampiofanana (git-ignored)
├── scripts/               # setup.sh · install_voice.sh
├── requirements.txt · package.json
└── readme.md (angona) · README.md (ity)
```

---

## 🚫 Tsy tafiditra amin'ny tetikasa

- *API* an-tselatra andoavam-bola (OpenAI, Gemini, Claude)
- Modely LLM mavesatra (Ollama, LLaMA 3…)
- *Voice cloning* (mandray ny feonao manokana mba hiteny malagasy) — tsy azo atao tsara
  *offline* satria tsy misy modely mahay miteny malagasy ho an'izany

---

## 📜 Fankasitrahana

Angon-drakitra Baiboly JSON : **@RaveloMevaSoavina** (jereo [`readme.md`](./readme.md)).

> *« Fa velona sy mahery ny tenin'Andriamanitra. »* — **Hebreo 4:12**
