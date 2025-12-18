"""User request/response schemas."""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class UserResponse(BaseModel):
    """User profile response."""

    id: int = Field(description="User ID")
    auth0_user_id: str = Field(description="Auth0 user ID (sub claim)")
    email: Optional[str] = Field(description="User email address")
    full_name: Optional[str] = Field(description="User's full name")
    picture_url: Optional[str] = Field(description="Profile picture URL")
    email_verified: bool = Field(description="Whether email is verified")
    is_active: bool = Field(description="Whether user account is active")
    created_at: datetime = Field(description="Account creation timestamp")
    last_login_at: Optional[datetime] = Field(description="Last login timestamp")

    class Config:
        """Pydantic config."""
        from_attributes = True  # Enable ORM mode for SQLAlchemy models

    @classmethod
    def from_orm(cls, user):
        """Convert User model to UserResponse."""
        return cls(
            id=user.id,
            auth0_user_id=user.auth0_user_id,
            email=user.email,
            full_name=user.full_name,
            picture_url=user.picture_url,
            email_verified=bool(user.email_verified),  # Convert 0/1 to bool
            is_active=bool(user.is_active),  # Convert 0/1 to bool
            created_at=user.created_at,
            last_login_at=user.last_login_at
        )


class UserUpdateRequest(BaseModel):
    """Request to update user profile."""

    full_name: Optional[str] = Field(None, min_length=1, max_length=255, description="User's full name")
