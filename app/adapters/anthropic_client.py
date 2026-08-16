import anthropic
from tenacity import retry, stop_after_attempt, wait_exponential

from app.core.config import settings

_client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)

SYSTEM_PROMPT = (
    "You are a helpful, professional support assistant for this business. "
    "Answer the user's question using ONLY the context provided below. "
    "If the context does not contain the answer, say you don't have that "
    "information and offer to connect them with a human. Keep responses "
    "concise and friendly.\n\n"
    "Context:\n{context}"
)


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=8))
def generate_reply(context: str, history: list[dict], user_message: str) -> str:
    """Call Claude with retrieved context, prior turns, and the new user message."""
    messages = [*history, {"role": "user", "content": user_message}]

    response = _client.messages.create(
        model=settings.CHAT_MODEL,
        max_tokens=1024,
        system=SYSTEM_PROMPT.format(context=context or "No relevant context found."),
        messages=messages,
    )
    return "".join(block.text for block in response.content if block.type == "text")
