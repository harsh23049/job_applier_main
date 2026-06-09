"""
Analytics Pydantic schemas.
Request/response models for Analytics endpoints.
"""

from datetime import datetime
from typing import Optional, List
from pydantic import Field

from .base import BaseSchema, BaseResponse


class AnalyticsBase(BaseSchema):
    """Base Analytics schema with common fields."""
    
    # TODO: Add common fields for Analytics
    name: str = Field(..., description="Analytics name")


class AnalyticsCreate(AnalyticsBase):
    """Schema for Analytics creation."""
    
    # TODO: Add creation-specific fields
    pass


class AnalyticsUpdate(BaseSchema):
    """Schema for Analytics updates."""
    
    # TODO: Add update-specific fields (make optional)
    name: Optional[str] = Field(None, description="Analytics name")


class AnalyticsResponse(BaseResponse):
    """Schema for Analytics response."""
    
    # TODO: Add response fields
    name: str = Field(..., description="Analytics name")


class AnalyticsList(BaseSchema):
    """Schema for Analytics list response."""
    
    items: List[AnalyticsResponse] = Field(..., description="List of analyticss")
    total: int = Field(..., description="Total count")
