# CLAUDE.md — Legal Hold Manager

## Project Overview

Legal Hold Management System — a tool for creating, issuing, tracking, and managing litigation holds. Built for non-technical legal professionals (in-house counsel, legal ops, paralegals).

See `PROJECT.md` for full feature spec. See `PORTFOLIO_STANDARDS.md` for cross-portfolio conventions.

## Architecture

**API-first pattern:** FastAPI backend handles all business logic. Streamlit is a thin HTTP client.

- Backend package: `lhm_app/` (not `app/` — see `PACKAGE_NAMING.md`)
- Frontend package: `lhm_frontend/` (not `frontend/`)
- Backend entry: `uvicorn lhm_app.main:app`
- Frontend entry: `streamlit run lhm_frontend/app.py`
- Database: SQLAlchemy 2.0 ORM with SQLite (prototype), designed for PostgreSQL migration

## Tech Stack

- Python 3.11+, FastAPI, Pydantic v2, SQLAlchemy 2.0 (mapped_column, DeclarativeBase)
- Streamlit frontend calling API via HTTP (requests/httpx)
- Email: SMTP for hold notice distribution and reminders
- Document generation: docxtpl for templated hold notices
- Testing: pytest
- Package config: pyproject.toml (PEP 621)

## Coding Conventions

- Type hints on all function signatures
- Pydantic models for all request/response validation
- FastAPI dependency injection for DB sessions
- Keep modules small and focused
- Minimum complexity for the current task — no over-engineering
- Security: validate all inputs, parameterized queries (via ORM), no secrets in code

## Project Structure

```
legal-hold-manager/
  lhm_app/                  # FastAPI backend
    main.py                  # App factory, CORS, router includes
    config.py                # Settings via pydantic-settings
    database.py              # Engine, session, Base
    models/                  # SQLAlchemy ORM models
    schemas/                 # Pydantic request/response schemas
    routers/                 # FastAPI route modules
    services/                # Business logic layer
    email/                   # Email sending + templates
    templates/               # Hold notice document templates
  lhm_frontend/             # Streamlit frontend
    app.py                   # Main entry point
    pages/                   # Streamlit multi-page app
    api_client.py            # HTTP client for backend API
  data/
    sample/                  # Synthetic sample data for testing
  tests/                     # pytest tests
  start.sh                   # One-command launch (macOS/Linux)
  start.bat                  # One-command launch (Windows)
  Dockerfile                 # API container
  Dockerfile.railway         # Single-container for Railway
  docker-compose.yml         # Multi-service local deploy
  railway.json               # Railway config
  railway_start.sh           # Railway startup script
  pyproject.toml             # PEP 621 package config
  README.md
  LICENSE                    # MIT — Copyright (c) 2026 Noam Raz and Pleasant Secret Labs
```

## Dependency Classification

- **Core `[project.dependencies]`**: fastapi, uvicorn, sqlalchemy, pydantic, pydantic-settings, streamlit, requests, docxtpl, python-multipart, aiosmtplib (or smtplib usage)
- **Dev `[project.optional-dependencies]`**: pytest, pytest-asyncio, httpx, ruff

Rule: if Docker would crash without it, it's a core dependency.

## Security Considerations

- All user input validated via Pydantic before processing
- SQL injection prevented by SQLAlchemy ORM (no raw SQL)
- SMTP credentials stored in environment variables, never in code
- Hold notice acknowledgment tokens must be cryptographically random (secrets module)
- Rate limiting on acknowledgment endpoints to prevent abuse
- Audit log is append-only — no update/delete operations on audit records
- CORS configured for known origins only (not wildcard in production)
- File uploads (if any) validated for type and size

## Key Domain Concepts

- **Legal Hold**: An obligation to preserve potentially relevant documents/data when litigation is reasonably anticipated
- **Custodian**: A person who possesses or controls potentially relevant data
- **Hold Notice**: The formal communication sent to custodians informing them of preservation obligations
- **Acknowledgment**: Custodian's confirmation that they received and understood the hold notice
- **Hold Register**: Central record of all holds with metadata and status
- **Audit Log**: Immutable record of all system actions for defensibility in court

## Commands

```bash
# Run API
uvicorn lhm_app.main:app --reload --port 8000

# Run frontend
streamlit run lhm_frontend/app.py --server.port 8501

# Run tests
pytest

# One-command start (both services)
./start.sh
```
