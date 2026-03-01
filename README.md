# Quality Findings AI Triage (RAG-lite)

Mini-MVP that automates **quality findings triage** using a **RAG-lite** workflow:

- **LLM prompting** (Ollama) to generate consistent triage outputs as **strict JSON**
- **Embeddings + vector search (ChromaDB)** for semantic similarity, deduplication, and recurrence detection
- **RAG-lite**: retrieve top-K similar historical findings and inject them into the prompt as context
- **FastAPI** endpoints + lightweight persistence (**SQLite**) + reproducible demo scripts

> **Disclaimer:** This repository uses **synthetic/sample data only**. It contains **no proprietary code, internal documentation, or production datasets**.

---

## What this MVP demonstrates

- **AI automation** end-to-end: API → DB → embeddings/vector store → retrieval → LLM → strict JSON output
- **Prompt engineering**: structured output constraints, guardrails for uncertainty/missing info
- **Backend engineering practices**: validation, error handling, logging basics, reproducible execution

---

## Architecture (high level)

1. `POST /api/findings` ingests a finding (VIN, description, severity, optional station/evidence).
2. Finding is stored in **SQLite**.
3. Text embedding is computed and indexed in **ChromaDB** (persistent store).
4. Service retrieves **top-K similar findings** from the vector store.
5. Similar cases are injected into a structured LLM prompt (**RAG-lite**).
6. LLM returns **strict JSON**: summary, category/subcategory, suggested severity, next actions, guardrails notes.
7. API returns the AI triage plus the similar cases.

---

## Endpoints

- `GET /api/health`
- `POST /api/findings`
- `GET /api/findings/similar?text=...&top_k=...`

---

## Prerequisites

### 1) Ollama + model

Install Ollama and pull the model:

```bash
ollama pull llama3.1:8b
```

Quick test:

```bash
ollama run llama3.1:8b "Say OK"
```

> Windows note: in PowerShell, `curl` can be an alias for `Invoke-WebRequest`. To call curl explicitly use `curl.exe`.

---

## Setup

### 1) Create virtual environment

**Windows (PowerShell):**
```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```

**Linux/Mac:**
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

### 2) Configure `.env`

Minimum settings:
```ini
LLM_PROVIDER=ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.1:8b

DB_URL=sqlite:///./findings.db
CHROMA_DIR=./chroma_store
EMBED_MODEL=sentence-transformers/all-MiniLM-L6-v2
TOP_K=3
```

---

## Run the API

```bash
uvicorn app.main:app --reload
```

Health check:

- Browser: `http://127.0.0.1:8000/api/health`
- Or PowerShell:
```powershell
Invoke-RestMethod http://127.0.0.1:8000/api/health
```

---

## Demo

### Option A) Windows (PowerShell)
```powershell
powershell -ExecutionPolicy Bypass -File demo.ps1
```

### Option B) Linux/Mac/WSL (bash)
```bash
bash demo.sh
```

The demo:
- seeds a few synthetic findings
- posts a new finding
- prints the response including:
  - `ai` (strict JSON triage)
  - `similar` (top-K similar findings)
- runs a similarity search query

---

## Outputs

### Example response (selected fields)

Example of `POST /api/findings` response (only the most relevant fields):

```json
{
  "id": 10,
  "vin": "3FA6P0H7XGR999999",
  "severity": "C",
  "description": "Golpe y raya en fascia delantera derecha, posible daño de pintura.",
  "station": "Detallado",
  "ai": {
    "normalized_summary": "Gouge and scratch on front fascia, possible paint damage.",
    "category": "Finish & Aesthetics",
    "subcategory": "Front fascia damage",
    "severity_suggested": "C",
    "recommended_actions": [
      "Inspect for paint damage",
      "Clean the affected area",
      "Assess and repair if necessary"
    ]
  },
  "similar": [
    { "id": 3, "vin": "3FA6P0H7XGR999999", "severity": "C", "station": "Detallado", "score": 0.7054 }
  ]
}
```

> Note: PowerShell consoles may show accented characters incorrectly depending on encoding settings.

---

## Notes / Troubleshooting

### Ollama shows no models
Check:
```powershell
ollama list
curl.exe http://localhost:11434/api/tags
```

If models are missing:
```powershell
ollama pull llama3.1:8b
```

### Performance
Embedding model and LLM run locally; first request may be slower. Subsequent calls are faster.

---

## License
MIT (optional — add if you want)
