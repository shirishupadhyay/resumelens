from fastapi import APIRouter

from app.models.request_models import QueryRequest
from app.models.response_models import QueryResponse

from app.services.retrieval_service import retrieval_service


router = APIRouter()


@router.post(
    "/query",
    response_model=QueryResponse
)
async def query_document(
    request: QueryRequest
):

    results = retrieval_service.retrieve(
        request.question
    )

    return QueryResponse(
        question=request.question,
        results=results
    )
