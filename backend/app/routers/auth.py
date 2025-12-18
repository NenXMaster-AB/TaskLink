"""Authentication router for Auth0 integration."""
import secrets
from urllib.parse import urlencode
from fastapi import APIRouter, Request, HTTPException, Query, Depends
from sqlalchemy.orm import Session
import requests

from ..config import settings
from ..database import get_db
from ..schemas.auth import LoginURLResponse, TokenResponse, LogoutURLResponse
from ..services.auth0_service import auth0_service
from ..dependencies.auth import get_current_user
from ..models.user import User
from ..schemas.user import UserResponse
from ..utils.logging import log_security_event, get_logger
from ..middleware.rate_limit import limiter

logger = get_logger(__name__)
router = APIRouter()


@router.get("/login", response_model=LoginURLResponse)
@limiter.limit("10/minute")
async def login(request: Request):
    """
    Generate Auth0 login URL for user authentication.

    Returns redirect URL to Auth0 Universal Login page.
    User should be redirected to this URL to authenticate.
    """
    # Generate random state for CSRF protection
    state = secrets.token_urlsafe(32)

    # Build Auth0 authorization URL
    auth_params = {
        "response_type": "code",
        "client_id": settings.AUTH0_CLIENT_ID,
        "redirect_uri": f"{request.base_url}api/auth/callback".replace("http://", "http://").replace("https://", "https://"),
        "scope": "openid profile email",
        "state": state,
        "audience": settings.AUTH0_API_IDENTIFIER,
    }

    login_url = f"https://{settings.AUTH0_DOMAIN}/authorize?{urlencode(auth_params)}"

    logger.info("Generated Auth0 login URL")

    return LoginURLResponse(login_url=login_url)


@router.get("/callback", response_model=TokenResponse)
@limiter.limit("10/minute")
async def callback(
    request: Request,
    code: str = Query(..., description="Authorization code from Auth0"),
    state: str = Query(..., description="State parameter for CSRF protection"),
    db: Session = Depends(get_db)
):
    """
    Handle Auth0 callback after user authentication.

    Exchanges authorization code for access tokens and syncs user to database.
    """
    # Exchange authorization code for tokens
    token_url = f"https://{settings.AUTH0_DOMAIN}/oauth/token"
    token_data = {
        "grant_type": "authorization_code",
        "client_id": settings.AUTH0_CLIENT_ID,
        "client_secret": settings.AUTH0_CLIENT_SECRET,
        "code": code,
        "redirect_uri": f"{request.base_url}api/auth/callback".replace("http://", "http://").replace("https://", "https://"),
    }

    try:
        response = requests.post(token_url, json=token_data, timeout=10)
        response.raise_for_status()
        tokens = response.json()

        # Verify the access token and get user info
        access_token = tokens.get("access_token")
        if not access_token:
            raise HTTPException(status_code=400, detail="No access token received from Auth0")

        # Get user info from Auth0
        user_info = auth0_service.get_user_info(access_token)

        # Sync user to local database
        user = auth0_service.sync_user_to_db(db, user_info)

        log_security_event("user_login", user_id=user.id, details={"auth0_user_id": user.auth0_user_id})

        return TokenResponse(
            access_token=tokens.get("access_token"),
            id_token=tokens.get("id_token", ""),
            token_type="bearer",
            expires_in=tokens.get("expires_in", 86400)
        )

    except requests.RequestException as e:
        logger.error(f"Failed to exchange code for tokens: {e}")
        log_security_event("auth_failed", details={"error": str(e), "stage": "token_exchange"})
        raise HTTPException(status_code=400, detail=f"Failed to authenticate with Auth0: {str(e)}")


@router.post("/logout", response_model=LogoutURLResponse)
@limiter.limit("10/minute")
async def logout(request: Request):
    """
    Generate Auth0 logout URL.

    Returns URL to log user out of Auth0 session.
    """
    logout_params = {
        "client_id": settings.AUTH0_CLIENT_ID,
        "returnTo": settings.FRONTEND_URL,
    }

    logout_url = f"https://{settings.AUTH0_DOMAIN}/v2/logout?{urlencode(logout_params)}"

    logger.info("Generated Auth0 logout URL")
    log_security_event("user_logout")

    return LogoutURLResponse(logout_url=logout_url)


@router.get("/userinfo", response_model=UserResponse)
@limiter.limit("30/minute")
async def get_userinfo(
    request: Request,
    current_user: User = Depends(get_current_user)
):
    """
    Get current authenticated user information.

    Requires valid Auth0 access token in Authorization header.
    """
    return UserResponse.from_orm(current_user)
