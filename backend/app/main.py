from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import (
    APP_NAME,
    APP_VERSION,
    CORS_ORIGINS,
    DESCRIPTION,
)

from app.api.health import router as health_router
from app.api.upload import router as upload_router
from app.api.query import router as query_router
from app.api.chat import router as chat_router
from app.api.jd import router as jd_router
from app.api.improve import router as improve_router

app = FastAPI(
    title=APP_NAME,
    version=APP_VERSION,
    description=DESCRIPTION,
)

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


@app.get("/")
def home():
    return {
        "message": "Resume Lens Backend Running 🚀",
    }
