import voyageai
from tenacity import retry, stop_after_attempt, wait_exponential

from app.core.config import settings

_client = voyageai.Client(api_key=settings.VOYAGE_API_KEY)


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=8))
def embed_texts(texts: list[str], input_type: str) -> list[list[float]]:
    """Embed a batch of texts. `input_type` is 'document' when embedding chunks
    at ingest time, or 'query' when embedding a user's question."""
    result = _client.embed(
        texts,
        model=settings.EMBEDDING_MODEL,
        input_type=input_type,
    )
    return result.embeddings


def embed_query(text: str) -> list[float]:
    return embed_texts([text], input_type="query")[0]


def embed_documents(texts: list[str]) -> list[list[float]]:
    return embed_texts(texts, input_type="document")
