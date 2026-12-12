"""Signup, sign-in, profile, and administrator-only account management."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from railmind_ai.auth.security import (
    create_access_token,
    get_current_user,
    hash_password,
    require_admin,
    verify_login_password,
)
from railmind_ai.persistence.database import get_session
from railmind_ai.persistence.models import User
from railmind_ai.schemas.auth import (
    LoginRequest,
    LoginResponse,
    RoleUpdateRequest,
    SignupRequest,
    UserResponse,
)

router = APIRouter(prefix="/api/v1", tags=["accounts"])
admin_router = APIRouter(
    prefix="/api/v1/admin",
    tags=["account administration"],
    dependencies=[Depends(require_admin)],
)


@router.post("/auth/signup", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def signup(request: SignupRequest, session: Session = Depends(get_session)) -> User:
    """Create a viewer account; only an administrator can change its role later."""
    user = User(
        email=request.email,
        display_name=request.display_name.strip(),
        password_hash=hash_password(request.password),
        role="viewer",
    )
    session.add(user)
    try:
        session.commit()
    except IntegrityError as exc:
        session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        ) from exc
    session.refresh(user)
    return user


@router.post("/auth/login", response_model=LoginResponse)
def login(request: LoginRequest, session: Session = Depends(get_session)) -> LoginResponse:
    """Verify credentials and return a short-lived bearer token."""
    user = session.scalar(select(User).where(User.email == request.email))
    if not verify_login_password(request.password, user.password_hash if user else None):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email or password is incorrect.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if user is None or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This account is inactive. Please contact the project administrator.",
        )
    token, lifetime = create_access_token(user.id)
    return LoginResponse(access_token=token, expires_in_seconds=lifetime, user=user)


@router.get("/auth/me", response_model=UserResponse)
def current_profile(user: User = Depends(get_current_user)) -> User:
    """Return the signed-in account profile."""
    return user


@admin_router.get("/users", response_model=list[UserResponse])
def list_users(session: Session = Depends(get_session)) -> list[User]:
    """List accounts for the administrator's local user-management panel."""
    return list(session.scalars(select(User).order_by(User.created_at, User.id)).all())


@admin_router.patch("/users/{user_id}/role", response_model=UserResponse)
def change_user_role(
    user_id: int,
    request: RoleUpdateRequest,
    session: Session = Depends(get_session),
) -> User:
    """Change one account role without allowing the last admin to be removed."""
    user = session.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Account not found.")
    if user.role == "admin" and request.role != "admin":
        active_admin_count = session.scalar(
            select(func.count())
            .select_from(User)
            .where(User.role == "admin", User.is_active.is_(True))
        )
        if active_admin_count <= 1:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Promote another account to admin before changing the last admin's role.",
            )
    user.role = request.role
    session.commit()
    session.refresh(user)
    return user
