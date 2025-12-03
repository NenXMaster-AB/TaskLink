from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime, timezone

from .database import Base


def now_utc() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, default="Default User")

    devices = relationship("Device", back_populates="user")
    tasks = relationship("Task", back_populates="user")


class Device(Base):
    __tablename__ = "devices"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    pairing_code = Column(String, unique=True, index=True, nullable=True)
    is_paired = Column(Integer, default=0)  # 0 = false, 1 = true
    device_token = Column(String, unique=True, index=True, nullable=True)
    created_at = Column(DateTime, default=now_utc)

    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    user = relationship("User", back_populates="devices")

    tasks = relationship("Task", back_populates="device")


class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    description = Column(Text, nullable=False)
    status = Column(String, default="pending")  # pending, running, completed, failed
    result = Column(Text, nullable=True)
    created_at = Column(DateTime, default=now_utc)
    updated_at = Column(DateTime, default=now_utc)

    user_id = Column(Integer, ForeignKey("users.id"))
    user = relationship("User", back_populates="tasks")

    device_id = Column(Integer, ForeignKey("devices.id"))
    device = relationship("Device", back_populates="tasks")