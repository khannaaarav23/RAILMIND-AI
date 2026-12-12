"""Create the first administrator interactively for a local installation."""

from getpass import getpass

from sqlalchemy import select
from sqlalchemy.orm import Session

from railmind_ai.auth.security import hash_password
from railmind_ai.persistence.database import get_engine
from railmind_ai.persistence.models import User


def main() -> None:
    """Prompt locally for the initial administrator account."""
    email = input("Admin email: ").strip().casefold()
    display_name = input("Display name: ").strip()
    password = getpass("Admin password (12+ characters): ")
    if len(password) < 12:
        raise SystemExit("Choose a password of at least 12 characters.")
    with Session(get_engine()) as session:
        if session.scalar(select(User.id).where(User.email == email)) is not None:
            raise SystemExit(
                "That account already exists; ask an existing admin to change its role."
            )
        session.add(
            User(
                email=email,
                display_name=display_name,
                password_hash=hash_password(password),
                role="admin",
            )
        )
        session.commit()
    print(f"Created local administrator account for {email}.")


if __name__ == "__main__":
    main()
