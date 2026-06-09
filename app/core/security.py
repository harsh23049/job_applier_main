"""
Security utilities and authentication.
Handles JWT tokens, password hashing, and security middleware.
"""

from datetime import datetime, timedelta, timezone
from typing import Optional, Dict, Any
import logging

from fastapi import HTTPException, status, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy.orm import Session

from app.config.settings import get_settings
from app.core.dependencies import get_database_session
from app.models.user import User

logger = logging.getLogger(__name__)
security = HTTPBearer()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class SecurityManager:
    """Handles authentication and authorization."""
    
    def __init__(self):
        self.settings = get_settings()
    
    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """Verify a plain password against a hashed password."""
        return pwd_context.verify(plain_password, hashed_password)
    
    def get_password_hash(self, password: str) -> str:
        """Generate password hash."""
        return pwd_context.hash(password)
    
    def create_access_token(self, data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
        """Create JWT access token."""
        if not isinstance(data, dict):
            raise ValueError("Token data must be a dictionary")
        
        to_encode = data.copy()
        now = datetime.now(timezone.utc)
        to_encode.update({"iat": now})
        
        if expires_delta:
            expire = now + expires_delta
        else:
            expire = now + timedelta(minutes=self.settings.jwt.access_token_expire_minutes)
        
        to_encode.update({"exp": expire})
        
        try:
            encoded_jwt = jwt.encode(
                to_encode, 
                self.settings.jwt.secret_key, 
                algorithm=self.settings.jwt.algorithm
            )
            return encoded_jwt
        except Exception:
            logger.error("Failed to create JWT token", exc_info=True)
            raise RuntimeError("Token creation failed")
    
    def verify_token(self, token: str) -> Optional[str]:
        """Verify JWT token and return user email."""
        if not token or not isinstance(token, str):
            return None
        
        try:
            payload = jwt.decode(
                token, 
                self.settings.jwt.secret_key,
                algorithms=[self.settings.jwt.algorithm],
                options={"verify_exp": True, "verify_iat": True}
            )
            email: str = payload.get("sub")
            if email is None or not isinstance(email, str):
                return None
            return email
        except JWTError:
            return None
        except Exception:
            logger.warning("Unexpected error during token verification", exc_info=True)
            return None
    
    def authenticate_user(self, email: str, password: str, db: Session) -> Optional[User]:
        """Authenticate user with email and password."""
        user = db.query(User).filter(User.email == email).first()
        if not user:
            return None
        if not self.verify_password(password, user.hashed_password):
            return None
        return user


# Global security manager instance
security_manager = SecurityManager()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_database_session)
) -> User:
    """Get current authenticated user from JWT token."""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    email = security_manager.verify_token(credentials.credentials)
    if email is None:
        raise credentials_exception
    
    user = db.query(User).filter(User.email == email).first()
    if user is None:
        raise credentials_exception
    
    return user


def get_current_active_user(current_user: User = Depends(get_current_user)) -> User:
    """Get current active user."""
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Inactive user"
        )
    return current_user


# Convenience exports
verify_password = security_manager.verify_password
get_password_hash = security_manager.get_password_hash
create_access_token = security_manager.create_access_token
verify_token = security_manager.verify_token
authenticate_user = security_manager.authenticate_user
