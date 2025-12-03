"""Rate limiting middleware using slowapi."""
from slowapi import Limiter
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from fastapi import Request, Response
from starlette.status import HTTP_429_TOO_MANY_REQUESTS

# Create limiter instance
# Note: headers_enabled=False for async compatibility
limiter = Limiter(
    key_func=get_remote_address,
    default_limits=["100/minute"],  # Global default
    headers_enabled=False,  # Disable header injection for async endpoints
)


async def rate_limit_exceeded_handler(request: Request, exc: RateLimitExceeded) -> Response:
    """Custom handler for rate limit exceeded."""
    return Response(
        content=f"Rate limit exceeded: {exc.detail}",
        status_code=HTTP_429_TOO_MANY_REQUESTS,
        headers={"Retry-After": str(exc.detail)},
    )
