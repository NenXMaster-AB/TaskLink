# TaskLink Backend

Secure FastAPI backend for TaskLink task delegation system.

## Version 0.2.0 - Phase 0 Complete

### Security Improvements ✅

This version includes critical security enhancements:

1. **CORS Hardening** - Environment-based whitelist instead of `allow_origins=["*"]`
2. **Rate Limiting** - slowapi middleware for auth (5/min), tasks (30/min), pairing (10/min)
3. **Input Validation** - Comprehensive Pydantic validators with HTML sanitization
4. **Security Headers** - CSP, X-Frame-Options, HSTS, X-Content-Type-Options
5. **Stronger Pairing Codes** - 16 characters (96-bit entropy) with 15-minute expiration
6. **Attempt Limiting** - Max 5 pairing attempts per code
7. **Structured Logging** - JSON logging with sensitive data redaction

### Setup

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure environment:**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

3. **Run database migrations (when ready):**
   ```bash
   alembic upgrade head
   ```

4. **Start the server:**
   ```bash
   # Development
   uvicorn app.main:app --reload

   # Production
   gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker -b 0.0.0.0:8000
   ```

### Project Structure

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py              # Main FastAPI application
│   ├── config.py            # Pydantic settings
│   ├── database.py          # Database session management
│   ├── models/              # SQLAlchemy models
│   │   ├── user.py
│   │   ├── device.py
│   │   └── task.py
│   ├── schemas/             # Pydantic validation schemas
│   │   ├── device.py
│   │   └── task.py
│   ├── routers/             # API endpoints (Phase 1)
│   ├── services/            # Business logic (Phase 1)
│   ├── middleware/          # Middleware components
│   │   ├── security_headers.py
│   │   └── rate_limit.py
│   └── utils/               # Helper utilities
│       └── logging.py
├── alembic/                 # Database migrations
│   ├── versions/
│   └── env.py
├── tests/                   # Test suite
│   ├── unit/
│   ├── integration/
│   └── e2e/
├── requirements.txt
└── .env.example
```

### API Endpoints

#### Device Management
- `POST /api/desktop/init` - Initialize desktop device (rate limit: 10/min)
- `POST /api/mobile/pair` - Pair mobile with device (rate limit: 10/min)

#### Tasks
- `POST /api/tasks` - Create task (rate limit: 30/min)
- `GET /api/tasks?device_id={id}` - List tasks for device (rate limit: 30/min)
- `GET /api/desktop/tasks?status={status}` - Get tasks for desktop (authenticated, rate limit: 30/min)
- `PATCH /api/desktop/tasks/{id}` - Update task status (authenticated, rate limit: 30/min)

#### Health
- `GET /health` - Health check

### Environment Variables

See `.env.example` for full list. Key variables:

- `TASKLINK_DATABASE_URL` - Database connection string
- `TASKLINK_CORS_ORIGINS` - Comma-separated allowed origins
- `TASKLINK_SECRET_KEY` - JWT signing key (change in production!)
- `TASKLINK_REDIS_URL` - Redis for rate limiting
- `TASKLINK_LOG_LEVEL` - Logging level (DEBUG, INFO, WARNING, ERROR)
- `TASKLINK_ENVIRONMENT` - Environment (development, staging, production)

### Running Tests

```bash
# Install dev dependencies
pip install -r requirements.txt

# Run all tests with coverage
pytest tests/ --cov=app --cov-report=html

# Run specific test categories
pytest tests/unit/
pytest tests/integration/
pytest tests/e2e/

# Lint and type check
ruff check app/
mypy app/

# Security scan
bandit -r app/
```

### Database Migrations

```bash
# Create a new migration
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head

# Rollback one migration
alembic downgrade -1

# Show current version
alembic current
```

### Development

The application uses a modular structure:

- **Models** (`app/models/`) - SQLAlchemy ORM models
- **Schemas** (`app/schemas/`) - Pydantic validation models
- **Middleware** (`app/middleware/`) - Request/response processing
- **Utils** (`app/utils/`) - Helper functions and utilities

All endpoints include:
- Rate limiting
- Input validation and sanitization
- Security headers
- Structured logging
- Audit trails for security events

### Next Steps (Phase 1)

- [ ] Implement user authentication (email/password + OAuth)
- [ ] Add JWT token management
- [ ] Migrate to PostgreSQL
- [ ] Add comprehensive test suite
- [ ] Implement proper multi-tenancy

### Security Notes

⚠️ **Current Limitations:**
- Still using single default user (will be fixed in Phase 1)
- Mobile endpoints not authenticated (will be fixed in Phase 1)
- SQLite not suitable for production (will migrate to PostgreSQL in Phase 2)

✅ **Security Controls in Place:**
- All 7 Phase 0 critical security fixes implemented
- Comprehensive input validation
- Rate limiting on all endpoints
- Security headers on all responses
- Audit logging for security events
- Sensitive data redaction in logs

### Documentation

- API docs available at `/docs` (Swagger UI) when server is running
- See main project CLAUDE.md for architecture overview
