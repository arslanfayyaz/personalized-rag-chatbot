# RAG Chatbot

A standalone, personalized RAG (Retrieval-Augmented Generation) chatbot service.

Ingested documents are chunked and embedded into a Postgres/`pgvector` store. At
query time, the user's message is embedded, the most semantically relevant
chunks are retrieved, and both are passed to Anthropic's Claude to generate a
grounded response. The chatbot only answers during configured business hours;
outside that window it returns a static "currently unavailable" message
without calling the LLM at all.

## Stack

- **API:** FastAPI, Python 3.12+, Pydantic v2
- **Persistence:** PostgreSQL + `pgvector`, SQLAlchemy, Alembic
- **Embeddings:** Voyage AI (`voyage-3`, 1024-dim) — Anthropic's recommended embedding partner (Claude itself has no embeddings endpoint)
- **Generation:** Anthropic Claude

## Folder structure

Mirrors the layered structure used by `lens-backend/services/lenz-backend`:

```
app/
├── api/v1/      # Route definitions (v1_router)
├── models/      # SQLAlchemy ORM models
├── schemas/     # Pydantic request/response schemas
├── cruds/       # Database access layer
├── services/    # Business logic (chunking, retrieval, business-hours gate, orchestration)
├── adapters/    # External API integrations (Anthropic, Voyage AI)
├── core/config.py  # Settings (env var config)
└── db/          # Database connection setup
```

Layered flow: **Routes → Services → CRUDs → Models**, same as `lenz-backend`.

## Setup

```bash
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt

cp .env.template .env   # fill in DB + API keys

# 1. Enable pgvector once per database:
#      CREATE EXTENSION IF NOT EXISTS vector;
# 2. Generate the initial migration (models are already in place):
#      alembic revision --autogenerate -m "init: documents, chunks, conversations, messages"
#    Add `op.execute("CREATE EXTENSION IF NOT EXISTS vector")` at the top of
#    upgrade() if you'd rather have the migration enable the extension itself.
# 3. Apply it:
alembic upgrade head

uvicorn app.main:app --reload --port 8010
```

Docs at `/docs`, health check at `/health`.

## How it works

1. **Ingest** — `POST /api/v1/documents` accepts raw text (title + content).
   The text is chunked (`app/services/chunking.py`), each chunk is embedded via
   Voyage AI (`app/adapters/voyage_client.py`), and stored as a `DocumentChunk`
   row with its vector in `pgvector`.
2. **Chat** — `POST /api/v1/chat`:
   - `app/services/business_hours.py` checks the current time against
     `BUSINESS_HOURS_START_HOUR` / `BUSINESS_HOURS_END_HOUR` /
     `BUSINESS_HOURS_TIMEZONE`. Outside that window, a fixed unavailability
     message is returned immediately — no embedding call, no LLM call.
   - Inside the window, `app/services/retrieval_service.py` embeds the query
     and runs a cosine-distance nearest-neighbor search over `document_chunks`
     (`<=>` operator from `pgvector`) to pull the top-K relevant chunks.
   - `app/services/chat_service.py` assembles the retrieved context + recent
     conversation history into a prompt and calls Claude
     (`app/adapters/anthropic_client.py`) to generate the reply.
   - The user message and assistant reply are persisted to `conversations` /
     `messages` so follow-up turns have history.

## Configuration

See `.env.template` for the full list. Key settings:

| Variable | Purpose |
|---|---|
| `ANTHROPIC_API_KEY` | Claude generation |
| `VOYAGE_API_KEY` | Embeddings |
| `CHAT_MODEL` | Claude model id (default `claude-sonnet-5`) |
| `EMBEDDING_MODEL` | Voyage model id (default `voyage-3`) |
| `TOP_K_CHUNKS` | Number of chunks retrieved per query (default `5`) |
| `BUSINESS_HOURS_START_HOUR` / `BUSINESS_HOURS_END_HOUR` | Hours (24h, local to `BUSINESS_HOURS_TIMEZONE`) during which the bot responds (default `10`–`19`) |
| `BUSINESS_HOURS_TIMEZONE` | IANA timezone name for the hours above (default `America/New_York`) |
| `OUT_OF_HOURS_MESSAGE` | Message returned outside business hours |
