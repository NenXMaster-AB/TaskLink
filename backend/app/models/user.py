"""User model."""
from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from ..database import Base


class User(Base):
    """User model for authentication and task ownership."""

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, default="Default User")

    # Relationships
    devices = relationship("Device", back_populates="user")
    tasks = relationship("Task", back_populates="user")
