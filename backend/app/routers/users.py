"""User management router."""
from fastapi import APIRouter, Request, Depends
from sqlalchemy.orm import Session

from ..database import get_db
from ..dependencies.auth import get_current_user, get_current_active_user
from ..models.user import User
from ..models.task import Task
from ..schemas.user import UserResponse, UserUpdateRequest
from ..schemas.task import TasksListResponse
from ..middleware.rate_limit import limiter
from ..utils.logging import get_logger

logger = get_logger(__name__)
router = APIRouter()


@router.get("/me", response_model=UserResponse)
@limiter.limit("30/minute")
async def get_current_user_profile(
    request: Request,
    current_user: User = Depends(get_current_user)
):
    """
    Get current authenticated user's profile.

    Requires valid Auth0 access token in Authorization header.
    """
    logger.info(f"User {current_user.id} fetched their profile")
    return UserResponse.from_orm(current_user)


@router.patch("/me", response_model=UserResponse)
@limiter.limit("10/minute")
async def update_current_user_profile(
    request: Request,
    update_data: UserUpdateRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Update current authenticated user's profile.

    Only certain fields can be updated (e.g., full_name).
    Email and auth0_user_id are managed by Auth0.
    """
    # Update allowed fields
    if update_data.full_name is not None:
        current_user.full_name = update_data.full_name

    db.commit()
    db.refresh(current_user)

    logger.info(f"User {current_user.id} updated their profile")

    return UserResponse.from_orm(current_user)


@router.get("/me/tasks", response_model=TasksListResponse)
@limiter.limit("30/minute")
async def get_current_user_tasks(
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get all tasks for the current authenticated user.

    Returns tasks across all of the user's devices.
    """
    tasks = (
        db.query(Task)
        .filter(Task.user_id == current_user.id)
        .order_by(Task.created_at.desc())
        .all()
    )

    logger.info(f"User {current_user.id} fetched {len(tasks)} tasks")

    return TasksListResponse(tasks=tasks)
