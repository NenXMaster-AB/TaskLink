"""Device schemas with validation."""
from pydantic import BaseModel, Field, field_validator
import re


class DeviceCreate(BaseModel):
    """Schema for creating a new device."""

    name: str = Field(
        default="My Desktop",
        min_length=1,
        max_length=100,
        description="Device name"
    )

    @field_validator("name")
    @classmethod
    def validate_device_name(cls, v: str) -> str:
        """Validate and sanitize device name."""
        # Remove any HTML tags
        v = re.sub(r'<[^>]+>', '', v)
        # Trim whitespace
        v = v.strip()
        if not v:
            raise ValueError("Device name cannot be empty")
        return v


class DeviceInitResponse(BaseModel):
    """Response after device initialization."""

    device_id: int
    pairing_code: str


class DevicePairRequest(BaseModel):
    """Request to pair a device using pairing code."""

    pairing_code: str = Field(
        min_length=8,
        max_length=16,
        description="Pairing code from desktop agent"
    )

    @field_validator("pairing_code")
    @classmethod
    def validate_pairing_code(cls, v: str) -> str:
        """Validate pairing code format."""
        # Remove whitespace
        v = v.strip()
        # Ensure it's alphanumeric with allowed chars from token_urlsafe
        if not re.match(r'^[A-Za-z0-9_-]+$', v):
            raise ValueError("Invalid pairing code format")
        return v


class DeviceTokenResponse(BaseModel):
    """Response after successful pairing."""

    device_id: int
    device_token: str
