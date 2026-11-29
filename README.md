# Search API

Search API is a REST service for searching across users (clients) and the documents they own. You can register users, attach documents to them, and run a single text query that searches both entities at once:

- **Users (clients)** — the query is matched as a case-insensitive substring against the user's stored fields: first name, last name, email, description, and social links.
- **Documents** — the query is converted into an embedding and matched against document content using semantic (vector) similarity in Qdrant.

Search results combine matches from both sources into one list, where every result is tagged with its entity type (`client` or `document`).

## Requirements

- Docker and Docker Compose
- uv
- Python 3.13 or newer

## Setup

### General
Start the project with the setup script for your operating system:

| System | Script |
|--------|--------|
| Windows | `start.bat` |
| Linux / macOS | `start.sh` |

When the script finishes, the API is available at `http://localhost:8000`. Interactive API documentation is available at `http://localhost:8000/docs`.

<details>
<summary>Script description</summary>

1. Verifies that `docker compose` and `uv` are installed.
2. Creates the Python virtual environment (`.venv`) and installs dependencies with `uv sync --frozen`.
3. Starts all services with `docker compose up --build -d`:
   - API on `http://localhost:8000`
   - PostgreSQL on `localhost:5432`
   - Qdrant on `http://localhost:6333`
   - Ollama on `http://localhost:11434`
4. Applies database migrations with Alembic (`alembic upgrade head`).
5. Creates the Qdrant collection used for document search.
6. Pulls the Ollama embedding model `qwen3-embedding:0.6b`.
</details>

### For development
In order to use dev deps, you will need to run
```bash
uv sync --group dev
```

## Tech stack

- Python 3.13 or newer
- [uv](https://github.com/astral-sh/uv) — package and virtual environment manager
- FastAPI — web framework
- Granian — ASGI application server
- PostgreSQL — client and document storage (SQLAlchemy, Alembic migrations)
- Qdrant — vector database for document semantic search
- Ollama — text embeddings (model `qwen3-embedding:0.6b`)

## Project structure

The main application code lives in the `search_api` folder:

```
search_api/
├── api/             # HTTP route handlers (clients, documents, search)
├── connectors/      # ASGI application wiring and application lifespan
├── db/              # Data layer: PostgreSQL core (SQLAlchemy, Alembic migrations) and Qdrant vector store
├── llm/             # Embedding provider abstractions (Ollama)
├── search/          # Search policies: substring client search, semantic document search, and merged results
├── storage/         # Storage abstractions and implementations for clients and documents
├── ...
└── main.py          # Application entry point (Granian server)
```

## API examples

All examples assume the API is running at `http://localhost:8000`.

### 1. Create a user

```bash
curl -X POST http://localhost:8000/clients \
  -H "Content-Type: application/json" \
  -d '{
    "first_name": "Alice",
    "last_name": "Morgan",
    "email": "alice.morgan@example.com",
    "description": "Preparing the quarterly financial report",
    "social_links": ["https://github.com/alicemorgan"]
  }'
```

Response (201 Created):

```json
{
  "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "first_name": "Alice",
  "last_name": "Morgan",
  "email": "alice.morgan@example.com",
  "description": "Preparing the quarterly financial report",
  "social_links": ["https://github.com/alicemorgan"]
}
```

### 2. Create a document for that user

Replace `<client-id>` with the `id` value returned in the previous step:

```bash
curl -X POST http://localhost:8000/clients/<client-id>/documents \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Q3 Quarterly Report",
    "content": "This quarterly financial report summarizes revenue, expenses, and growth for the third quarter."
  }'
```

Response (201 Created):

```json
{
  "id": "b2c3d4e5-f6a7-8901-bcde-234567890123",
  "client_id": "<client-id>",
  "title": "Q3 Quarterly Report",
  "content": "This quarterly financial report summarizes revenue, expenses, and growth for the third quarter.",
  "created_at": "2026-01-01T00:00:00"
}
```

### 3. Search for the user and the document

Search text is matched against users by substring and against documents by semantic similarity. The query `quarterly` matches the user's description and the document's content, so both are returned:

```bash
curl -X POST "http://localhost:8000/search?q=quarterly"
```

Response (200 OK):

```json
[
  {
    "entity_type": "client",
    "entity": {
      "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
      "first_name": "Alice",
      "last_name": "Morgan",
      "email": "alice.morgan@example.com",
      "description": "Preparing the quarterly financial report",
      "social_links": ["https://github.com/alicemorgan"]
    }
  },
  {
    "entity_type": "document",
    "entity": {
      "id": "b2c3d4e5-f6a7-8901-bcde-234567890123",
      "client_id": "<client-id>",
      "title": "Q3 Quarterly Report",
      "content": "This quarterly financial report summarizes revenue, expenses, and growth for the third quarter.",
      "created_at": "2026-01-01T00:00:00"
    }
  }
]
```

The search text is passed as a query string parameter (`q`), not as a JSON request body.

Note: Depending on the configured similarity thresholds and the embedding model in use, the set of returned documents may vary between searches. Adjusting the threshold or changing the model can make results broader or narrower.
