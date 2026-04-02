from fastapi import APIRouter, Depends, Query
from app.models.user import UserCreate, UserUpdate, UserStatusUpdate, UserResponse
from app.services import user_service
from app.dependencies import require_role

router = APIRouter(prefix="/users", tags=["Users"])

# All user-management routes require admin role
admin_only = Depends(require_role("admin"))


@router.get("/", summary="List all users (Admin)")
def list_users(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    _: dict = admin_only,
):
    """Paginated list of all users."""
    return user_service.get_all_users(page=page, limit=limit)


@router.get("/{user_id}", response_model=UserResponse, summary="Get user by ID (Admin)")
def get_user(user_id: int, _: dict = admin_only):
    from fastapi import HTTPException
    user = user_service.get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.post("/", response_model=UserResponse, status_code=201, summary="Create user (Admin)")
def create_user(data: UserCreate, _: dict = admin_only):
    """Admin creates a user with any role."""
    return user_service.create_user(data)


@router.put("/{user_id}", response_model=UserResponse, summary="Update user (Admin)")
def update_user(user_id: int, data: UserUpdate, _: dict = admin_only):
    """Update user name, email, role, or status."""
    return user_service.update_user(user_id, data)


@router.patch("/{user_id}/status", response_model=UserResponse, summary="Toggle user status (Admin)")
def set_status(user_id: int, data: UserStatusUpdate, _: dict = admin_only):
    """Set a user's status to active or inactive."""
    return user_service.set_user_status(user_id, data.status.value)
