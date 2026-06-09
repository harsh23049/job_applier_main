"""
Resume Pydantic schemas.
Request/response models for Resume endpoints.
"""

from datetime import datetime
from typing import Optional, List
from pydantic import Field

from .base import BaseSchema, BaseResponse


class ResumeBase(BaseSchema):
    """Base Resume schema with common fields."""
    
    # TODO: Add common fields for Resume
    name: str = Field(..., description="Resume name")


class ResumeCreate(ResumeBase):
    """Schema for Resume creation."""
    
    # TODO: Add creation-specific fields
    pass


class ResumeUpdate(BaseSchema):
    """Schema for Resume updates."""
    
    # TODO: Add update-specific fields (make optional)
    name: Optional[str] = Field(None, description="Resume name")


class ResumeResponse(BaseResponse):
    """Schema for Resume response."""
    
    # TODO: Add response fields
    name: str = Field(..., description="Resume name")


class ResumeList(BaseSchema):
    """Schema for Resume list response."""
    
    items: List[ResumeResponse] = Field(..., description="List of resumes")
    total: int = Field(..., description="Total count")
