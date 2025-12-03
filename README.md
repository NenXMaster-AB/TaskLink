# TaskLink

A secure task automation system that allows mobile users to send tasks to their desktop for execution.

## Overview

TaskLink bridges mobile and desktop environments, enabling users to delegate tasks from their mobile device to their desktop computer securely. The system uses a pairing mechanism and provides task status tracking.

## Architecture

### Components

1. **Backend** (FastAPI + SQLAlchemy)
   - REST API server
   - Device pairing and authentication
   - Task management and status tracking
   - Security-hardened with comprehensive validation

2. **Desktop Agent** (Python)
   - Polls backend for pending tasks
   - Uses LLM for task planning
   - Executes tasks with user approval

3. **Mobile Frontend** (Web)
   - Device pairing interface
   - Task creation and monitoring
   - Real-time status updates

## Current Status: Phase 0 Complete ✅

**Version:** 0.2.0

### Security Features
- ✅ CORS hardening with environment whitelist
- ✅ Rate limiting on all endpoints
- ✅ Comprehensive input validation and HTML sanitization
- ✅ Security headers (CSP, HSTS, X-Frame-Options, etc.)
- ✅ Strong pairing codes (16 chars, 15min expiration, max 5 attempts)
- ✅ Structured JSON logging with sensitive data redaction
- ✅ Database migrations with Alembic

### Architecture Improvements
- Modular backend structure (models, schemas, middleware, utils)
- Configuration management with pydantic-settings
- Enhanced database models with security methods
- Professional error handling and validation

## Quick Start

### Backend Setup

```bash
cd backend

# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your settings

# Run the server
uvicorn app.main:app --reload
```

Server will be available at:
- **API:** http://localhost:8000
- **Docs:** http://localhost:8000/docs
- **Health:** http://localhost:8000/health

### Desktop Agent Setup

```bash
cd desktop_agent

# Install dependencies
pip install -r requirements.txt

# Set OpenAI API key (optional)
export OPENAI_API_KEY="your-key-here"

# Run the agent
python agent.py
```

### Mobile Frontend

```bash
cd mobile_frontend

# Serve the HTML file (any HTTP server)
python -m http.server 8080
```

Open http://localhost:8080 in your browser.

## Development

### Project Structure

```
TaskLink/
├── backend/              # FastAPI backend
│   ├── app/
│   │   ├── main.py      # Main application
│   │   ├── config.py    # Configuration
│   │   ├── models/      # Database models
│   │   ├── schemas/     # Pydantic schemas
│   │   ├── middleware/  # Security & rate limiting
│   │   └── utils/       # Logging utilities
│   ├── alembic/         # Database migrations
│   ├── requirements.txt
│   └── README.md        # Detailed API docs
├── desktop_agent/       # Desktop polling agent
│   ├── agent.py
│   └── config.toml
└── mobile_frontend/     # Web interface
    └── index.html
```

### Key Commands

**Backend:**
```bash
# Development server
uvicorn app.main:app --reload

# Database migrations
alembic revision --autogenerate -m "description"
alembic upgrade head

# Testing
pytest tests/ --cov=app

# Linting
ruff check app/
mypy app/
```

**Desktop Agent:**
```bash
# Run agent
python agent.py

# Configuration
edit desktop_agent/config.toml
```

## Configuration

### Environment Variables

Backend configuration via `backend/.env`:

```env
# Database
TASKLINK_DATABASE_URL=sqlite:///./tasklink.db

# CORS (JSON array format)
TASKLINK_CORS_ORIGINS=["http://localhost:3000","http://localhost:8080"]

# Security
TASKLINK_SECRET_KEY=your-secret-key-here
TASKLINK_PAIRING_CODE_EXPIRE_MINUTES=15
TASKLINK_PAIRING_MAX_ATTEMPTS=5

# Rate Limiting
TASKLINK_RATE_LIMIT_AUTH=5/minute
TASKLINK_RATE_LIMIT_TASKS=30/minute
TASKLINK_RATE_LIMIT_PAIRING=10/minute

# Logging
TASKLINK_LOG_LEVEL=INFO
TASKLINK_LOG_FORMAT=json
```

See `backend/.env.example` for all available options.

## API Endpoints

### Device Management
- `POST /api/desktop/init` - Initialize desktop device
- `POST /api/mobile/pair` - Pair mobile with desktop

### Tasks
- `POST /api/tasks` - Create task
- `GET /api/tasks?device_id={id}` - List tasks
- `GET /api/desktop/tasks?status={status}` - Get device tasks (authenticated)
- `PATCH /api/desktop/tasks/{id}` - Update task status (authenticated)

### System
- `GET /health` - Health check

Full API documentation available at `/docs` when server is running.

## Security

### Current Implementation
- Environment-based CORS whitelist
- Rate limiting per endpoint
- Input validation with Pydantic
- HTML sanitization with bleach
- Security headers on all responses
- Pairing code expiration and attempt limits
- Sensitive data redaction in logs

### Pending (Phase 1)
- User authentication (JWT)
- OAuth integration
- Multi-user support
- Protected endpoints

## Development Roadmap

### Phase 0: Foundation & Security ✅ (Complete)
- Security hardening
- Modular architecture
- Database migrations
- Comprehensive testing

### Phase 1: Authentication (In Progress)
- User registration & login
- JWT token management
- OAuth providers (Google, Apple, GitHub)
- Protected endpoints
- Multi-user support

### Phase 2: Database & Multi-tenancy
- PostgreSQL migration
- Enhanced schema
- Audit logs
- Performance optimization

### Phase 3: Modern Frontend
- Vue 3 + TypeScript
- Responsive PWA
- Real-time updates
- QR code pairing

### Phase 4: Desktop Agent
- Secure credential storage
- Execution sandbox
- User approval workflow
- Multi-LLM support

### Phase 5: Infrastructure
- Docker deployment
- CI/CD pipeline
- Production configuration
- SSL/TLS setup

### Phase 6: Testing
- Comprehensive test suite
- Security testing
- Load testing
- E2E tests

### Phase 7: Production
- Monitoring & observability
- Error tracking
- Performance optimization
- Documentation

## Technologies

### Backend
- **FastAPI** - Web framework
- **SQLAlchemy** - ORM
- **Pydantic** - Data validation
- **Alembic** - Database migrations
- **slowapi** - Rate limiting
- **bleach** - HTML sanitization

### Desktop Agent
- **OpenAI** - LLM integration
- **requests** - HTTP client

### Future
- **PostgreSQL** - Production database
- **Redis** - Caching & rate limiting
- **Vue 3** - Frontend framework
- **Docker** - Containerization

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is in active development. License to be determined.

## Support

For issues and questions:
- Create an issue on GitHub
- Check the documentation in `backend/README.md`

## Acknowledgments

Built with Claude Code - Security-first architecture and comprehensive implementation.

---

**Current Version:** 0.2.0
**Status:** Phase 0 Complete, Phase 1 In Development
**Last Updated:** December 2025
