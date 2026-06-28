import logging
from pathlib import Path

from app.config import settings
from app.db.base import Base
from app.db.session import engine, verify_database_connection

logger = logging.getLogger(__name__)


async def init_database() -> None:
    await verify_database_connection()

    if settings.local_mode:
        Path("data").mkdir(exist_ok=True)
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        logger.info("Local SQLite schema ensured")
