from unittest.mock import MagicMock, patch

from app.services.embedding_service import ingest_document


def test_ingest_document_chunks_embeds_and_persists():
    db = MagicMock()
    fake_document = MagicMock(id="doc-1")

    with (
        patch("app.services.embedding_service.create_document", return_value=fake_document) as mock_create_doc,
        patch("app.services.embedding_service.chunk_text", return_value=["chunk one", "chunk two"]) as mock_chunk,
        patch("app.services.embedding_service.embed_documents", return_value=[[0.1], [0.2]]) as mock_embed,
        patch("app.services.embedding_service.create_chunks") as mock_create_chunks,
    ):
        result = ingest_document(db, title="Title", content="Some content", source="manual")

    mock_create_doc.assert_called_once_with(db, title="Title", source="manual")
    mock_chunk.assert_called_once_with("Some content")
    mock_embed.assert_called_once_with(["chunk one", "chunk two"])
    mock_create_chunks.assert_called_once_with(
        db, document_id="doc-1", contents=["chunk one", "chunk two"], embeddings=[[0.1], [0.2]]
    )
    db.commit.assert_called_once()
    db.refresh.assert_called_once_with(fake_document)
    assert result is fake_document


def test_ingest_document_skips_embedding_when_content_has_no_chunks():
    db = MagicMock()
    fake_document = MagicMock(id="doc-2")

    with (
        patch("app.services.embedding_service.create_document", return_value=fake_document),
        patch("app.services.embedding_service.chunk_text", return_value=[]),
        patch("app.services.embedding_service.embed_documents") as mock_embed,
        patch("app.services.embedding_service.create_chunks") as mock_create_chunks,
    ):
        ingest_document(db, title="Empty", content="", source=None)

    mock_embed.assert_not_called()
    mock_create_chunks.assert_not_called()
    db.commit.assert_called_once()
