from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from app.core.config import (
    APP_NAME,
    APP_VERSION,
    CORS_ORIGINS,
    DESCRIPTION,
)
from app.core.rate_limit import DailyQuotaExceededError, limiter

from app.api.health import router as health_router
from app.api.upload import router as upload_router
from app.api.query import router as query_router
from app.api.chat import router as chat_router
from app.api.jd import router as jd_router
from app.api.improve import router as improve_router
from app.api.document import router as document_router

app = FastAPI(
    title=APP_NAME,
    version=APP_VERSION,
    description=DESCRIPTION,
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)


@app.exception_handler(DailyQuotaExceededError)
async def daily_quota_exception_handler(
    request: Request, exc: DailyQuotaExceededError
):
    return JSONResponse(status_code=429, content={"detail": str(exc)})


app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router, prefix="/api")
app.include_router(upload_router, prefix="/api")
app.include_router(query_router, prefix="/api")
app.include_router(chat_router, prefix="/api")
app.include_router(jd_router, prefix="/api")
app.include_router(improve_router, prefix="/api")
app.include_router(document_router, prefix="/api")


@app.get("/")
def home():
    return {
        "message": "Resume Lens Backend Running 🚀",
    }
