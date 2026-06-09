"""
Base repository implementation.
Provides common CRUD operations for all entity repositories.
"""

from abc import ABC, abstractmethod
from typing import Type, TypeVar, Generic, List, Optional, Any, Dict
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.config.database import Base

ModelType = TypeVar("ModelType", bound=Base)


class BaseRepository(Generic[ModelType], ABC):
    """
    Base repository class with common CRUD operations.
    
    Args:
        model: SQLAlchemy model class
        session: Database session
    """
    
    def __init__(self, model: Type[ModelType], session: Session):
        self.model = model
        self.session = session
    
    def get(self, id: Any) -> Optional[ModelType]:
        """Get entity by ID."""
        return self.session.query(self.model).filter(self.model.id == id).first()
    
    def get_by_field(self, field_name: str, value: Any) -> Optional[ModelType]:
        """Get entity by specific field value."""
        field = getattr(self.model, field_name)
        return self.session.query(self.model).filter(field == value).first()
    
    def get_all(
        self, 
        skip: int = 0, 
        limit: int = 100,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[ModelType]:
        """Get all entities with optional pagination and filtering."""
        query = self.session.query(self.model)
        
        # Apply filters
        if filters:
            for field, value in filters.items():
                if hasattr(self.model, field):
                    query = query.filter(getattr(self.model, field) == value)
        
        return query.offset(skip).limit(limit).all()
    
    def count(self, filters: Optional[Dict[str, Any]] = None) -> int:
        """Count entities with optional filtering."""
        query = self.session.query(self.model)
        
        if filters:
            for field, value in filters.items():
                if hasattr(self.model, field):
                    query = query.filter(getattr(self.model, field) == value)
        
        return query.count()
    
    def create(self, entity_data: Dict[str, Any]) -> ModelType:
        """Create new entity."""
        try:
            entity = self.model(**entity_data)
            self.session.add(entity)
            self.session.commit()
            self.session.refresh(entity)
            return entity
        except IntegrityError as e:
            self.session.rollback()
            raise ValueError(f"Entity creation failed: {str(e)}") from e
    
    def update(self, id: Any, update_data: Dict[str, Any]) -> Optional[ModelType]:
        """Update entity by ID."""
        try:
            entity = self.get(id)
            if not entity:
                return None
            
            for field, value in update_data.items():
                if hasattr(entity, field):
                    setattr(entity, field, value)
            
            self.session.commit()
            self.session.refresh(entity)
            return entity
        except IntegrityError as e:
            self.session.rollback()
            raise ValueError(f"Entity update failed: {str(e)}") from e
    
    def delete(self, id: Any) -> bool:
        """Delete entity by ID."""
        try:
            entity = self.get(id)
            if not entity:
                return False
            
            self.session.delete(entity)
            self.session.commit()
            return True
        except IntegrityError as e:
            self.session.rollback()
            raise ValueError(f"Entity deletion failed: {str(e)}") from e
    
    def exists(self, id: Any) -> bool:
        """Check if entity exists by ID."""
        return self.session.query(self.model).filter(self.model.id == id).first() is not None
    
    def bulk_create(self, entities_data: List[Dict[str, Any]]) -> List[ModelType]:
        """Create multiple entities in bulk."""
        try:
            entities = [self.model(**data) for data in entities_data]
            self.session.add_all(entities)
            self.session.commit()
            
            for entity in entities:
                self.session.refresh(entity)
            
            return entities
        except IntegrityError as e:
            self.session.rollback()
            raise ValueError(f"Bulk creation failed: {str(e)}") from e
    
    def bulk_update(self, updates: List[Dict[str, Any]]) -> List[ModelType]:
        """Update multiple entities in bulk."""
        try:
            updated_entities = []
            
            for update in updates:
                entity_id = update.pop('id')
                entity = self.update(entity_id, update)
                if entity:
                    updated_entities.append(entity)
            
            return updated_entities
        except Exception as e:
            self.session.rollback()
            raise ValueError(f"Bulk update failed: {str(e)}") from e
    
    def search(
        self, 
        search_term: str, 
        search_fields: List[str],
        skip: int = 0,
        limit: int = 100
    ) -> List[ModelType]:
        """Search entities by term in specified fields."""
        query = self.session.query(self.model)
        
        # Build search conditions
        conditions = []
        for field in search_fields:
            if hasattr(self.model, field):
                field_attr = getattr(self.model, field)
                conditions.append(field_attr.ilike(f"%{search_term}%"))
        
        if conditions:
            from sqlalchemy import or_
            query = query.filter(or_(*conditions))
        
        return query.offset(skip).limit(limit).all()


class ReadOnlyRepository(BaseRepository[ModelType]):
    """
    Read-only repository for entities that shouldn't be modified.
    """
    
    def create(self, entity_data: Dict[str, Any]) -> ModelType:
        """Disabled for read-only repository."""
        raise NotImplementedError("Create operation not allowed in read-only repository")
    
    def update(self, id: Any, update_data: Dict[str, Any]) -> Optional[ModelType]:
        """Disabled for read-only repository."""
        raise NotImplementedError("Update operation not allowed in read-only repository")
    
    def delete(self, id: Any) -> bool:
        """Disabled for read-only repository."""
        raise NotImplementedError("Delete operation not allowed in read-only repository")
    
    def bulk_create(self, entities_data: List[Dict[str, Any]]) -> List[ModelType]:
        """Disabled for read-only repository."""
        raise NotImplementedError("Bulk create operation not allowed in read-only repository")
    
    def bulk_update(self, updates: List[Dict[str, Any]]) -> List[ModelType]:
        """Disabled for read-only repository."""
        raise NotImplementedError("Bulk update operation not allowed in read-only repository")
