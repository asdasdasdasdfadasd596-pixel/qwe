"""Helpers for SQLAlchemy async engine (SSL for cloud PostgreSQL)."""
import ssl


def _needs_ssl(database_url: str) -> bool:
    if not database_url.startswith("postgresql"):
        return False
    if "sslmode=disable" in database_url:
        return False
    if any(marker in database_url for marker in ("localhost", "127.0.0.1", "@db:", "@postgres:")):
        return False
    return True


def asyncpg_connect_args(database_url: str) -> dict:
    if _needs_ssl(database_url):
        return {"ssl": ssl.create_default_context()}
    return {}
