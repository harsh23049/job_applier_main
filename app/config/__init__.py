"""
Configuration module for Smart Resume Optimizer.
Handles application settings, database configuration, and environment management.
"""

from .settings import get_settings, create_directories
from .database import create_tables, db_manager

__all__ = ["get_settings", "create_directories", "create_tables", "db_manager"]
