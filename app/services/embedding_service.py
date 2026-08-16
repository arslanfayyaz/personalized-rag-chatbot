from sqlalchemy.orm import Session

from app.adapters.voyage_client import embed_documents
from app.cruds.document import create_chunks, create_document
from app.models.document import Document
from app.services.chunking import chunk_text


def ingest_document(db: Session, title: str, content: str, source: str | None) -> Document:
    """Chunk, embed, and persist a document for later retrieval."""
    document = create_document(db, title=title, source=source)

    chunks = chunk_text(content)
    if chunks:
        embeddings = embed_documents(chunks)
        create_chunks(db, document_id=document.id, contents=chunks, embeddings=embeddings)

    db.commit()
    db.refresh(document)
    return document
