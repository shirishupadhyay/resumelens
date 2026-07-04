from fastapi import FastAPI

from app.core.config import (
    APP_NAME,
    APP_VERSION,
    DESCRIPTION,
)

app = FastAPI(
    title=APP_NAME,
    version=APP_VERSION,
    description=DESCRIPTION,
)
@app.get("/")
def home():
    return {
        "message": "🚀 CareerGPT Backend Running Successfully"
    }
