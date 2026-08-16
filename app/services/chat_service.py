from sqlalchemy.orm import Session

from app.adapters.anthropic_client import generate_reply
from app.core.config import settings
from app.cruds.conversation import add_message, get_or_create_conversation, get_recent_messages
from app.models.enums import MessageRoleEnum
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.business_hours import is_within_business_hours
from app.services.retrieval_service import retrieve_context


def handle_chat_message(db: Session, request: ChatRequest) -> ChatResponse:
    conversation = get_or_create_conversation(
        db, session_id=request.session_id, conversation_id=request.conversation_id
    )

    if not is_within_business_hours():
        add_message(db, conversation.id, MessageRoleEnum.USER, request.message)
        db.commit()

        return ChatResponse(
            conversation_id=conversation.id,
            reply=settings.OUT_OF_HOURS_MESSAGE,
            available=False,
        )

    context, sources = retrieve_context(db, request.message)

    history = [
        {"role": message.role.value, "content": message.content}
        for message in get_recent_messages(db, conversation.id, limit=settings.MAX_HISTORY_MESSAGES)
    ]

    reply = generate_reply(context=context, history=history, user_message=request.message)

    add_message(db, conversation.id, MessageRoleEnum.USER, request.message)
    add_message(db, conversation.id, MessageRoleEnum.ASSISTANT, reply)
    db.commit()

    return ChatResponse(
        conversation_id=conversation.id,
        reply=reply,
        available=True,
        sources=sources,
    )
