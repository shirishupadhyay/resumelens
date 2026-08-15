# CareerGPT

A retrieval-augmented AI agent that answers questions about your resume, reviews it against best practices, and matches it against a job description — grounded entirely in your own document, not hallucinated.

Upload a resume once. Then:
- **Ask it anything** — "what have I done with ML?", "do I have leadership experience?" — answered only from retrieved chunks of your resume.
- **Get a structured review** — section-by-section suggestions, scored and prioritized by severity.
- **Match it against a job description** — a deterministic skill-overlap score plus LLM-generated suggestions on how to reframe your experience toward the JD's language.

Built to explore what a genuinely production-minded RAG pipeline looks like: grounded generation, deterministic checks backing up the LLM (not replacing it), structured output validation, and a UI that shows its work.

## How it works

```
PDF upload → text extraction → chunking → embeddings → Qdrant (vector store)
                                                              │
                                    ┌─────────────────────────┼─────────────────────────┐
                                    ▼                          ▼                         ▼
                              Resume Chat              Resume Improve             Resume vs JD
                          (retrieved chunks)       (resume + best-practice KB)  (resume + JD + deterministic
                                                                                   skill-match, computed in code,
                                                                                   not the LLM)
                                    │                          │                         │
                                    └──────────────┬───────────┴─────────────────────────┘
                                                    ▼
                                             LLM (grounded prompt)
                                                    ▼
                                                Response
```

Key design decisions:
- **Skill matching is deterministic, not LLM-guessed.** A resume/JD are compared via keyword extraction against a skills taxonomy in code; the LLM explains and reframes gaps but never overrides the computed score.
- **Every prompt is grounded.** System prompts explicitly forbid inventing experience or skills not present in the retrieved context, and instruct the model to say so plainly when information isn't available.
- **Structured output where it matters.** Resume Improve and JD Match return validated JSON (Pydantic-checked) so the frontend can render scores, severity-tagged suggestions, and skill pills reliably instead of parsing free text.

## Tech stack

**Backend** — FastAPI · Qdrant (vector store) · sentence embeddings · LLM API (grounded prompting) · Pydantic (request/response validation)

**Frontend** — React + Vite · Tailwind CSS · axios

## Project structure

```
careergpt/
├── backend/
│   ├── app/
│   │   ├── api/              # route handlers: upload, query, chat, jd
│   │   ├── services/         # ingest, retrieval, embedding, skill extraction, LLM calls
│   │   ├── prompts/          # system prompts per mode (chat, improve, JD match)
│   │   ├── models/           # request/response Pydantic models
│   │   ├── core/             # config, in-memory document store
│   │   ├── db/                # Qdrant client wrapper
│   │   └── main.py
│   └── requirements.txt
└── frontend/
    ├── src/
    │   ├── pages/Home.jsx    # main chat + JD match UI
    │   ├── components/
    │   └── services/api.js   # backend API client
    └── package.json
```

## Getting started

### Prerequisites
- Python 3.12+
- Node.js 18+
- A running Qdrant instance (local via Docker, or Qdrant Cloud)
- An LLM API key (set in backend environment config)

### Backend

```bash
cd backend
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

# set environment variables — LLM API key, Qdrant host/port, etc.
cp .env.example .env            # then fill in values

uvicorn app.main:app --reload
```

Backend runs at `http://localhost:8000`. Interactive API docs at `http://localhost:8000/docs`.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at `http://localhost:5173` (Vite default) and proxies `/api` requests to the backend — see `vite.config.js`.

### Qdrant (if running locally)

```bash
docker run -p 6333:6333 qdrant/qdrant
```

## API overview

| Endpoint | Method | Purpose |
|---|---|---|
| `/api/upload` | POST | Upload a PDF resume, extract + chunk + embed + index it |
| `/api/chat` | POST | Ask a question about the uploaded resume |
| `/api/query` | POST | Direct retrieval query against indexed documents |
| `/api/jd/analyze` | POST | Compare the resume against a pasted job description |

Full request/response schemas are available at `/docs` once the backend is running.

## Roadmap

- [ ] Filter retrieval by document/session so multiple uploaded resumes don't mix in search results
- [ ] Persist the document store (currently in-memory, resets on server restart)
- [ ] Evaluation harness — sample resume/JD pairs with expected outcomes, for regression-testing prompt changes
- [ ] Rate limiting and stricter CORS origins for production deployment
- [ ] Dockerized deployment (backend + frontend + Qdrant via docker-compose)

## License

MIT
