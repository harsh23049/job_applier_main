"""
Service domain exceptions.
"""

from .base import BaseAppException


class ServiceError(BaseAppException):
    """Service domain base exception."""
    pass


class ServiceNotFoundError(ServiceError):
    """Service entity not found."""
    pass


class ServiceValidationError(ServiceError):
    """Service validation error."""
    pass
