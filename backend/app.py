from fastapi import FastAPI, Depends, HTTPException, Header, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
import secrets
from datetime import datetime, timezone

from .database import Base, engine, get_db
from . import models, schemas

# Create DB tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="TaskLink Backend")

# CORS to allow iPhone web frontend + desktop agent
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten later
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Simple "default user" for v0
def get_default_user(db: Session) -> models.User:
    user = db.query(models.User).first()
    if not user:
        user = models.User(name="Default User")
        db.add(user)
        db.commit()
        db.refresh(user)
    return user


# --- Device pairing & auth ---


@app.post("/api/desktop/init", response_model=schemas.DeviceInitResponse)
def init_desktop(device_in: schemas.DeviceCreate, db: Session = Depends(get_db)):
    user = get_default_user(db)

    # pairing_code could be encoded as QR
    pairing_code = secrets.token_urlsafe(6)[:8]  # short-ish
    device = models.Device(
        name=device_in.name,
        pairing_code=pairing_code,
        is_paired=0,
        user_id=user.id,
    )
    db.add(device)
    db.commit()
    db.refresh(device)

    return schemas.DeviceInitResponse(
        device_id=device.id,
        pairing_code=device.pairing_code,
    )


@app.post("/api/mobile/pair", response_model=schemas.DeviceTokenResponse)
def pair_mobile(req: schemas.DevicePairRequest, db: Session = Depends(get_db)):
    device = (
        db.query(models.Device)
        .filter(models.Device.pairing_code == req.pairing_code)
        .first()
    )
    if not device:
        raise HTTPException(status_code=404, detail="Invalid pairing code")

    if device.is_paired:
        raise HTTPException(status_code=400, detail="Device already paired")

    device.device_token = secrets.token_urlsafe(32)
    device.is_paired = 1
    device.pairing_code = None  # one-time
    db.commit()
    db.refresh(device)

    return schemas.DeviceTokenResponse(
        device_id=device.id,
        device_token=device.device_token,
    )


# Helper: authenticate desktop using device token header
def get_device_by_token(
    db: Session = Depends(get_db),
    x_device_token: str = Header(..., alias="X-Device-Token"),
) -> models.Device:
    device = (
        db.query(models.Device)
        .filter(models.Device.device_token == x_device_token)
        .first()
    )
    if not device or not device.is_paired:
        raise HTTPException(status_code=401, detail="Invalid device token")
    return device


# --- Tasks API ---


@app.post("/api/tasks", response_model=schemas.TaskResponse)
def create_task(
    task_in: schemas.TaskCreate,
    db: Session = Depends(get_db),
):
    # In v0 we don't auth mobile; we trust it.
    device = db.query(models.Device).filter(models.Device.id == task_in.device_id).first()
    if not device or not device.is_paired:
        raise HTTPException(status_code=404, detail="Device not found or not paired")

    now = datetime.now(timezone.utc)
    task = models.Task(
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
    return task


@app.get("/api/tasks", response_model=schemas.TasksListResponse)
def list_tasks(
    device_id: int = Query(...),
    db: Session = Depends(get_db),
):
    tasks = (
        db.query(models.Task)
        .filter(models.Task.device_id == device_id)
        .order_by(models.Task.created_at.desc())
        .all()
    )
    return schemas.TasksListResponse(tasks=tasks)


@app.get("/api/desktop/tasks", response_model=schemas.TasksListResponse)
def desktop_get_pending_tasks(
    status: str = Query("pending"),
    db: Session = Depends(get_db),
    device: models.Device = Depends(get_device_by_token),
):
    tasks = (
        db.query(models.Task)
        .filter(
            models.Task.device_id == device.id,
            models.Task.status == status,
        )
        .order_by(models.Task.created_at.asc())
        .all()
    )
    return schemas.TasksListResponse(tasks=tasks)


@app.patch("/api/desktop/tasks/{task_id}", response_model=schemas.TaskResponse)
def desktop_update_task_status(
    task_id: int,
    update: schemas.TaskUpdateStatus,
    db: Session = Depends(get_db),
    device: models.Device = Depends(get_device_by_token),
):
    task = (
        db.query(models.Task)
        .filter(models.Task.id == task_id, models.Task.device_id == device.id)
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
    return task