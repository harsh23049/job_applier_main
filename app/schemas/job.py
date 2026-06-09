"""
Job Pydantic schemas.
Request/response models for Job endpoints.
"""

from datetime import datetime
from typing import Optional, List
from pydantic import Field

from .base import BaseSchema, BaseResponse


class JobBase(BaseSchema):
    """Base Job schema with common fields."""
    
    # TODO: Add common fields for Job
    name: str = Field(..., description="Job name")


class JobCreate(JobBase):
    """Schema for Job creation."""
    
    # TODO: Add creation-specific fields
    pass


class JobUpdate(BaseSchema):
    """Schema for Job updates."""
    
    # TODO: Add update-specific fields (make optional)
    name: Optional[str] = Field(None, description="Job name")


class JobResponse(BaseResponse):
    """Schema for Job response."""
    
    # TODO: Add response fields
    name: str = Field(..., description="Job name")


class JobList(BaseSchema):
    """Schema for Job list response."""
    
    items: List[JobResponse] = Field(..., description="List of jobs")
    total: int = Field(..., description="Total count")
