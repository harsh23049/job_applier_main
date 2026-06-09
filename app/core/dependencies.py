"""
Core application dependencies.
Provides dependency injection for services, repositories, and other components.
"""

from functools import lru_cache
from typing import Generator
from sqlalchemy.orm import Session

from app.config.database import db_manager
from app.config.settings import get_settings


def get_database_session() -> Generator[Session, None, None]:
    """
    Get database session dependency.
    Used by FastAPI for dependency injection.
    """
    yield from db_manager.get_session()


@lru_cache()
def get_app_settings():
    """
    Get application settings dependency.
    Cached for performance.
    """
    return get_settings()


# Dependency aliases for FastAPI
DatabaseDep = get_database_session
SettingsDep = get_app_settings
