"""Main FastAPI application with security improvements."""
from fastapi import FastAPI, Depends, HTTPException, Header, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
import secrets
from datetime import datetime, timezone, timedelta

from .database import Base, engine, get_db
from .config import settings
from .models import User, Device, Task
from . import schemas
from .middleware import add_security_headers, limiter, rate_limit_exceeded_handler
from .utils import setup_logging, get_logger, log_security_event
from .routers import auth, users

# Set up logging
setup_logging()
logger = get_logger(__name__)

# Create DB tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="TaskLink Backend",
    version="0.2.0",
    description="Secure task delegation system",
    debug=settings.DEBUG,
)

# CORS with environment-based whitelist (SECURITY FIX #1)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,  # No more "*"
    allow_credentials=True,
    allow_methods=["GET", "POST", "PATCH", "DELETE"],
    allow_headers=["*"],
)

# Add security headers middleware (SECURITY FIX #4)
if settings.ENABLE_SECURITY_HEADERS:
    add_security_headers(app)

# Add rate limiting (SECURITY FIX #2)
app.state.limiter = limiter
app.add_exception_handler(Exception, rate_limit_exceeded_handler)

# Register routers (Phase 1: Authentication)
app.include_router(auth.router, prefix="/api/auth", tags=["authentication"])
app.include_router(users.router, prefix="/api/users", tags=["users"])

logger.info(f"TaskLink Backend starting in {settings.ENVIRONMENT} mode")


# Simple "default user" for v0 (will be removed in Phase 1)
def get_default_user(db: Session) -> User:
    """Get default user - TEMPORARY, will be removed when auth is added."""
    user = db.query(User).first()
    if not user:
        user = User(name="Default User")
        db.add(user)
        db.commit()
        db.refresh(user)
    return user


# --- Device pairing & auth ---


@app.post("/api/desktop/init", response_model=schemas.DeviceInitResponse)
@limiter.limit(settings.RATE_LIMIT_PAIRING)  # SECURITY FIX #2
async def init_desktop(
    request: Request,  # Required by slowapi
    device_in: schemas.DeviceCreate,  # SECURITY FIX #3: Validation
    db: Session = Depends(get_db),
):
    """Initialize desktop device and generate pairing code."""
    user = get_default_user(db)

    # SECURITY FIX #5: Stronger pairing code (16 chars instead of 8)
    pairing_code = secrets.token_urlsafe(12)  # ~96 bits of entropy

    # SECURITY FIX #5: Add expiration time
    expires_at = datetime.now(timezone.utc) + timedelta(
        minutes=settings.PAIRING_CODE_EXPIRE_MINUTES
    )

    device = Device(
        name=device_in.name,
        pairing_code=pairing_code,
        pairing_code_expires_at=expires_at,  # NEW
        pairing_attempts=0,  # NEW
        is_paired=0,
        user_id=user.id,
    )
    db.add(device)
    db.commit()
    db.refresh(device)

    log_security_event("device_init", user_id=user.id, details={"device_id": device.id})
    logger.info(f"Device {device.id} initialized with pairing code (expires in {settings.PAIRING_CODE_EXPIRE_MINUTES}min)")

    return schemas.DeviceInitResponse(
        device_id=device.id,
        pairing_code=device.pairing_code,
    )


@app.post("/api/mobile/pair", response_model=schemas.DeviceTokenResponse)
@limiter.limit(settings.RATE_LIMIT_PAIRING)  # SECURITY FIX #2
async def pair_mobile(
    request: Request,  # Required by slowapi
    req: schemas.DevicePairRequest,  # SECURITY FIX #3: Validation
    db: Session = Depends(get_db),
):
    """Pair mobile device using pairing code."""
    device = (
        db.query(Device)
        .filter(Device.pairing_code == req.pairing_code)
        .first()
    )

    if not device:
        log_security_event("pairing_failed", details={"reason": "invalid_code"})
        raise HTTPException(status_code=404, detail="Invalid pairing code")

    # SECURITY FIX #5: Check expiration
    if device.is_pairing_code_expired():
        log_security_event("pairing_failed", details={"reason": "expired_code", "device_id": device.id})
        raise HTTPException(status_code=400, detail="Pairing code has expired")

    # SECURITY FIX #5: Check max attempts
    if device.has_exceeded_pairing_attempts(settings.PAIRING_MAX_ATTEMPTS):
        log_security_event("pairing_failed", details={"reason": "max_attempts", "device_id": device.id})
        raise HTTPException(status_code=400, detail="Maximum pairing attempts exceeded")

    if device.is_paired:
        device.increment_pairing_attempts()
        db.commit()
        raise HTTPException(status_code=400, detail="Device already paired")

    # Successful pairing
    device.device_token = secrets.token_urlsafe(32)
    device.is_paired = 1
    device.pairing_code = None  # One-time use
    device.pairing_code_expires_at = None
    db.commit()
    db.refresh(device)

    log_security_event("device_paired", user_id=device.user_id, details={"device_id": device.id})
    logger.info(f"Device {device.id} successfully paired")

    return schemas.DeviceTokenResponse(
        device_id=device.id,
        device_token=device.device_token,
    )


# Helper: authenticate desktop using device token header
def get_device_by_token(
    db: Session = Depends(get_db),
    x_device_token: str = Header(..., alias="X-Device-Token"),
) -> Device:
    """Authenticate device by token."""
    device = (
        db.query(Device)
        .filter(Device.device_token == x_device_token)
        .first()
    )
    if not device or not device.is_paired:
        log_security_event("auth_failed", details={"reason": "invalid_token"})
        raise HTTPException(status_code=401, detail="Invalid device token")
    return device


# --- Tasks API ---


@app.post("/api/tasks", response_model=schemas.TaskResponse)
@limiter.limit(settings.RATE_LIMIT_TASKS)  # SECURITY FIX #2
async def create_task(
    request: Request,  # Required by slowapi
    task_in: schemas.TaskCreate,  # SECURITY FIX #3: Validation with sanitization
    db: Session = Depends(get_db),
):
    """Create a new task for a device."""
    # In v0 we don't auth mobile; we trust it (will fix in Phase 1)
    device = db.query(Device).filter(Device.id == task_in.device_id).first()
    if not device or not device.is_paired:
        raise HTTPException(status_code=404, detail="Device not found or not paired")

    now = datetime.now(timezone.utc)
    task = Task(
        description=task_in.description,
        status="pending",
        user_id=device.user_id,
        device_id=device.id,
        created_at=now,
        updated_at=now,
    )
    db.add(task)
    db.commit()
    db.refresh(task)

    log_security_event("task_created", user_id=device.user_id, details={"task_id": task.id, "device_id": device.id})
    logger.info(f"Task {task.id} created for device {device.id}")

    return task


@app.get("/api/tasks", response_model=schemas.TasksListResponse)
@limiter.limit(settings.RATE_LIMIT_TASKS)  # SECURITY FIX #2
async def list_tasks(
    request: Request,  # Required by slowapi
    device_id: int = Query(..., gt=0),
    db: Session = Depends(get_db),
):
    """List tasks for a device."""
    tasks = (
        db.query(Task)
        .filter(Task.device_id == device_id)
        .order_by(Task.created_at.desc())
        .all()
    )
    return schemas.TasksListResponse(tasks=tasks)


@app.get("/api/desktop/tasks", response_model=schemas.TasksListResponse)
@limiter.limit(settings.RATE_LIMIT_TASKS)  # SECURITY FIX #2
async def desktop_get_pending_tasks(
    request: Request,  # Required by slowapi
    status: str = Query("pending"),
    db: Session = Depends(get_db),
    device: Device = Depends(get_device_by_token),
):
    """Get pending tasks for authenticated desktop device."""
    tasks = (
        db.query(Task)
        .filter(
            Task.device_id == device.id,
            Task.status == status,
        )
        .order_by(Task.created_at.asc())
        .all()
    )
    return schemas.TasksListResponse(tasks=tasks)


@app.patch("/api/desktop/tasks/{task_id}", response_model=schemas.TaskResponse)
@limiter.limit(settings.RATE_LIMIT_TASKS)  # SECURITY FIX #2
async def desktop_update_task_status(
    request: Request,  # Required by slowapi
    task_id: int,
    update: schemas.TaskUpdateStatus,  # SECURITY FIX #3: Validation
    db: Session = Depends(get_db),
    device: Device = Depends(get_device_by_token),
):
    """Update task status (desktop agent only)."""
    task = (
        db.query(Task)
        .filter(Task.id == task_id, Task.device_id == device.id)
        .first()
    )
    if not task:
        raise HTTPException(status_code=404, detail="Task not found for this device")

    task.status = update.status
    if update.result is not None:
        task.result = update.result
    task.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(task)

    log_security_event("task_updated", user_id=device.user_id, details={"task_id": task.id, "status": task.status})
    logger.info(f"Task {task.id} updated to status: {task.status}")

    return task


# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "version": "0.2.0"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
