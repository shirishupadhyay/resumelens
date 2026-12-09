# Resume Lens

A retrieval-augmented AI app that answers questions about your resume, reviews it against best practices, and matches it against a job description. Every answer is grounded in your own document rather than invented by the model.

**Live demo:** _add link after deploying_

Upload a resume, then:

- **Ask it anything**, such as "what have I done with ML?" or "do I have leadership experience?". Answers come only from retrieved chunks of your uploaded resume, scoped by `doc_id`.
- **Get a structured review.** Section-by-section suggestions, scored and prioritized by severity (`POST /api/improve`).
- **Match it against a job description.** A deterministic skill-overlap score plus LLM-generated suggestions on how to reframe your experience toward the JD's language (`POST /api/jd/analyze`).

The project explores what a production-minded RAG pipeline looks like: grounded generation, deterministic checks backing up the LLM (not replacing it), and validated structured output.

## Demo

![Resume Lens demo](docs/demo.gif)

## How it works

```
PDF upload (<= 5 MB, text-validated) -> chunking -> embeddings -> Qdrant (doc_id scoped)
                                                                      |
                                      +-------------------------------+-------------------------------+
                                      v                               v                               v
                                 Resume Chat                   Resume Improve                   Resume vs JD
                             (retrieved chunks)          (resume + best-practice KB)      (resume + JD + skill match
                                                                                           computed in code, not by
                                                                                           the LLM)
                                      |                               |                               |
                                      +-------------------------------+-------------------------------+
                                                                      v
                                                          LLM (grounded prompt)
                                                                      v
                                                                  Response
```

### Design decisions

- **Per-upload `doc_id` isolation.** Every upload gets a unique `doc_id`, stored on each chunk. Retrieval filters on it, so different resumes never mix in search results.
- **Skill matching is deterministic.** Resume and JD are compared by keyword extraction against a skills taxonomy in code. The LLM explains and reframes gaps but never overrides the computed score.
- **Grounded prompts.** System prompts forbid inventing experience or skills that aren't in the retrieved context, and tell the model to say so when information is missing.
- **Structured output where it matters.** Improve and JD Match return validated JSON, so the frontend can reliably render scores, severity tags, and skill pills.

## Tech stack

**Backend:** FastAPI, Qdrant (local Docker or Qdrant Cloud), sentence embeddings (`BAAI/bge-small-en-v1.5`), Groq / Hugging Face LLM API, Pydantic

**Frontend:** React, Vite, Tailwind CSS, `react-markdown`, axios

## Project structure

```
resumelens/
├── dev.sh                        # One-command local dev launcher (Qdrant + backend + frontend)
├── docker-compose.yml            # Full-stack Docker setup (qdrant + backend + frontend)
├── LICENSE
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
│       ├── db/                   # Qdrant client wrapper (local and Qdrant Cloud)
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

## Getting started (local)

### Prerequisites

- Python 3.12+
- Node.js 18+
- Docker (for local Qdrant) or a Qdrant Cloud cluster
- A Groq or Hugging Face API key

### Option 1: dev script

1. Configure the backend environment:
   ```bash
   cp backend/.env.example backend/.env
   # fill in GROQ_API_KEY (or HF_API_KEY)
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

The frontend is served at `http://localhost` and proxies `/api` to the backend container.

## API overview

| Endpoint | Method | Purpose |
|---|---|---|
| `/api/health` | GET | Service health check |
| `/api/upload` | POST | Upload a PDF resume (PDF only, max 5 MB, text check), then chunk, embed, and index it with a `doc_id` |
| `/api/chat` | POST | Ask a question about a resume (pass `doc_id`) |
| `/api/query` | POST | Direct retrieval query against indexed chunks, scoped by `doc_id` |
| `/api/improve` | POST | Structured resume review with overall score and severity-tagged suggestions |
| `/api/jd/analyze` | POST | Compare the resume against a pasted job description |

Full request and response schemas are available at `/docs` once the backend is running.

## Deployment

Deploy in this order, because each step needs a URL from the previous one.

1. **Vector store: Qdrant Cloud.** Create a free cluster and copy its URL and API key.
2. **Backend: Render or Railway** (use `backend/Dockerfile`, root directory `backend`):
   - `LLM_PROVIDER=groq` and `GROQ_API_KEY=...` (or `huggingface` and `HF_API_KEY`)
   - `QDRANT_URL=https://<your-cluster>.cloud.qdrant.io`
   - `QDRANT_API_KEY=<your-qdrant-api-key>`
3. **Frontend: Vercel** (root directory `frontend`):
   - Framework preset: Vite (`npm run build`, output `dist`)
   - `VITE_API_URL=https://<your-backend>.onrender.com/api`
4. **Back on the backend**, set `CORS_ORIGINS=https://<your-frontend>.vercel.app` (no trailing slash) and redeploy.

Notes for free tiers: the backend may sleep after about 15 minutes idle, so the first request can take up to a minute. The embedding model needs a few hundred MB of RAM.

## Known limitations

- The document store is in-memory, so it resets when the server restarts. Vectors stay in Qdrant, but the app asks you to re-upload.
- There is no authentication or per-user storage yet. Each browser session should send its own `doc_id`, and the "latest document" fallback is only meant for local development.
- No rate limiting yet, so a public deployment can be abused.

## Roadmap

- [x] Filter retrieval by `doc_id` so new uploads never mix with previous ones
- [x] Upload validation (PDF only, max 5 MB, empty/scanned PDF rejection)
- [x] Dedicated `/api/improve` endpoint and Docker Compose setup
- [ ] Persist the document store
- [ ] Sample resume button for trying the app without uploading personal data
- [ ] Citations: show which resume chunks support each answer
- [ ] Evaluation harness with sample resume/JD pairs for regression-testing prompt changes
- [ ] Rate limiting for public deployment
