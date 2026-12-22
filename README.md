# Docstruct-QA

Docstruct-QA is a FastAPI-based document question-answering service that uses a LangGraph-powered AI agent and Google Gemini to answer natural-language questions about invoice data processed by [Docstruct](https://github.com/isouvikdas/Docstruct).

It uses **Server-Sent Events (SSE)** to stream responses to clients in real time.

## Features

- **Context-Aware Q&A** — Answer natural-language questions using relevant embedded invoice data as context.
- **AI Agent** — Uses LangGraph and Google Gemini to generate context-grounded answers.
- **Real-Time Streaming** — Streams responses to clients using Server-Sent Events (SSE).

## Tech Stack

- FastAPI
- LangChain / LangGraph
- Server-Sent Events (SSE)
- PostgreSQL + pgvector
- Google Gemini
- JWT Authentication
- Pydantic
- uv

## Project Structure

```text
docstruct-qa/
├── app/
│   ├── api/
│   │   ├── __init__.py
│   │   ├── ask.py
│   │   ├── auth.py
│   │   └── health.py
│   │
│   ├── core/
│   │   ├── auth.py
│   │   ├── db.py
│   │   └── logging.py
│   │
│   ├── rag/
│   │   ├── graph.py
│   │   ├── llm.py
│   │   ├── retriever.py
│   │   └── streaming.py
│   │
│   ├── __init__.py
│   ├── config.py
│   ├── main.py
│   └── schema.py
│
├── .env      ← Create this file
├── .gitignore
├── .python-version
├── pyproject.toml
├── README.md
└── uv.lock
```

## Prerequisites

- **Git** — Required to clone the repository.
- **Docker** — Required if you use Docker to run PostgreSQL with the pgvector extension.
- **uv** — Python package and project manager.
- **Google Gemini API key** — Required for AI-powered question answering.

**Note:** To query existing invoices, PostgreSQL must be running and contain the required invoice embeddings. To upload and process new invoices, the full [Docstruct](https://github.com/isouvikdas/Docstruct) application and its required services must be running.

## Environment Variables

Create a `.env` file in the project root using the following template:

```env
APP_NAME="DocStruct QA"
DEBUG=true

DATABASE_URL=postgresql://<username>:<password>@localhost:5432/<dbname>
COLLECTION_NAME=my_docs

REDIS_URL=redis://localhost:6379/0

SECRET_KEY=<YOUR_DOCSTRUCT_SECRET_KEY>
GOOGLE_API_KEY=<YOUR_GOOGLE_API_KEY>
```

### Configuration Notes

- Update the database username, password, and database name in `DATABASE_URL` to match your Docstruct PostgreSQL configuration.
- Use the same `SECRET_KEY` configured in Docstruct so Docstruct-QA can validate JWTs signed with that key.
- Replace `YOUR_GOOGLE_API_KEY` with your Google Gemini API key.
- Configure `REDIS_URL` to match your Redis instance if Redis is required by your setup.
- Keep your actual `.env` file out of version control. Use `.env.example` as a template.

## Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/isouvikdas/Docstruct-QA.git
cd docstruct-qa
```

### 2. Configure Environment Variables

Create a `.env` file in the project root and populate it with the required values described above.

### 3. Install Dependencies

```bash
uv sync
```

### 4. Authentication

Docstruct-QA uses JWT authentication compatible with [Docstruct](https://github.com/isouvikdas/Docstruct).

1. Start Docstruct and ensure its authentication endpoints are accessible.
2. Register a user through Docstruct using `POST /api/auth/register/user`.
3. Log in using `POST /api/auth/login/` to obtain an access token.
4. Include the access token in the `Authorization` header when calling protected Docstruct-QA endpoints.

```http
Authorization: Bearer <access_token>
```

Access tokens are valid for **360 minutes**. Docstruct-QA must use the same `SECRET_KEY` as Docstruct to validate tokens signed with that key.

### 5. Start the Service

Ensure PostgreSQL with pgvector is running and the database contains the required invoice embeddings.

```bash
uv run fastapi run app/main.py
```

The API will be available at `http://localhost:8000`.

Interactive API documentation: [http://localhost:8000/docs](http://localhost:8000/docs).

## API Endpoints

Base URL: `http://localhost:8000`

### 1. Health Check

`GET /health`

Returns the service health status.

Example response:

```json
{
  "status": "healthy"
}
```

### 2. Authentication Check

`GET /me`

Requires a valid JWT access token.

Request header:

```http
Authorization: Bearer <access_token>
```

Returns the authenticated user's ID.

Example response:

```json
{
  "user_id": "..."
}
```

### 3. Ask Questions

`POST /chat`

Requires a valid JWT access token and a natural-language question.

Request headers:

```http
Authorization: Bearer <access_token>
Content-Type: application/json
```

Request body:

```json
{
  "query": "What is the total amount due on invoice INV-12345?"
}
```

**Response:** An SSE stream containing the generated answer, delivered incrementally as the agent processes the query.

## Future Improvements

- [ ] Add unit and integration tests.
- [ ] Implement RAG evaluation and retrieval-quality metrics.
- [ ] Add caching to reduce redundant processing.
- [ ] Implement token-budget management.
- [ ] Add structured logging and request IDs.
- [ ] Add Docker support and CI/CD.
