"""Authentication dependencies for FastAPI endpoints."""
from fastapi import Depends, HTTPException, Header
from sqlalchemy.orm import Session
from jose import JWTError

from ..database import get_db
from ..models.user import User
from ..services.auth0_service import auth0_service
from ..utils.logging import log_security_event


async def get_current_user(
    authorization: str = Header(..., description="Bearer token from Auth0"),
    db: Session = Depends(get_db),
) -> User:
    """
    Dependency to get current authenticated user from Auth0 JWT token.

    This dependency:
    1. Extracts Bearer token from Authorization header
    2. Verifies JWT signature with Auth0 public key (JWKS)
    3. Validates token expiration and claims
    4. Syncs user to local database if needed
    5. Returns User model instance

    Args:
        authorization: Authorization header with Bearer token
        db: Database session

    Returns:
        User model for authenticated user

    Raises:
        HTTPException: 401 if token is invalid, expired, or user inactive
    """
    # Extract token from "Bearer {token}"
    if not authorization.startswith("Bearer "):
        log_security_event("auth_failed", details={"reason": "invalid_header_format"})
        raise HTTPException(
            status_code=401,
            detail="Invalid authorization header format. Expected 'Bearer <token>'"
        )

    token = authorization[7:]  # Remove "Bearer " prefix

    try:
        # Verify JWT token with Auth0
        payload = auth0_service.verify_token(token)

        # Extract Auth0 user ID from token claims
        auth0_user_id = payload.get("sub")
        if not auth0_user_id:
            log_security_event("auth_failed", details={"reason": "missing_sub_claim"})
            raise HTTPException(status_code=401, detail="Invalid token: missing subject")

        # Sync user to local database (creates if new, updates if existing)
        user = auth0_service.sync_user_to_db(db, payload)

        # Check if user account is active
        if not user.is_active:
            log_security_event("auth_failed", user_id=user.id, details={"reason": "inactive_account"})
            raise HTTPException(status_code=403, detail="User account is inactive")

        # Log successful authentication
        log_security_event("user_authenticated", user_id=user.id, details={"auth0_user_id": auth0_user_id})

        return user

    except JWTError as e:
        # Token validation failed (expired, invalid signature, etc.)
        log_security_event("token_validation_failed", details={"error": str(e)})
        raise HTTPException(
            status_code=401,
            detail=f"Token validation failed: {str(e)}"
        )
    except ValueError as e:
        # Other validation errors (JWKS fetch failed, etc.)
        log_security_event("auth_failed", details={"error": str(e)})
        raise HTTPException(
            status_code=401,
            detail=f"Authentication failed: {str(e)}"
        )


async def get_current_active_user(
    current_user: User = Depends(get_current_user),
) -> User:
    """
    Dependency to ensure current user is active.
    Use this for endpoints that should only be accessible to active users.

    Args:
        current_user: User from get_current_user dependency

    Returns:
        Active user

    Raises:
        HTTPException: 403 if user is inactive
    """
    if not current_user.is_active:
        raise HTTPException(status_code=403, detail="Inactive user account")

    return current_user
