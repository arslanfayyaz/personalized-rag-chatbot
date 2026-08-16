import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ChatRequest(BaseModel):
    session_id: str = Field(..., min_length=1, description="Client-supplied id identifying the visitor/session")
    message: str = Field(..., min_length=1)
    conversation_id: uuid.UUID | None = Field(
        default=None, description="Existing conversation to continue; omit to start a new one"
    )


class RetrievedChunk(BaseModel):
    document_title: str
    content: str
    similarity: float


class ChatResponse(BaseModel):
    conversation_id: uuid.UUID
    reply: str
    available: bool = Field(
        description="False when the request landed outside business hours; `reply` is then the out-of-hours message"
    )
    sources: list[RetrievedChunk] = Field(default_factory=list)


class MessageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    role: str
    content: str
    created_at: datetime
