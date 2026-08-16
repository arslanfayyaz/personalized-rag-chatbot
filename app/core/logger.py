import logging

from app.core.config import settings

logger = logging.getLogger("rag_chatbot")
logger.setLevel(logging.DEBUG if settings.ENVIRONMENT == "dev" else logging.INFO)

if not logger.handlers:
    handler = logging.StreamHandler()
    handler.setFormatter(
        logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s")
    )
    logger.addHandler(handler)
