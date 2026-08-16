import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.document import Document, DocumentChunk


def create_document(db: Session, title: str, source: str | None) -> Document:
    document = Document(title=title, source=source)
    db.add(document)
    db.flush()
    return document


def create_chunks(
    db: Session, document_id: uuid.UUID, contents: list[str], embeddings: list[list[float]]
) -> list[DocumentChunk]:
    chunks = [
        DocumentChunk(
            document_id=document_id,
            chunk_index=index,
            content=content,
            embedding=embedding,
        )
        for index, (content, embedding) in enumerate(zip(contents, embeddings))
    ]
    db.add_all(chunks)
    db.flush()
    return chunks


def get_document(db: Session, document_id: uuid.UUID) -> Document | None:
    return db.execute(select(Document).where(Document.id == document_id)).scalar_one_or_none()


def search_similar_chunks(db: Session, query_embedding: list[float], top_k: int) -> list[tuple[DocumentChunk, float]]:
    """Nearest-neighbor search over chunk embeddings using pgvector cosine distance.

    Returns (chunk, similarity) pairs, most similar first. Similarity is
    1 - cosine_distance, so 1.0 is an exact match and 0.0 is orthogonal.
    """
    distance = DocumentChunk.embedding.cosine_distance(query_embedding)
    rows = db.execute(
        select(DocumentChunk, distance.label("distance"))
        .order_by(distance)
        .limit(top_k)
    ).all()
    return [(chunk, 1 - dist) for chunk, dist in rows]
