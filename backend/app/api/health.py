from fastapi import APIRouter

from app.core.config import APP_ENV, LLM_PROVIDER

router = APIRouter()


@router.get("/health")
def health():
    return {
        "status": "ok",
        "service": "Resume Lens",
        "env": APP_ENV,
        "llm_provider": LLM_PROVIDER,
    }
