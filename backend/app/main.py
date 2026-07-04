from fastapi import FastAPI

from app.core.config import (
    APP_NAME,
    APP_VERSION,
    DESCRIPTION
)

from app.api.upload import router as upload_router
from app.api.query import router as query_router
from app.api.chat import router as chat_router

app = FastAPI(
    title=APP_NAME,
    version=APP_VERSION,
    description=DESCRIPTION
)

app.include_router(upload_router)
app.include_router(query_router)
app.include_router(chat_router)


@app.get("/")
def home():
    return {
        "message": "CareerGPT Backend Running 🚀"
    }
