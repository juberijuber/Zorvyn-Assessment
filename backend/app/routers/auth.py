from fastapi import APIRouter, HTTPException, status
from app.models.user import UserRegister, LoginRequest, TokenResponse, UserResponse
from app.services.user_service import get_user_by_email, create_user
from app.services.auth_service import verify_password, create_access_token
from app.dependencies import get_current_user
from fastapi import Depends

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/register", response_model=UserResponse, status_code=201)
def register(data: UserRegister):
    """Register a new user. Default role is 'viewer'."""
    from app.models.user import UserCreate
    user = create_user(UserCreate(**data.model_dump()))
    return user


@router.post("/login", response_model=TokenResponse)
def login(data: LoginRequest):
    """Authenticate and receive a JWT token."""
    user = get_user_by_email(data.email)
    if not user or not verify_password(data.password, user["password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )
    if user["status"] == "inactive":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is inactive. Contact an administrator.",
        )
    token = create_access_token({"sub": str(user["id"]), "role": user["role"]})
    return {"access_token": token, "user": user}


@router.get("/me", response_model=UserResponse)
def me(current_user: dict = Depends(get_current_user)):
    """Get the currently authenticated user's profile."""
    return current_user
