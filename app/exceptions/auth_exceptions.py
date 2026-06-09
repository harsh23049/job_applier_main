"""
Auth domain exceptions.
"""

from .base import BaseAppException


class AuthError(BaseAppException):
    """Auth domain base exception."""
    pass


class AuthNotFoundError(AuthError):
    """Auth entity not found."""
    pass


class AuthValidationError(AuthError):
    """Auth validation error."""
    pass
