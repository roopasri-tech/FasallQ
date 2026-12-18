"""Database schema initialization helper."""

import logging
from app.database.base import Base
from app.database.session import engine
import app.models  # noqa: F401 - ensures all ORM models are registered

logger = logging.getLogger(__name__)


def init_db() -> None:
    """Create all tables if they do not exist (safe for local dev and fresh DBs)."""
    Base.metadata.create_all(bind=engine)
    logger.info("Database schema verified / initialized.")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    init_db()
