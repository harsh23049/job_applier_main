"""
Pydantic schemas for Smart Resume Optimizer.
Request/response models for API endpoints.
"""

from .base import BaseSchema, BaseResponse
from .user import UserCreate, UserUpdate, UserResponse, UserLogin
from .resume import ResumeCreate, ResumeUpdate, ResumeResponse
from .job import JobCreate, JobUpdate, JobResponse
from .application import ApplicationCreate, ApplicationUpdate, ApplicationResponse

__all__ = [
    "BaseSchema",
    "BaseResponse", 
    "UserCreate",
    "UserUpdate",
    "UserResponse",
    "UserLogin",
    "ResumeCreate",
    "ResumeUpdate", 
    "ResumeResponse",
    "JobCreate",
    "JobUpdate",
    "JobResponse",
    "ApplicationCreate",
    "ApplicationUpdate",
    "ApplicationResponse"
]
