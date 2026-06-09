"""
User-related Pydantic schemas.
Request/response models for user and authentication endpoints.
"""

from typing import Optional
from pydantic import EmailStr, Field, validator
from .base import BaseSchema, BaseResponse


class UserBase(BaseSchema):
    """Base user schema with common fields."""
    
    email: EmailStr = Field(..., description="User email address")
    full_name: Optional[str] = Field(None, max_length=100, description="Full name")
    phone: Optional[str] = Field(None, max_length=20, description="Phone number")
    linkedin_url: Optional[str] = Field(None, max_length=200, description="LinkedIn profile URL")
    bio: Optional[str] = Field(None, max_length=500, description="User biography")


class UserCreate(UserBase):
    """Schema for user registration."""
    
    password: str = Field(..., min_length=8, max_length=100, description="User password")
    
    @validator('password')
    def validate_password(cls, v):
        """Validate password strength."""
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters long')
        if not any(c.isupper() for c in v):
            raise ValueError('Password must contain at least one uppercase letter')
        if not any(c.islower() for c in v):
            raise ValueError('Password must contain at least one lowercase letter')
        if not any(c.isdigit() for c in v):
            raise ValueError('Password must contain at least one digit')
        return v
    
    @validator('linkedin_url')
    def validate_linkedin_url(cls, v):
        """Validate LinkedIn URL format."""
        if v and not v.startswith('https://linkedin.com/in/'):
            raise ValueError('Invalid LinkedIn URL format')
        return v


class UserLogin(BaseSchema):
    """Schema for user login."""
    
    email: EmailStr = Field(..., description="User email address")
    password: str = Field(..., description="User password")


class UserUpdate(BaseSchema):
    """Schema for user profile updates."""
    
    full_name: Optional[str] = Field(None, max_length=100, description="Full name")
    phone: Optional[str] = Field(None, max_length=20, description="Phone number")
    linkedin_url: Optional[str] = Field(None, max_length=200, description="LinkedIn profile URL")
    bio: Optional[str] = Field(None, max_length=500, description="User biography")
    
    @validator('linkedin_url')
    def validate_linkedin_url(cls, v):
        """Validate LinkedIn URL format."""
        if v and not v.startswith('https://linkedin.com/in/'):
            raise ValueError('Invalid LinkedIn URL format')
        return v


class UserResponse(BaseResponse):
    """Schema for user response."""
    
    email: EmailStr = Field(..., description="User email address")
    full_name: Optional[str] = Field(None, description="Full name")
    phone: Optional[str] = Field(None, description="Phone number")
    linkedin_url: Optional[str] = Field(None, description="LinkedIn profile URL")
    bio: Optional[str] = Field(None, description="User biography")
    is_active: bool = Field(..., description="User active status")


class UserStats(BaseSchema):
    """Schema for user statistics."""
    
    total_resumes: int = Field(..., description="Total number of resumes")
    total_applications: int = Field(..., description="Total number of applications")
    avg_ats_score: float = Field(..., description="Average ATS score")
    success_rate: float = Field(..., description="Application success rate")


class TokenResponse(BaseSchema):
    """Schema for authentication token response."""
    
    access_token: str = Field(..., description="JWT access token")
    token_type: str = Field(default="bearer", description="Token type")
    expires_in: int = Field(..., description="Token expiration time in seconds")


class PasswordReset(BaseSchema):
    """Schema for password reset request."""
    
    email: EmailStr = Field(..., description="User email address")


class PasswordResetConfirm(BaseSchema):
    """Schema for password reset confirmation."""
    
    token: str = Field(..., description="Reset token")
    new_password: str = Field(..., min_length=8, max_length=100, description="New password")
    
    @validator('new_password')
    def validate_password(cls, v):
        """Validate password strength."""
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters long')
        if not any(c.isupper() for c in v):
            raise ValueError('Password must contain at least one uppercase letter')
        if not any(c.islower() for c in v):
            raise ValueError('Password must contain at least one lowercase letter')
        if not any(c.isdigit() for c in v):
            raise ValueError('Password must contain at least one digit')
        return v
