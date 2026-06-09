"""
Base exceptions for the application.
"""

from fastapi import HTTPException, status


class BaseAppException(Exception):
    """Base application exception."""
    
    def __init__(self, message: str, details: dict = None):
        self.message = message
        self.details = details or {}
        super().__init__(self.message)


class NotFoundError(BaseAppException):
    """Entity not found exception."""
    pass


class ValidationError(BaseAppException):
    """Validation error exception."""
    pass


class AuthenticationError(BaseAppException):
    """Authentication error exception."""
    pass


class AuthorizationError(BaseAppException):
    """Authorization error exception."""
    pass
