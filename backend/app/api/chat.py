from fastapi import APIRouter
from app.models.request_models import QueryRequest
from app.services.retrieval_service import retrieval_service
from app.services.prompt_service import build_prompt, is_small_talk
from app.services.llm_service import llm_service

router = APIRouter()


@router.post("/chat")
async def chat(request: QueryRequest):
    chunks = (
        []
        if is_small_talk(request.question)
        else retrieval_service.retrieve(
            request.question,
            doc_id=request.doc_id,
            filename=request.filename,
        )
    )
    prompt = build_prompt(request.question, chunks)
    answer = llm_service.generate(prompt)

    return {
        "question": request.question,
        "answer": answer,
        "sources": [chunk["source"] for chunk in chunks],
        "doc_id": chunks[0].get("doc_id") if chunks else request.doc_id,
    }
