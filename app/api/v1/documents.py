from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.document import DocumentIn, DocumentOut
from app.services.embedding_service import ingest_document

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("", response_model=DocumentOut, status_code=201)
def create_document(payload: DocumentIn, db: Session = Depends(get_db)) -> DocumentOut:
    """Ingest a document: chunk its content, embed each chunk via Voyage AI,
    and store it in pgvector for later semantic retrieval."""
    document = ingest_document(db, title=payload.title, content=payload.content, source=payload.source)
    return DocumentOut(
        id=document.id,
        title=document.title,
        source=document.source,
        chunk_count=len(document.chunks),
        created_at=document.created_at,
    )
