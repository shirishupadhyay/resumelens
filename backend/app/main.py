from fastapi import FastAPI

from app.api.upload import router as upload_router
from app.api.query import router as query_router

from app.core.config import (
    APP_NAME,
    APP_VERSION,
    DESCRIPTION
)

app = FastAPI(

    title=APP_NAME,

    version=APP_VERSION,

    description=DESCRIPTION

)

app.include_router(upload_router)
app.include_router(query_router)


@app.get("/")
def home():

    return {

        "message": "CareerGPT Backend Running 🚀"

    }
