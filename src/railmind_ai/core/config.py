"""Application configuration loaded from environment variables and optional .env."""

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import URL, make_url


class Settings(BaseSettings):
    """Runtime settings for local development and deployment."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    db_host: str = "localhost"
    db_port: int = 3306
    db_name: str = "railmind"
    db_user: str = "railmind"
    db_password: str = ""
    database_url_override: str | None = Field(default=None, validation_alias="DATABASE_URL")
    auth_secret_key: str = ""
    auth_token_expire_minutes: int = 480

    @property
    def database_url(self) -> URL:
        if self.database_url_override:
            url = make_url(self.database_url_override)
            if url.drivername == "postgresql":
                url = url.set(drivername="postgresql+psycopg")
            return url
        return URL.create(
            "mysql+mysqlconnector",
            username=self.db_user,
            password=self.db_password or None,
            host=self.db_host,
            port=self.db_port,
            database=self.db_name,
        )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return the cached application settings."""
    return Settings()
