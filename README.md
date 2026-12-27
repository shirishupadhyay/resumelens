# Resume Lens

[![Live Demo](https://img.shields.io/badge/Live_Demo-resumelens--teal.vercel.app-2563eb?style=flat-square)](https://resumelens-teal.vercel.app)
[![Backend](https://img.shields.io/badge/FastAPI-Railway-0f172a?style=flat-square&logo=fastapi)](https://resumelens-production-11f529c1.up.railway.app/docs)
[![Vector DB](https://img.shields.io/badge/Qdrant-Cloud-dc2626?style=flat-square)](https://qdrant.tech/)
[![Frontend](https://img.shields.io/badge/React_+_Vite-Vercel-0f172a?style=flat-square&logo=vercel)](https://resumelens-teal.vercel.app)

A retrieval-augmented AI app that answers questions about your resume, scores it against a deterministic 100-point rubric (including ATS parseability), and matches it against any job description — grounded strictly in your uploaded document rather than hallucinated.

**Live App:** [resumelens-teal.vercel.app](https://resumelens-teal.vercel.app) *(includes a 1-click **try with a sample resume** button — no personal upload required)*

---

## What it does

- **Grounded Resume Q&A (`POST /api/chat`)** — Ask questions like *"what have I done with ML?"* or *"what are my top gaps for a backend role?"*. Answers come only from retrieved chunks of your browser session's `doc_id`.
- **Deterministic Resume Review (`POST /api/improve`)** — Evaluates your resume in Python across four weighted categories totaling 100 points — **Impact & Action (30)**, **Structure & Completeness (25)**, **Skills Evidence (20)**, and **Parseability / ATS (25)** — then uses the LLM to surface actionable **Missing Info**, **Needs Improvement**, and **Optional Polish** items without letting the model invent scores.
- **Job Description Match (`POST /api/jd/analyze`)** — Computes deterministic skill overlap in code against a skills taxonomy, then generates reframing tips strictly grounded in your actual experience.
- **Privacy-First Session Controls (`DELETE /api/document/{doc_id}`)** — Every upload gets an isolated `doc_id` stored in your browser's `localStorage`, raw PDFs are removed from disk immediately after ingestion, vectors auto-expire after **24 hours**, and you can wipe your data anytime with **delete my data**.

---

## Demo

> _Record a 15-second screen capture of uploading/trying the sample resume, running **review & score resume**, and **analyze jd fit**, save it to `docs/demo.gif`, and uncomment the line below:_
<!-- ![Resume Lens demo](docs/demo.gif) -->

---

## Architecture

```
PDF upload (<= 5 MB, text-validated) -> chunking -> embeddings (bge-small-en-v1.5) -> Qdrant Cloud (doc_id + 24h TTL)
                                                                                          |
                                          +-----------------------------------------------+-----------------------------------------------+
                                          v                                               v                                               v
                                     Resume Chat                                    Resume Review                                   Resume vs JD
                             (top-k chunks by doc_id)                    (100-pt deterministic rubric in code                   (deterministic skill overlap
                                                                          + Missing/Improve/Polish tips)                        computed in code, not LLM)
                                          |                                               |                                               |
                                          +-----------------------------------------------+-----------------------------------------------+
                                                                                          v
                                                                              Groq / HF LLM (grounded prompt)
                                                                                          v
                                                                               Validated JSON / Markdown
```

### Key engineering decisions

- **Per-upload `doc_id` isolation.** Each PDF receives a unique UUID `doc_id` persisted in the browser's `localStorage` and filtered on every Qdrant query. In production (`ALLOW_LATEST_FALLBACK=false`), requests without a `doc_id` are rejected (`400`) so concurrent users never read each other's resumes.
- **Deterministic scoring, never LLM-guessed.** Both `/api/jd/analyze` skill overlap and `/api/improve` 100-point rubric scores (including PDF parseability checks for glyph artifacts, standalone headings, date ranges, and layout sanity) are computed in Python and enforced over LLM output.
- **Persistent document store via Qdrant.** Full extracted text and TTL metadata (`expires_at`) live in Qdrant payloads, so reviews and JD matching survive backend restarts or cold starts.
- **Abuse & quota protection.** `slowapi` enforces per-IP rate limits (`5/min` on `/api/upload`, `10/min` on LLM endpoints) backed by a daily global LLM request cap (`DAILY_LLM_CAP`).

---

## Tech stack

- **Backend:** FastAPI · Qdrant Cloud (`qdrant-client`) · Sentence Transformers (`BAAI/bge-small-en-v1.5`) · Groq / Hugging Face LLM API · PyMuPDF · `slowapi` · Pydantic
- **Frontend:** React 19 · Vite · Tailwind CSS · `react-markdown` · axios
- **Deployment:** Vercel (frontend) · Railway Docker (backend) · Qdrant Cloud (vector store)

---

## Project structure

```
resumelens/
├── dev.sh                            # One-command local dev launcher (Qdrant + backend + frontend)
├── docker-compose.yml                # Full-stack Docker setup (qdrant + backend + frontend)
├── backend/
│   ├── Dockerfile
│   ├── railway.json                  # Railway Docker & /api/health deploy config
│   ├── .env.example
│   ├── requirements.txt
│   ├── tests/
│   │   ├── test_launch_blockers.py   # Isolation, upload validation, TTL, rate-limit tests
│   │   └── test_resume_rubric.py     # Deterministic rubric & parseability tests
│   └── app/
│       ├── api/                      # upload, query, chat, jd, improve, document, health
│       ├── services/                 # ingest, retrieval, embedding, skill_extractor, resume_rubric, improve, jd, llm
│       ├── prompts/                  # grounded system prompts per mode
│       ├── models/                   # Pydantic request/response schemas
│       ├── core/                     # config (env, CORS, TTL), rate_limit, document_store
│       ├── db/                       # Qdrant client wrapper (local Docker & Qdrant Cloud)
│       └── main.py
└── frontend/
    ├── Dockerfile
    ├── nginx.conf
    ├── vercel.json
    ├── .env.example
    ├── package.json
    ├── public/
    │   └── sample_resume.pdf         # Built-in sample PDF for 1-click live trial
    └── src/
        ├── pages/Home.jsx            # Main workspace (explorer + chat console + health check)
        ├── components/
        │   ├── layout/               # Navbar, ExplorerSidebar
        │   └── chat/                 # Message, ChatInput, JDResultCard, ImproveResultCard
        └── services/api.js           # Backend API client (uses VITE_API_URL)
```

---

## Getting started (local)

### Prerequisites

- Python 3.12+
- Node.js 18+
- Docker (for local Qdrant) or a Qdrant Cloud cluster
- A Groq or Hugging Face API key

### Option 1: Dev script

1. Configure backend environment variables:
   ```bash
   cp backend/.env.example backend/.env
   # Fill in GROQ_API_KEY (or HF_API_KEY)
   ```
2. Install dependencies once:
   ```bash
   cd backend && python3 -m venv venv && ./venv/bin/pip install -r requirements.txt
   cd ../frontend && npm install
   ```
3. Launch Qdrant, FastAPI (`http://localhost:8000`), and Vite (`http://localhost:5173`):
   ```bash
   ./dev.sh
   ```

### Option 2: Docker Compose

```bash
cp backend/.env.example backend/.env   # set GROQ_API_KEY / HF_API_KEY
docker compose up --build
```

The frontend runs at `http://localhost` and proxies `/api` to the backend container.

### Running tests

```bash
cd backend && ./venv/bin/python -m pytest -v tests/
cd ../frontend && npm run lint && npm run build
```

---

## API overview

| Endpoint | Method | Purpose |
|---|---|---|
| `/api/health` | `GET` | Service health check (`status`, `env`, `llm_provider`) |
| `/api/upload` | `POST` | Validate PDF (max 5 MB, text-extractable), chunk, embed, and index with `doc_id` (`5/min`) |
| `/api/chat` | `POST` | Grounded Q&A scoped to `doc_id` (`10/min`) |
| `/api/query` | `POST` | Direct vector retrieval query scoped to `doc_id` (`20/min`) |
| `/api/improve` | `POST` | 100-point deterministic rubric + actionable review (`10/min`) |
| `/api/jd/analyze` | `POST` | Deterministic skill-overlap score + reframing suggestions (`10/min`) |
| `/api/document/{doc_id}` | `GET` | Check session document metadata and TTL status (`30/min`) |
| `/api/document/{doc_id}` | `DELETE` | Immediately delete all Qdrant vectors for `doc_id` (`20/min`) |

Interactive OpenAPI schemas are available at `/docs`.

---

## Cloud deployment

1. **Vector store (Qdrant Cloud):** Create a cluster and copy `QDRANT_URL` and `QDRANT_API_KEY`.
2. **Backend (Railway):** Deploy from `backend/` using [backend/Dockerfile](backend/Dockerfile) and [backend/railway.json](backend/railway.json) with:
   - `LLM_PROVIDER=groq`, `GROQ_API_KEY=...`, `GROQ_MODEL=qwen/qwen3.8-27b`
   - `QDRANT_URL=...`, `QDRANT_API_KEY=...`
   - `FRONTEND_URL=https://resumelens-teal.vercel.app`
   - Expose port **`8080`** under **Settings → Networking**.
3. **Frontend (Vercel):** Deploy from `frontend/` (Vite preset) with `VITE_API_URL=https://<your-railway-domain>/api`.

---

## Roadmap

- [x] Filter retrieval by `doc_id` with `localStorage` session isolation
- [x] Upload validation (PDF only, max 5 MB, empty/scanned PDF rejection)
- [x] Dedicated `/api/improve` with deterministic 100-pt rubric (including ATS parseability)
- [x] Persistent Qdrant document store with 24h TTL and `Delete my data`
- [x] `slowapi` per-IP rate limiting and daily global LLM cap
- [x] 1-click sample resume (`sample_resume.pdf`) and cold-start health banner
- [ ] Clickable chunk citations (show exact retrieved text & similarity score under chat replies)
- [ ] Expanded skills taxonomy + years-of-experience matching in JD Match
- [ ] Evaluation harness with sample resume/JD pairs in GitHub Actions CI
