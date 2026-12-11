"""Shared test fixtures."""

from collections.abc import Iterator

import pytest
from sqlalchemy import Engine, create_engine
from sqlalchemy.pool import StaticPool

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
