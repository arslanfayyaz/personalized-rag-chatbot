import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.conversation import Conversation, Message
from app.models.enums import MessageRoleEnum


def get_or_create_conversation(
    db: Session, session_id: str, conversation_id: uuid.UUID | None
) -> Conversation:

    if conversation_id is not None:
        conversation = db.execute(
            select(Conversation).where(Conversation.id == conversation_id)
        ).scalar_one_or_none()

        if conversation is not None:
            return conversation

    conversation = Conversation(session_id=session_id)
    db.add(conversation)
    db.flush()

    return conversation


def get_recent_messages(db: Session, conversation_id: uuid.UUID, limit: int) -> list[Message]:
    messages = db.execute(
        select(Message)
        .where(Message.conversation_id == conversation_id)
        .order_by(Message.created_at.desc())
        .limit(limit)
    ).scalars().all()
    return list(reversed(messages))


def add_message(db: Session, conversation_id: uuid.UUID, role: MessageRoleEnum, content: str) -> Message:
    message = Message(conversation_id=conversation_id, role=role, content=content)
    db.add(message)
    db.flush()
    return message
