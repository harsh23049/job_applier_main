"""
Database configuration and session management.
Handles SQLAlchemy engine creation, session management, and database operations.
"""

from sqlalchemy import create_engine, Engine, text, event, pool
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool, QueuePool
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from typing import Generator, AsyncGenerator
from contextlib import asynccontextmanager
import logging
import time
import asyncio

from .settings import get_settings

logger = logging.getLogger(__name__)


class DatabaseManager:
    """Database connection and session manager."""
    
    def __init__(self):
        self.settings = get_settings()
        self._engine: Engine = None
        self._session_factory = None
        self._base = declarative_base()
    
    @property
    def engine(self) -> Engine:
        """Get or create database engine."""
        if self._engine is None:
            self._engine = self._create_engine()
        return self._engine
    
    @property
    def session_factory(self):
        """Get or create session factory."""
        if self._session_factory is None:
            self._session_factory = sessionmaker(
                autocommit=False, 
                autoflush=False, 
                bind=self.engine
            )
        return self._session_factory
    
    @property
    def base(self):
        """Get SQLAlchemy declarative base."""
        return self._base
    
    def _create_engine(self) -> Engine:
        """Create database engine based on configuration."""
        database_url = self.settings.database.url
        
        if database_url.startswith("sqlite"):
            # SQLite configuration for development
            return create_engine(
                database_url,
                connect_args={"check_same_thread": False},
                poolclass=StaticPool,
                echo=self.settings.database.echo
            )
        else:
            # PostgreSQL configuration for production
            return create_engine(
                database_url,
                pool_size=self.settings.database.pool_size,
                max_overflow=self.settings.database.max_overflow,
                pool_pre_ping=True,
                pool_recycle=3600,
                echo=self.settings.database.echo
            )
    
    def get_session(self) -> Generator[Session, None, None]:
        """
        Get database session with proper error handling.
        Used as FastAPI dependency.
        """
        session = self.session_factory()
        try:
            yield session
        except Exception:
            logger.error("Database session error occurred", exc_info=True)
            session.rollback()
            raise
        finally:
            session.close()
    
    def create_tables(self) -> None:
        """Create all database tables."""
        try:
            self._base.metadata.create_all(bind=self.engine)
            logger.info("Database tables created successfully")
        except Exception as e:
            logger.error("Error creating database tables", exc_info=True)
            raise RuntimeError("Failed to initialize database tables") from e
    
    def drop_tables(self) -> None:
        """Drop all database tables (for testing)."""
        try:
            self._base.metadata.drop_all(bind=self.engine)
            logger.info("Database tables dropped successfully")
        except Exception as e:
            logger.error("Error dropping database tables", exc_info=True)
            raise RuntimeError("Failed to drop database tables") from e
    
    def check_connection(self) -> bool:
        """Check if database connection is working."""
        try:
            with self.engine.connect() as connection:
                from sqlalchemy import text
                connection.execute(text("SELECT 1"))
            return True
        except Exception as e:
            logger.error(f"Database connection check failed: {e}")
            return False


# Global database manager instance
db_manager = DatabaseManager()

# Backwards compatibility exports
engine = db_manager.engine
SessionLocal = db_manager.session_factory
Base = db_manager.base
get_db = db_manager.get_session
create_tables = db_manager.create_tables
drop_tables = db_manager.drop_tables
