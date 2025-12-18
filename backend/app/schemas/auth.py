"""Authentication request/response schemas."""
from pydantic import BaseModel, Field


class LoginURLResponse(BaseModel):
    """Response with Auth0 login URL for redirect."""

    login_url: str = Field(description="Auth0 universal login URL")


class TokenResponse(BaseModel):
    """JWT token response from Auth0."""

    access_token: str = Field(description="JWT access token")
    id_token: str = Field(description="JWT ID token with user info")
    token_type: str = Field(default="bearer", description="Token type (always 'bearer')")
    expires_in: int = Field(description="Token expiration time in seconds")


class LogoutURLResponse(BaseModel):
    """Response with Auth0 logout URL."""

    logout_url: str = Field(description="Auth0 logout URL")


class CallbackRequest(BaseModel):
    """Auth0 callback query parameters."""

    code: str = Field(description="Authorization code from Auth0")
    state: str = Field(description="State parameter for CSRF protection")
