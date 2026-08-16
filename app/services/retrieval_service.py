from sqlalchemy.orm import Session

from app.adapters.voyage_client import embed_query
from app.core.config import settings
from app.cruds.document import search_similar_chunks
from app.schemas.chat import RetrievedChunk


def retrieve_context(db: Session, query: str) -> tuple[str, list[RetrievedChunk]]:
    """Embed the query, run a semantic search, and return a prompt-ready
    context string plus the structured sources used to build it."""
    query_embedding = embed_query(query)
    results = search_similar_chunks(db, query_embedding, top_k=settings.TOP_K_CHUNKS)

    sources = [
        RetrievedChunk(
            document_title=chunk.document.title,
            content=chunk.content,
            similarity=round(similarity, 4),
        )
        for chunk, similarity in results
    ]

    context = "\n\n---\n\n".join(
        f"[{source.document_title}]\n{source.content}" for source in sources
    )
    return context, sources
