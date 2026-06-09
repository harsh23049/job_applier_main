"""
CORS middleware configuration
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware


def add_cors_middleware(app: FastAPI, debug: bool = False) -> None:
    """Add CORS middleware to FastAPI app"""
    
    if debug:
        # Development mode - allow common frontend ports
        allowed_origins = [
            "http://localhost:3000",      # React default
            "http://localhost:3001",      # React alternative
            "http://localhost:8080",      # Vue.js default
            "http://localhost:8081",      # Vue.js alternative
            "http://localhost:4200",      # Angular default
            "http://localhost:5173",      # Vite default
            "http://localhost:5174",      # Vite alternative
            "http://127.0.0.1:3000",
            "http://127.0.0.1:8080",
            "http://127.0.0.1:4200",
            "http://127.0.0.1:5173",
            "http://localhost:8000",      # FastAPI dev server
        ]
    else:
        # Production mode - get from environment
        from app.config.settings import get_settings
        settings = get_settings()
        allowed_origins = settings.security.cors_origins or ["https://yourdomain.com"]
    
    app.add_middleware(
        CORSMiddleware,
        allow_origins=allowed_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS", "PATCH"],
        allow_headers=[
            "Authorization", 
            "Content-Type", 
            "Accept",
            "Origin",
            "X-Requested-With",
            "X-CSRF-Token",
            "X-API-Key"
        ],
        expose_headers=["X-Total-Count", "X-Page-Count"],
    )
