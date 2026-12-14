"""Apply database migrations, seed an empty deployment, and start the web app."""

import os
import subprocess
import sys

from sqlalchemy import select
from sqlalchemy.orm import Session

from railmind_ai.auth.security import hash_password
from railmind_ai.persistence.database import get_engine
from railmind_ai.persistence.models import Station, User


def bootstrap_admin_from_environment() -> None:
    """Create the first hosted admin or recover its role once when requested."""
    email = os.environ.get("BOOTSTRAP_ADMIN_EMAIL", "").strip().casefold()
    display_name = os.environ.get("BOOTSTRAP_ADMIN_NAME", "").strip()
    password = os.environ.get("BOOTSTRAP_ADMIN_PASSWORD", "")
    recover_existing = os.environ.get("BOOTSTRAP_ADMIN_RECOVER", "").strip().casefold() in {
        "1",
        "true",
        "yes",
    }

    if recover_existing:
        if not email:
            raise RuntimeError("Set BOOTSTRAP_ADMIN_EMAIL for the one-time admin recovery.")
        with Session(get_engine()) as session:
            user = session.scalar(select(User).where(User.email == email))
            if user is None:
                print(
                    "Admin recovery found no account for the configured email; "
                    "existing accounts were left unchanged."
                )
                return
            if user.role != "admin":
                user.role = "admin"
                session.commit()
                print("Promoted the configured bootstrap account to administrator for recovery.")
        return

    configured = (bool(email), bool(display_name), bool(password))
    if not any(configured):
        return
    if not all(configured):
        raise RuntimeError("Set all three BOOTSTRAP_ADMIN_* variables or remove all three.")
    if len(password) < 12:
        raise RuntimeError("BOOTSTRAP_ADMIN_PASSWORD must contain at least 12 characters.")

    with Session(get_engine()) as session:
        user = session.scalar(select(User).where(User.email == email))
        if user is not None:
            return

        admin_id = session.scalar(select(User.id).where(User.role == "admin").limit(1))
        if admin_id is not None:
            return

        user = User(
            email=email,
            display_name=display_name,
            password_hash=hash_password(password),
            role="admin",
        )
        session.add(user)
        session.commit()


def main() -> None:
    """Prepare a new or existing database without reseeding populated deployments."""
    subprocess.run([sys.executable, "-m", "alembic", "upgrade", "head"], check=True)

    with Session(get_engine()) as session:
        has_stations = session.scalar(select(Station.code).limit(1)) is not None

    if not has_stations:
        subprocess.run([sys.executable, "-m", "railmind_ai.persistence.seed"], check=True)

    bootstrap_admin_from_environment()

    port = os.environ.get("PORT", "8000")
    os.execv(
        sys.executable,
        [
            sys.executable,
            "-m",
            "uvicorn",
            "railmind_ai.api.main:app",
            "--host",
            "0.0.0.0",
            "--port",
            port,
        ],
    )


if __name__ == "__main__":
    main()
