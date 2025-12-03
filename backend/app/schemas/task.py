"""Task schemas with validation."""
from pydantic import BaseModel, Field, field_validator
from typing import Optional, List
from datetime import datetime
import bleach


class TaskCreate(BaseModel):
    """Schema for creating a new task."""

    device_id: int = Field(gt=0, description="Device ID")
    description: str = Field(
        min_length=1,
        max_length=5000,
        description="Task description"
    )

    @field_validator("description")
    @classmethod
    def validate_description(cls, v: str) -> str:
        """Validate and sanitize task description."""
        # Sanitize HTML to prevent XSS
        v = bleach.clean(v, tags=[], strip=True)
        # Trim whitespace
        v = v.strip()
        if not v:
            raise ValueError("Task description cannot be empty")
        return v


class TaskResponse(BaseModel):
    """Response schema for task data."""

    id: int
    description: str
    status: str
    result: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        """Pydantic config."""
        from_attributes = True  # Updated from orm_mode in Pydantic v2


class TaskUpdateStatus(BaseModel):
    """Schema for updating task status."""

    status: str = Field(description="Task status")
    result: Optional[str] = Field(
        default=None,
        max_length=50000,
        description="Task result"
    )

    @field_validator("status")
    @classmethod
    def validate_status(cls, v: str) -> str:
        """Validate status is one of the allowed values."""
        allowed_statuses = ["pending", "running", "completed", "failed"]
        if v not in allowed_statuses:
            raise ValueError(f"Status must be one of: {', '.join(allowed_statuses)}")
        return v

    @field_validator("result")
    @classmethod
    def validate_result(cls, v: Optional[str]) -> Optional[str]:
        """Sanitize task result."""
        if v is None:
            return v
        # Sanitize HTML
        v = bleach.clean(v, tags=[], strip=True)
        return v


class TasksListResponse(BaseModel):
    """Response schema for list of tasks."""

    tasks: List[TaskResponse]
