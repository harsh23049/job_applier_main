"""
Validation domain exceptions.
"""

from .base import BaseAppException


class ValidationError(BaseAppException):
    """Validation domain base exception."""
    pass


class ValidationNotFoundError(ValidationError):
    """Validation entity not found."""
    pass


class ValidationValidationError(ValidationError):
    """Validation validation error."""
    pass
