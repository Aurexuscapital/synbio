"""
Database configuration and session management
"""

from sqlmodel import SQLModel, create_engine, Session
from .config import settings
import structlog

logger = structlog.get_logger()

# Create database engine
engine = create_engine(
    settings.postgres_url,
    echo=settings.debug,
    pool_pre_ping=True,
    pool_recycle=300
)


def create_db_and_tables():
    """Create database tables"""
    SQLModel.metadata.create_all(engine)
    logger.info("Database tables created")


def get_session():
    """Get database session"""
    with Session(engine) as session:
        yield session



