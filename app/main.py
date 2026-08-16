from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware

from app.api.v1 import v1_router
from app.core.config import settings
from app.core.logger import logger

app = FastAPI(title="RAG Chatbot", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(v1_router)


@app.on_event("startup")
async def on_startup() -> None:
    logger.info("RAG Chatbot starting up in %s mode", settings.ENVIRONMENT)


@app.get("/health", tags=["health"])
def health_check() -> dict:
    return {"status": "ok"}
