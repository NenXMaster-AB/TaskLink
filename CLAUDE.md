# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

TaskLink is a task automation system that allows mobile users to send tasks to their desktop for execution. The system has three main components:

1. **Backend** (FastAPI + SQLAlchemy) - REST API server handling device pairing and task management
2. **Desktop Agent** (Python) - Polls for tasks and executes them using an LLM planner
3. **Mobile Frontend** - Web interface for pairing devices and creating tasks

## Current Status: Phase 0 Complete (v0.2.0)

Phase 0 security improvements have been implemented. The backend has been refactored into a modular structure with:
- ✅ Environment-based configuration (pydantic-settings)
- ✅ Rate limiting on all endpoints (slowapi)
- ✅ Security headers middleware (CSP, HSTS, X-Frame-Options, etc.)
- ✅ Comprehensive input validation and HTML sanitization
- ✅ Stronger pairing codes (16 chars, 15-min expiration, max 5 attempts)
- ✅ Structured JSON logging with sensitive data redaction
- ✅ Alembic for database migrations
- ✅ CORS whitelist (no more wildcard)

**Note:** Legacy files remain for reference:
- `backend/app.py`, `backend/models.py`, `backend/schemas.py`, `backend/db.py` (old structure)
- `mobile_frontend/index.html` (will be replaced with Vue 3 in Phase 3)

**New backend structure** is in `backend/app/` directory.

## Architecture

### Device Pairing Flow
The system uses a pairing code mechanism to connect mobile devices with desktop agents:

1. Desktop agent calls `/api/desktop/init` to get a `device_id` and `pairing_code`
2. Mobile user enters the pairing code via `/api/mobile/pair`
3. Backend returns a `device_token` that the desktop agent uses for authentication
4. Desktop agent polls `/api/desktop/tasks` with the `device_token` in the `X-Device-Token` header

### Task Lifecycle
Tasks follow this status progression: `pending` → `running` → `completed` or `failed`

- Mobile creates tasks via `/api/tasks` (unauthenticated in v0)
- Desktop agent polls for pending tasks via `/api/desktop/tasks`
- Desktop agent updates task status via `/api/desktop/tasks/{task_id}`

### Data Model
- **User**: Single default user created on first request (see `get_default_user()` in backend/app.py:26)
- **Device**: Represents a desktop agent, linked to a user
- **Task**: Linked to both user and device, contains description and result

### Authentication
- Mobile → Backend: No authentication (v0 simplification)
- Desktop Agent → Backend: Token-based via `X-Device-Token` header (see `get_device_by_token()` in backend/app.py:87)

### Desktop Agent LLM Integration
The desktop agent uses OpenAI's GPT-4o-mini to plan (but not execute) tasks. Currently returns text descriptions only. Requires `OPENAI_API_KEY` environment variable.

## Development Commands

### Backend
```bash
# Install dependencies
cd backend
pip install -r requirements.txt

# Set up environment
cp .env.example .env
# Edit .env with your configuration

# Run the FastAPI server (defaults to port 8000)
# Development:
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Production:
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker -b 0.0.0.0:8000

# Database Migrations
alembic revision --autogenerate -m "description"  # Create migration
alembic upgrade head  # Apply migrations
alembic downgrade -1  # Rollback one migration

# Testing
pytest tests/ --cov=app --cov-report=html  # Run tests with coverage
ruff check app/  # Lint code
mypy app/  # Type check
bandit -r app/  # Security scan
```

### Desktop Agent
```bash
# Install dependencies
cd desktop_agent
pip install -r requirements.txt

# Run the agent (requires OPENAI_API_KEY)
export OPENAI_API_KEY="your-key-here"
python agent.py

# Optional: Set custom device name
export TASKLINK_DEVICE_NAME="My Custom Desktop"
python agent.py

# Configuration
# Edit desktop_agent/config.toml to change:
# - backend_url (default: http://127.0.0.1:8080)
# - poll_interval (default: 10 seconds)
# - device_id and device_token are auto-populated after pairing
```

### Mobile Frontend
```bash
# Serve the HTML file (any HTTP server works)
cd mobile_frontend
python -m http.server 8080

# Or use any static file server
# Update backendUrl in index.html if backend is not on localhost:8000
```

## Important Implementation Notes

### Backend Module Structure (Updated v0.2.0)
The backend now uses a proper modular package structure:
```
backend/app/
├── main.py              # FastAPI application entry point
├── config.py            # Pydantic settings (environment variables)
├── database.py          # Database session management
├── models/              # SQLAlchemy models (User, Device, Task)
├── schemas/             # Pydantic validation schemas
├── middleware/          # Rate limiting, security headers
├── routers/             # API route handlers (Phase 1+)
├── services/            # Business logic (Phase 1+)
└── utils/               # Logging, helpers
```

**Legacy files** (backend root): `app.py`, `models.py`, `schemas.py`, `db.py` - kept for reference but not used.

**Import patterns:**
- `from app.database import Base, engine, get_db`
- `from app.config import settings`
- `from app.models import User, Device, Task`
- `from app.schemas import TaskCreate, DeviceInitResponse`

### Port Mismatches to Watch For
- Desktop agent config.toml defaults to port 8080 (desktop_agent/config.toml:2)
- Mobile frontend defaults to port 8000 (mobile_frontend/index.html:41)
- Backend typically runs on port 8000
- Ensure these are aligned when running locally

### Database File Location
The SQLite database `tasklink.db` is created in the current working directory when the backend starts. Run the backend from the project root or backend directory consistently.

### Pairing Code Security
Pairing codes are one-time use and cleared after successful pairing (backend/app.py:76). They are short (8 characters) for ease of manual entry but could be QR-encoded.

### Security Best Practices
- **Never log**: passwords, tokens, API keys, pairing codes (handled by SanitizingFilter in app/utils/logging.py)
- **Rate limits**: auth (5/min), tasks (30/min), pairing (10/min) - configurable via environment
- **Input validation**: All schemas use Pydantic validators with max lengths and HTML sanitization (bleach)
- **Pairing security**: Codes expire in 15 minutes, max 5 attempts (app/models/device.py)
- **CORS**: Whitelist only (set via TASKLINK_CORS_ORIGINS environment variable)

### Configuration Management
All configuration via environment variables with `TASKLINK_` prefix:
- Database: `TASKLINK_DATABASE_URL`
- Security: `TASKLINK_SECRET_KEY`, `TASKLINK_CORS_ORIGINS`
- Rate limits: `TASKLINK_RATE_LIMIT_AUTH`, `TASKLINK_RATE_LIMIT_TASKS`
- Logging: `TASKLINK_LOG_LEVEL`, `TASKLINK_LOG_FORMAT`

See `backend/.env.example` for full list.

### Boolean Fields in SQLite
SQLite doesn't have native boolean types. The `is_paired` field uses integers: 0 = false, 1 = true (backend/app/models/device.py)
