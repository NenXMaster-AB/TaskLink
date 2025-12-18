"""Auth0 integration service for JWT validation and user management."""
import requests
from datetime import datetime, timezone
from typing import Dict, Optional
from jose import jwt, JWTError
from sqlalchemy.orm import Session

from ..config import settings
from ..models.user import User
from ..utils.logging import get_logger, log_security_event

logger = get_logger(__name__)


class Auth0Service:
    """Service for Auth0 authentication and user management."""

    def __init__(self):
        self.domain = settings.AUTH0_DOMAIN
        self.api_identifier = settings.AUTH0_API_IDENTIFIER
        self.algorithms = settings.AUTH0_ALGORITHMS
        self._jwks_cache: Optional[Dict] = None

    def get_jwks(self) -> Dict:
        """
        Fetch Auth0 JWKS (JSON Web Key Set) for JWT signature verification.
        Caches the result to avoid repeated requests.
        """
        if self._jwks_cache:
            return self._jwks_cache

        jwks_url = f"https://{self.domain}/.well-known/jwks.json"
        try:
            response = requests.get(jwks_url, timeout=10)
            response.raise_for_status()
            self._jwks_cache = response.json()
            logger.info(f"Fetched JWKS from Auth0: {jwks_url}")
            return self._jwks_cache
        except requests.RequestException as e:
            logger.error(f"Failed to fetch JWKS from Auth0: {e}")
            raise ValueError(f"Could not fetch JWKS from Auth0: {e}")

    def verify_token(self, token: str) -> Dict:
        """
        Verify and decode Auth0 JWT token.

        Args:
            token: JWT access token from Auth0

        Returns:
            Decoded token payload with user claims

        Raises:
            JWTError: If token is invalid, expired, or has wrong signature
        """
        try:
            # Get JWKS for signature verification
            jwks = self.get_jwks()

            # Get the key ID from token header
            unverified_header = jwt.get_unverified_header(token)
            rsa_key = {}

            for key in jwks["keys"]:
                if key["kid"] == unverified_header["kid"]:
                    rsa_key = {
                        "kty": key["kty"],
                        "kid": key["kid"],
                        "use": key["use"],
                        "n": key["n"],
                        "e": key["e"]
                    }
                    break

            if not rsa_key:
                raise JWTError("Unable to find appropriate key in JWKS")

            # Verify and decode token
            payload = jwt.decode(
                token,
                rsa_key,
                algorithms=self.algorithms,
                audience=self.api_identifier,
                issuer=f"https://{self.domain}/"
            )

            logger.debug(f"Token verified successfully for user: {payload.get('sub')}")
            return payload

        except JWTError as e:
            logger.warning(f"JWT verification failed: {e}")
            log_security_event("token_validation_failed", details={"error": str(e)})
            raise

    def get_user_info(self, access_token: str) -> Dict:
        """
        Get user information from Auth0 /userinfo endpoint.

        Args:
            access_token: Valid Auth0 access token

        Returns:
            User information from Auth0
        """
        userinfo_url = f"https://{self.domain}/userinfo"
        headers = {"Authorization": f"Bearer {access_token}"}

        try:
            response = requests.get(userinfo_url, headers=headers, timeout=10)
            response.raise_for_status()
            user_info = response.json()
            logger.info(f"Fetched user info for: {user_info.get('sub')}")
            return user_info
        except requests.RequestException as e:
            logger.error(f"Failed to fetch user info from Auth0: {e}")
            raise ValueError(f"Could not fetch user info: {e}")

    def sync_user_to_db(self, db: Session, auth0_user: Dict) -> User:
        """
        Sync Auth0 user to local database.
        Creates new user if not exists, updates existing user.

        Args:
            db: Database session
            auth0_user: User data from Auth0 (from token payload or /userinfo)

        Returns:
            User model instance
        """
        auth0_user_id = auth0_user.get("sub")
        email = auth0_user.get("email")

        if not auth0_user_id:
            raise ValueError("Auth0 user ID (sub) is required")

        # Try to find existing user
        user = db.query(User).filter(User.auth0_user_id == auth0_user_id).first()

        if user:
            # Update existing user
            user.email = email or user.email
            user.full_name = auth0_user.get("name") or user.full_name
            user.picture_url = auth0_user.get("picture") or user.picture_url
            user.email_verified = 1 if auth0_user.get("email_verified") else 0
            user.last_login_at = datetime.now(timezone.utc)
            user.updated_at = datetime.now(timezone.utc)

            logger.info(f"Updated existing user: {user.id} ({auth0_user_id})")
        else:
            # Create new user
            user = User(
                auth0_user_id=auth0_user_id,
                email=email,
                full_name=auth0_user.get("name"),
                picture_url=auth0_user.get("picture"),
                email_verified=1 if auth0_user.get("email_verified") else 0,
                is_active=1,
                last_login_at=datetime.now(timezone.utc)
            )
            db.add(user)
            logger.info(f"Created new user from Auth0: {auth0_user_id}")
            log_security_event("user_synced", details={"auth0_user_id": auth0_user_id, "new_user": True})

        db.commit()
        db.refresh(user)

        return user


# Global instance
auth0_service = Auth0Service()
