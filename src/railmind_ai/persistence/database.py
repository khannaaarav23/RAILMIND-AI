"""Database engine and request-scoped session helpers."""

from collections.abc import Iterator
from functools import lru_cache

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session

from railmind_ai.core.config import get_settings


@lru_cache(maxsize=1)
def get_engine() -> Engine:
    """Create the shared SQLAlchemy engine on first use."""
    return create_engine(get_settings().database_url, pool_pre_ping=True)


def get_session() -> Iterator[Session]:
    """Yield a session and close it after the request finishes."""
    with Session(get_engine()) as session:
        yield session
