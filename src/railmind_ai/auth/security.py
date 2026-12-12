"""Password hashing, signed tokens, and request identity dependencies."""

from datetime import UTC, datetime, timedelta

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt.exceptions import InvalidTokenError
from pwdlib import PasswordHash
from sqlalchemy import select
from sqlalchemy.orm import Session

from railmind_ai.core.config import get_settings
from railmind_ai.persistence.database import get_session
from railmind_ai.persistence.models import User

ALGORITHM = "HS256"
password_hasher = PasswordHash.recommended()
bearer_scheme = HTTPBearer(auto_error=False)
_DUMMY_PASSWORD_HASH = password_hasher.hash("not-a-real-password-used-for-timing")


def hash_password(password: str) -> str:
    """Hash a password with the recommended Argon2 implementation."""
    return password_hasher.hash(password)


def verify_password(password: str, hashed_password: str) -> bool:
    """Compare a password with a stored hash."""
    return password_hasher.verify(password, hashed_password)


def _signing_secret() -> str:
    secret = get_settings().auth_secret_key
    if len(secret) < 32 or "replace_with" in secret.casefold():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Account access is not configured. Set AUTH_SECRET_KEY in the local .env file.",
        )
    return secret


def create_access_token(user_id: int) -> tuple[str, int]:
    """Create an eight-hour-by-default signed token for the current account."""
    settings = get_settings()
    lifetime = max(5, settings.auth_token_expire_minutes) * 60
    now = datetime.now(UTC)
    token = jwt.encode(
        {"sub": str(user_id), "iat": now, "exp": now + timedelta(seconds=lifetime)},
        _signing_secret(),
        algorithm=ALGORITHM,
    )
    return token, lifetime


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    session: Session = Depends(get_session),
) -> User:
    """Resolve a bearer token to an active database account."""
    if credentials is None or credentials.scheme.casefold() != "bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Sign in to access this resource.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    try:
        payload = jwt.decode(
            credentials.credentials,
            _signing_secret(),
            algorithms=[ALGORITHM],
            options={"require": ["sub", "exp"]},
        )
        user_id = int(payload["sub"])
    except (InvalidTokenError, KeyError, TypeError, ValueError) as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Your sign-in has expired or is invalid. Please sign in again.",
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc

    user = session.scalar(select(User).where(User.id == user_id))
    if user is None or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="This account is not active. Please contact the project administrator.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user


def require_admin(user: User = Depends(get_current_user)) -> User:
    """Allow only active administrators to manage account roles."""
    if user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Administrator access is required.",
        )
    return user


def verify_login_password(password: str, stored_hash: str | None) -> bool:
    """Verify credentials without making unknown emails a fast-path."""
    return (
        password_hasher.verify(password, stored_hash or _DUMMY_PASSWORD_HASH)
        and stored_hash is not None
    )
