"""User model."""
from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.orm import relationship
from ..database import Base


def now_utc() -> datetime:
    """Return current UTC time."""
    return datetime.now(timezone.utc)


class User(Base):
    """User model for authentication and task ownership."""

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)

    # Legacy field (kept for backward compatibility)
    name = Column(String, nullable=True, default="Default User")

    # Auth0 fields
    auth0_user_id = Column(String(255), unique=True, index=True, nullable=True)
    email = Column(String(255), unique=True, index=True, nullable=True)
    full_name = Column(String(255), nullable=True)
    picture_url = Column(String(500), nullable=True)

    # Account status
    is_active = Column(Integer, default=1, nullable=False)  # 0 = false, 1 = true (SQLite compat)
    email_verified = Column(Integer, default=0, nullable=False)  # 0 = false, 1 = true

    # Timestamps
    created_at = Column(DateTime, default=now_utc, nullable=False)
    updated_at = Column(DateTime, default=now_utc, onupdate=now_utc, nullable=False)
    last_login_at = Column(DateTime, nullable=True)

    # Relationships
    devices = relationship("Device", back_populates="user")
    tasks = relationship("Task", back_populates="user")
