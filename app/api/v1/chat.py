from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.chat_service import handle_chat_message

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("", response_model=ChatResponse)
def send_chat_message(payload: ChatRequest, db: Session = Depends(get_db)) -> ChatResponse:
    """Send a message to the chatbot.

    During business hours this performs semantic retrieval against the
    document store and generates a grounded reply via Claude. Outside
    business hours it returns a fixed unavailability message without
    calling any external API.
    """
    return handle_chat_message(db, payload)
