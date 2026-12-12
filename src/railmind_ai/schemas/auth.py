"""Request and response contracts for local account access."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

UserRole = Literal["viewer", "admin"]


class SignupRequest(BaseModel):
    """A public signup request; role assignment is intentionally not accepted."""

    model_config = ConfigDict(extra="forbid")

    display_name: str = Field(min_length=1, max_length=80)
    email: str = Field(min_length=6, max_length=254)
    password: str = Field(min_length=12, max_length=128)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        normalized = value.strip().casefold()
        if "@" not in normalized or "." not in normalized.rsplit("@", 1)[-1]:
            raise ValueError("Enter a valid email address.")
        if any(character.isspace() for character in normalized):
            raise ValueError("Email addresses cannot contain spaces.")
        return normalized


class LoginRequest(BaseModel):
    """Email and password credentials."""

    model_config = ConfigDict(extra="forbid")

    email: str = Field(min_length=6, max_length=254)
    password: str = Field(min_length=1, max_length=128)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        return value.strip().casefold()


class UserResponse(BaseModel):
    """Safe account fields that may be shown in the application."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    display_name: str
    role: UserRole
    is_active: bool
    created_at: datetime


class LoginResponse(BaseModel):
    """Short-lived bearer token and the current user profile."""

    access_token: str
    token_type: Literal["bearer"] = "bearer"
    expires_in_seconds: int
    user: UserResponse


class RoleUpdateRequest(BaseModel):
    """Admin-only role update; registration cannot set a role."""

    model_config = ConfigDict(extra="forbid")

    role: UserRole
