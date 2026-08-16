import uuid
from unittest.mock import MagicMock, patch

from app.models.enums import MessageRoleEnum
from app.schemas.chat import ChatRequest
from app.services.chat_service import handle_chat_message


def test_out_of_hours_skips_retrieval_and_llm_calls():
    db = MagicMock()
    conversation = MagicMock(id=uuid.uuid4())
    request = ChatRequest(session_id="visitor-1", message="Are you open right now?")

    with (
        patch("app.services.chat_service.get_or_create_conversation", return_value=conversation),
        patch("app.services.chat_service.is_within_business_hours", return_value=False),
        patch("app.services.chat_service.add_message") as mock_add_message,
        patch("app.services.chat_service.retrieve_context") as mock_retrieve,
        patch("app.services.chat_service.generate_reply") as mock_generate,
    ):
        response = handle_chat_message(db, request)

    # The whole point of the gate: no embedding call, no LLM call outside hours.
    mock_retrieve.assert_not_called()
    mock_generate.assert_not_called()

    # The user's message is still recorded for follow-up.
    mock_add_message.assert_called_once_with(db, conversation.id, MessageRoleEnum.USER, request.message)
    db.commit.assert_called_once()

    assert response.available is False
    assert response.conversation_id == conversation.id
    assert response.sources == []


def test_in_hours_runs_retrieval_and_generation():
    db = MagicMock()
    conversation = MagicMock(id=uuid.uuid4())
    request = ChatRequest(session_id="visitor-1", message="What are your hours?")

    with (
        patch("app.services.chat_service.get_or_create_conversation", return_value=conversation),
        patch("app.services.chat_service.is_within_business_hours", return_value=True),
        patch("app.services.chat_service.retrieve_context", return_value=("retrieved context", [])) as mock_retrieve,
        patch("app.services.chat_service.get_recent_messages", return_value=[]),
        patch("app.services.chat_service.generate_reply", return_value="We're open 10 AM to 7 PM.") as mock_generate,
        patch("app.services.chat_service.add_message") as mock_add_message,
    ):
        response = handle_chat_message(db, request)

    mock_retrieve.assert_called_once_with(db, request.message)
    mock_generate.assert_called_once()

    # Both the user turn and the assistant turn get persisted.
    assert mock_add_message.call_count == 2
    calls = mock_add_message.call_args_list
    assert calls[0].args == (db, conversation.id, MessageRoleEnum.USER, request.message)
    assert calls[1].args == (db, conversation.id, MessageRoleEnum.ASSISTANT, "We're open 10 AM to 7 PM.")
    db.commit.assert_called_once()

    assert response.available is True
    assert response.reply == "We're open 10 AM to 7 PM."
    assert response.conversation_id == conversation.id


def test_in_hours_passes_conversation_history_to_llm():
    db = MagicMock()
    conversation = MagicMock(id=uuid.uuid4())
    request = ChatRequest(session_id="visitor-1", message="Follow-up question")

    prior_message = MagicMock(role=MessageRoleEnum.USER, content="Earlier question")

    with (
        patch("app.services.chat_service.get_or_create_conversation", return_value=conversation),
        patch("app.services.chat_service.is_within_business_hours", return_value=True),
        patch("app.services.chat_service.retrieve_context", return_value=("context", [])),
        patch("app.services.chat_service.get_recent_messages", return_value=[prior_message]),
        patch("app.services.chat_service.generate_reply", return_value="reply") as mock_generate,
        patch("app.services.chat_service.add_message"),
    ):
        handle_chat_message(db, request)

    _, kwargs = mock_generate.call_args
    assert kwargs["history"] == [{"role": "user", "content": "Earlier question"}]
    assert kwargs["user_message"] == "Follow-up question"
