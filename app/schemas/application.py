"""
Application Pydantic schemas.
Request/response models for Application endpoints.
"""

from datetime import datetime
from typing import Optional, List
from pydantic import Field

from .base import BaseSchema, BaseResponse


class ApplicationBase(BaseSchema):
    """Base Application schema with common fields."""
    
    # TODO: Add common fields for Application
    name: str = Field(..., description="Application name")


class ApplicationCreate(ApplicationBase):
    """Schema for Application creation."""
    
    # TODO: Add creation-specific fields
    pass


class ApplicationUpdate(BaseSchema):
    """Schema for Application updates."""
    
    # TODO: Add update-specific fields (make optional)
    name: Optional[str] = Field(None, description="Application name")


class ApplicationResponse(BaseResponse):
    """Schema for Application response."""
    
    # TODO: Add response fields
    name: str = Field(..., description="Application name")


class ApplicationList(BaseSchema):
    """Schema for Application list response."""
    
    items: List[ApplicationResponse] = Field(..., description="List of applications")
    total: int = Field(..., description="Total count")
