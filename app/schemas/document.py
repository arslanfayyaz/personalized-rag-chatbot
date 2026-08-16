import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class DocumentIn(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    content: str = Field(..., min_length=1)
    source: str | None = None


class DocumentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    title: str
    source: str | None
    chunk_count: int
    created_at: datetime
