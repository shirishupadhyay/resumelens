# Resume Lens

A retrieval-augmented AI agent that answers questions about your resume, reviews it against best practices, and matches it against a job description — grounded entirely in your own document, not hallucinated.

Upload a resume once. Then:
- **Ask it anything** — "what have I done with ML?", "do I have leadership experience?" — answered only from retrieved chunks of your latest uploaded resume (`doc_id` scoped).
- **Get a structured review** — section-by-section suggestions, scored and prioritized by severity (`POST /api/improve`).
- **Match it against a job description** — a deterministic skill-overlap score plus LLM-generated suggestions on how to reframe your experience toward the JD's language (`POST /api/jd/analyze`).

Built to explore what a genuinely production-minded RAG pipeline looks like: grounded generation, deterministic checks backing up the LLM (not replacing it), structured output validation, and a UI that shows its work.

## Demo

<!-- Record a short screen capture of uploading a PDF, asking a question, and running JD Match, save it as docs/demo.gif, and uncomment below: -->
<!-- ![Resume Lens Demo](docs/demo.gif) -->
> _Add a short screen-recorded GIF at `docs/demo.gif` after deploying._

## How it works

```
PDF upload (<= 5 MB, text-validated) → chunking → embeddings → Qdrant (doc_id scoped)
                                                                      │
                                      ┌───────────────────────────────┼───────────────────────────────┐
                                      ▼                               ▼                               ▼
                                 Resume Chat                   Resume Improve                   Resume vs JD
                             (retrieved chunks)          (resume + best-practice KB)      (resume + JD + deterministic
                                                                                           skill-match, computed in code,
                                                                                           not the LLM)
                                      │                               │                               │
                                      └───────────────────────────────┴───────────────────────────────┘
                                                                      ▼
                                                               LLM (grounded prompt)
                                                                      ▼
                                                                  Response
```

Key design decisions:
- **Per-upload `doc_id` isolation.** Every PDF upload gets a unique `doc_id`, and retrieval defaults to the latest uploaded document so previous uploads never leak into answers.
- **Skill matching is deterministic, not LLM-guessed.** A resume/JD are compared via keyword extraction against a skills taxonomy in code; the LLM explains and reframes gaps but never overrides the computed score.
- **Every prompt is grounded.** System prompts explicitly forbid inventing experience or skills not present in the retrieved context, and instruct the model to say so plainly when information isn't available.
- **Structured output where it matters.** Resume Improve and JD Match return validated JSON so the frontend can render scores, severity-tagged suggestions, and skill pills reliably instead of parsing free text.

## Tech stack

**Backend** — FastAPI · Qdrant (local Docker or Qdrant Cloud) · sentence embeddings (`BAAI/bge-small-en-v1.5`) · Groq / Hugging Face LLM API · Pydantic

**Frontend** — React + Vite · Tailwind CSS · `react-markdown` · axios

## Project structure

```
resumelens/
├── dev.sh                        # One-command local dev launcher (Qdrant + backend + frontend)
├── docker-compose.yml            # Full-stack Docker setup (qdrant + backend + frontend)
├── backend/
│   ├── Dockerfile
│   ├── .env.example
│   ├── requirements.txt
│   └── app/
│       ├── api/                  # upload, query, chat, jd, improve, health
│       ├── services/             # ingest, retrieval, embedding, skill extraction, improve, jd, llm
│       ├── prompts/              # system prompts per mode (chat, improve, JD match)
│       ├── models/               # request/response Pydantic models
│       ├── core/                 # config (env, CORS, upload limits), document store
│       ├── db/                   # Qdrant client wrapper (local & Qdrant Cloud)
│       └── main.py
└── frontend/
    ├── Dockerfile
    ├── nginx.conf
    ├── vercel.json
    ├── .env.example
    ├── package.json
    └── src/
        ├── pages/Home.jsx        # main workspace (explorer + chat console)
        ├── components/
        │   ├── layout/           # Navbar, ExplorerSidebar
        │   └── chat/             # Message, ChatInput, JDResultCard, ImproveResultCard
        └── services/api.js       # backend API client (uses VITE_API_URL)
```

## Getting started (Local)

### Prerequisites
- Python 3.12+
- Node.js 18+
- Docker (for local Qdrant) or a Qdrant Cloud cluster
- A Groq or Hugging Face API key

### Quick start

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

### Run with Docker Compose

```bash
cp backend/.env.example backend/.env   # set GROQ_API_KEY / HF_API_KEY
docker compose up --build
```
Frontend will be served at `http://localhost` (proxying `/api` to the backend container).

## API overview

| Endpoint | Method | Purpose |
|---|---|---|
| `/api/health` | GET | Service health check |
| `/api/upload` | POST | Upload a PDF resume (PDF only, max 5 MB, text check), chunk, embed, and index with `doc_id` |
| `/api/chat` | POST | Ask a question about the latest (or specified `doc_id`) resume |
| `/api/query` | POST | Direct retrieval query against indexed chunks (scoped by `doc_id`) |
| `/api/improve` | POST | Structured resume review with overall score and severity-tagged suggestions |
| `/api/jd/analyze` | POST | Compare the resume against a pasted job description |

Full request/response schemas are available at `/docs` once the backend is running.

## Cloud deployment

1. **Vector Store — Qdrant Cloud**: Create a free cluster and copy its URL and API key.
2. **Backend — Render or Railway** (using `backend/Dockerfile`, root directory `backend`):
   - `LLM_PROVIDER=groq` and `GROQ_API_KEY=...` (or `huggingface` + `HF_API_KEY`)
   - `QDRANT_URL=https://<your-cluster>.cloud.qdrant.io`
   - `QDRANT_API_KEY=<your-qdrant-api-key>`
   - `CORS_ORIGINS=https://<your-frontend>.vercel.app`
3. **Frontend — Vercel** (root directory `frontend`):
   - Framework preset: Vite (`npm run build`, output `dist`)
   - `VITE_API_URL=https://<your-backend>.onrender.com/api`

## Roadmap

- [x] Filter retrieval by `doc_id` so newly uploaded resumes never mix with previous uploads
- [x] Upload validation (PDF only, max 5 MB, empty/scanned PDF rejection)
- [x] Dedicated `/api/improve` endpoint and Docker Compose setup
- [ ] Persist the document store (currently in-memory, resets on server restart)
- [ ] Evaluation harness — sample resume/JD pairs with expected outcomes, for regression-testing prompt changes
- [ ] Rate limiting for public deployment

## License

MIT
