import logging
from urllib.parse import parse_qs, urlencode, urlparse, urlunparse

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

logger = logging.getLogger(__name__)

# libpq-параметры, которые asyncpg не понимает в query string
_ASYNCPG_UNSUPPORTED_QUERY_PARAMS = frozenset(
    {"channel_binding", "sslmode", "sslcert", "sslkey", "sslrootcert"}
)


def _normalize_postgres_url(url: str) -> str:
    url = url.strip()
    if not url:
        return url

    if url.startswith("postgres://"):
        url = "postgresql+asyncpg://" + url[len("postgres://") :]
    elif url.startswith("postgresql://") and "+asyncpg" not in url:
        url = "postgresql+asyncpg://" + url[len("postgresql://") :]

    parsed = urlparse(url)
    if not parsed.query:
        return url

    params = parse_qs(parsed.query, keep_blank_values=True)
    for key in _ASYNCPG_UNSUPPORTED_QUERY_PARAMS:
        params.pop(key, None)

    new_query = urlencode({k: v[0] for k, v in params.items() if v}, doseq=False)
    return urlunparse(parsed._replace(query=new_query))


def mask_database_url(url: str) -> str:
    try:
        parsed = urlparse(url)
        if not parsed.password:
            return url
        netloc = parsed.netloc.replace(f":{parsed.password}@", ":***@")
        return urlunparse(parsed._replace(netloc=netloc))
    except Exception:
        return "<invalid database url>"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        populate_by_name=True,
    )

    bot_token: str = ""
    admin_ids: str = ""
    admin_usernames: str = ""
    local_mode: bool = False

    database_url_raw: str | None = Field(default=None, validation_alias="DATABASE_URL")
    redis_url_raw: str | None = Field(default=None, validation_alias="REDIS_URL")

    postgres_host: str = "localhost"
    postgres_port: int = 5432
    postgres_db: str = "ticket_bot"
    postgres_user: str = "bot"
    postgres_password: str = "bot_password"

    redis_host: str = "localhost"
    redis_port: int = 6379
    redis_db: int = 0

    reminder_timeout_minutes: int = 10

    @property
    def database_url(self) -> str:
        if self.local_mode:
            return "sqlite+aiosqlite:///data/bot.db"
        if self.database_url_raw and self.database_url_raw.strip():
            return _normalize_postgres_url(self.database_url_raw)
        return (
            f"postgresql+asyncpg://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )

    @property
    def database_url_source(self) -> str:
        if self.local_mode:
            return "local_mode (sqlite)"
        if self.database_url_raw and self.database_url_raw.strip():
            return "DATABASE_URL"
        return "POSTGRES_* (fallback)"

    @property
    def redis_url(self) -> str:
        if self.redis_url_raw:
            return self.redis_url_raw
        return f"redis://{self.redis_host}:{self.redis_port}/{self.redis_db}"

    @property
    def admin_id_list(self) -> list[int]:
        if not self.admin_ids.strip():
            return []
        return [int(x.strip()) for x in self.admin_ids.split(",") if x.strip()]

    @property
    def admin_username_list(self) -> list[str]:
        if not self.admin_usernames.strip():
            return []
        return [
            x.strip().lstrip("@").lower()
            for x in self.admin_usernames.split(",")
            if x.strip()
        ]

    def log_database_config(self) -> None:
        logger.info(
            "DB config: source=%s url=%s",
            self.database_url_source,
            mask_database_url(self.database_url),
        )

    def is_admin(self, telegram_id: int, username: str | None = None) -> bool:
        if telegram_id in self.admin_id_list:
            return True
        if username and username.lower() in self.admin_username_list:
            return True
        return False


settings = Settings()
