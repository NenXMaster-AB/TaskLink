"""Pydantic schemas for request/response validation."""
from .device import (
    DeviceCreate,
    DeviceInitResponse,
    DevicePairRequest,
    DeviceTokenResponse,
)
from .task import (
    TaskCreate,
    TaskResponse,
    TaskUpdateStatus,
    TasksListResponse,
)

__all__ = [
    "DeviceCreate",
    "DeviceInitResponse",
    "DevicePairRequest",
    "DeviceTokenResponse",
    "TaskCreate",
    "TaskResponse",
    "TaskUpdateStatus",
    "TasksListResponse",
]
