import uuid
from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient

from app.db.session import get_db
from app.main import app

client = TestClient(app)


def _override_get_db():
    yield MagicMock()


app.dependency_overrides[get_db] = _override_get_db


def test_health_check():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_chat_endpoint_returns_service_response():
    from app.schemas.chat import ChatResponse

    fake_response = ChatResponse(
        conversation_id=uuid.uuid4(),
        reply="Hello! How can I help?",
        available=True,
        sources=[],
    )

    with patch("app.api.v1.chat.handle_chat_message", return_value=fake_response) as mock_handle:
        response = client.post(
            "/api/v1/chat", json={"session_id": "visitor-1", "message": "Hi there"}
        )

    assert response.status_code == 200
    body = response.json()
    assert body["reply"] == "Hello! How can I help?"
    assert body["available"] is True
    assert body["conversation_id"] == str(fake_response.conversation_id)
    mock_handle.assert_called_once()


def test_chat_endpoint_rejects_empty_message():
    response = client.post("/api/v1/chat", json={"session_id": "visitor-1", "message": ""})

    assert response.status_code == 422


def test_documents_endpoint_ingests_and_returns_summary():
    from datetime import datetime, timezone

    from app.models.document import Document

    fake_document = Document(
        id=uuid.uuid4(), title="FAQ", source="manual", created_at=datetime.now(timezone.utc)
    )
    fake_document.chunks = [MagicMock(), MagicMock(), MagicMock()]

    with patch("app.api.v1.documents.ingest_document", return_value=fake_document) as mock_ingest:
        response = client.post(
            "/api/v1/documents",
            json={"title": "FAQ", "content": "We are open 10am-7pm.", "source": "manual"},
        )

    assert response.status_code == 201
    body = response.json()
    assert body["title"] == "FAQ"
    assert body["chunk_count"] == 3
    mock_ingest.assert_called_once()


def test_documents_endpoint_rejects_empty_content():
    response = client.post(
        "/api/v1/documents", json={"title": "Empty doc", "content": "", "source": None}
    )

    assert response.status_code == 422
