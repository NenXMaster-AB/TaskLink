"""Device model."""
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime, timezone, timedelta
from ..database import Base


def now_utc() -> datetime:
    """Return current UTC timestamp."""
    return datetime.now(timezone.utc)


class Device(Base):
    """Device model for desktop agent pairing."""

    __tablename__ = "devices"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)  # Max length validation

    # Pairing with security enhancements
    pairing_code = Column(String(16), unique=True, index=True, nullable=True)
    pairing_code_expires_at = Column(DateTime, nullable=True)  # NEW: Expiration
    pairing_attempts = Column(Integer, default=0)  # NEW: Track attempts

    is_paired = Column(Integer, default=0)  # 0 = false, 1 = true
    device_token = Column(String, unique=True, index=True, nullable=True)
    created_at = Column(DateTime, default=now_utc)

    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)

    # Relationships
    user = relationship("User", back_populates="devices")
    tasks = relationship("Task", back_populates="device")

    def is_pairing_code_expired(self) -> bool:
        """Check if pairing code has expired."""
        if not self.pairing_code_expires_at:
            return False
        return datetime.now(timezone.utc) > self.pairing_code_expires_at

    def increment_pairing_attempts(self) -> None:
        """Increment pairing attempts counter."""
        self.pairing_attempts += 1

    def has_exceeded_pairing_attempts(self, max_attempts: int = 5) -> bool:
        """Check if max pairing attempts exceeded."""
        return self.pairing_attempts >= max_attempts
