"""
Authentication middleware and dependencies
"""

from datetime import datetime, timedelta, timezone
from typing import Optional
import logging
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from sqlalchemy.orm import Session

from app.config.settings import get_settings
from app.config.database import get_db
from app.models.user import User

logger = logging.getLogger(__name__)

settings = get_settings()
security = HTTPBearer()


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Create JWT access token"""
    if not isinstance(data, dict):
        raise ValueError("Token data must be a dictionary")
    
    to_encode = data.copy()
    
    # Add issued at time
    now = datetime.now(timezone.utc)
    to_encode.update({"iat": now})
    
    if expires_delta:
        expire = now + expires_delta
    else:
        expire = now + timedelta(minutes=settings.jwt_access_token_expire_minutes)
    
    to_encode.update({"exp": expire})
    
    try:
        encoded_jwt = jwt.encode(to_encode, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)
        return encoded_jwt
    except Exception as e:
        logger.error("Failed to create JWT token", exc_info=True)
        raise RuntimeError("Token creation failed") from e


def verify_token(token: str) -> Optional[str]:
    """Verify JWT token and return email"""
    if not token or not isinstance(token, str):
        return None
        
    try:
        payload = jwt.decode(
            token, 
            settings.jwt_secret_key, 
            algorithms=[settings.jwt_algorithm],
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


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> User:
    """Get current authenticated user"""
    
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    email = verify_token(credentials.credentials)
    if email is None:
        raise credentials_exception
    
    user = db.query(User).filter(User.email == email).first()
    if user is None:
        raise credentials_exception
    
    return user


def get_current_active_user(
    current_user: User = Depends(get_current_user)
) -> User:
    """Get current active user"""
    
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user"
        )
    
    return current_user


def authenticate_user(db: Session, email: str, password: str) -> Optional[User]:
    """Authenticate user with email and password"""
    user = db.query(User).filter(User.email == email).first()
    
    if not user:
        return None
    
    if not user.check_password(password):
        return None
    
    return user


class AuthService:
    """Authentication service class"""
    
    @staticmethod
    def create_user_token(user: User) -> dict:
        """Create token response for user"""
        access_token_expires = timedelta(minutes=settings.jwt_access_token_expire_minutes)
        access_token = create_access_token(
            data={"sub": user.email}, 
            expires_delta=access_token_expires
        )
        
        return {
            "access_token": access_token,
            "token_type": "bearer",
            "expires_in": settings.jwt_access_token_expire_minutes * 60,
            "user": user.to_dict()
        }
    
    @staticmethod
    def login_user(db: Session, email: str, password: str) -> Optional[dict]:
        """Login user and return token"""
        user = authenticate_user(db, email, password)
        
        if not user:
            return None
        
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User account is inactive"
            )
        
        return AuthService.create_user_token(user)
    
    @staticmethod
    def register_user(db: Session, email: str, password: str, full_name: str = None) -> dict:
        """Register new user"""
        
        # Check if user already exists
        existing_user = db.query(User).filter(User.email == email).first()
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
        
        # Create new user
        user = User(
            email=email,
            full_name=full_name,
            is_active=True
        )
        user.set_password(password)
        
        db.add(user)
        db.commit()
        db.refresh(user)
        
        # Create analytics record
        from ..models.analytics import Analytics
        analytics = Analytics(user_id=user.id)
        db.add(analytics)
        db.commit()
        
        return AuthService.create_user_token(user)
