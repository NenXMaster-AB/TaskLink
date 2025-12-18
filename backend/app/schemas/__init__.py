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
from .auth import (
    LoginURLResponse,
    TokenResponse,
    LogoutURLResponse,
    CallbackRequest,
)
from .user import (
    UserResponse,
    UserUpdateRequest,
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
    "LoginURLResponse",
    "TokenResponse",
    "LogoutURLResponse",
    "CallbackRequest",
    "UserResponse",
    "UserUpdateRequest",
]
