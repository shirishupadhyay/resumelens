from fastapi import APIRouter

from app.models.request_models import QueryRequest

from app.services.retrieval_service import retrieval_service
from app.services.prompt_service import build_prompt
from app.services.llm_service import llm_service


router = APIRouter()


@router.post("/chat")
async def chat(
    request: QueryRequest
):

    chunks = retrieval_service.retrieve(
        request.question
    )

    prompt = build_prompt(
        request.question,
        chunks
    )

    answer = llm_service.generate(
        prompt
    )

    return {

        "question": request.question,

        "answer": answer,

        "sources": [
            chunk["source"]
            for chunk in chunks
        ]
    }
