"""
UserRepository for User entity.
Data access layer for User operations.
"""

from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session

from app.repositories.base import BaseRepository
from app.models.user import User


class UserRepository(BaseRepository[User]):
    """Repository for User entity operations."""
    
    def __init__(self, session: Session):
        super().__init__(User, session)
    
    # TODO: Add custom query methods specific to User
    
    def find_by_example_field(self, value: str) -> Optional[User]:
        """Example custom query method."""
        return self.session.query(self.model).filter(
            # TODO: Add appropriate filter
        ).first()
