"""Shared test fixtures."""

from collections.abc import Iterator
from types import SimpleNamespace

import pytest
from fastapi import FastAPI
from sqlalchemy import Engine, create_engine
from sqlalchemy.pool import StaticPool

from railmind_ai.api.main import app
from railmind_ai.auth.security import get_current_user
from railmind_ai.persistence import models as _models  # noqa: F401
from railmind_ai.persistence.base import Base


@pytest.fixture
def sqlite_engine() -> Iterator[Engine]:
    """Create an isolated in-memory SQLite database for tests."""
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    try:
        yield engine
    finally:
        engine.dispose()


@pytest.fixture(autouse=True)
def signed_in_for_existing_api_tests() -> Iterator[None]:
    """Keep earlier route tests focused on their domain behavior."""
    app.dependency_overrides[get_current_user] = lambda: SimpleNamespace(
        id=1, email="test@example.invalid", display_name="Test Viewer", role="admin", is_active=True
    )
    yield
    app.dependency_overrides.pop(get_current_user, None)


@pytest.fixture
def unauthenticated_app() -> Iterator[FastAPI]:
    """Expose real bearer-token checks to the account and authorization tests."""
    existing = app.dependency_overrides.pop(get_current_user, None)
    yield app
    if existing is not None:
        app.dependency_overrides[get_current_user] = existing
