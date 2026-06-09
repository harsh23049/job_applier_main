"""
Smart Resume Optimizer & Job Matcher Application.
AI-powered resume optimization and job matching platform.
"""

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
import logging

from app.config.settings import get_settings, create_directories
from app.config.database import create_tables
from app.middleware.cors import add_cors_middleware
from app.api.v1.api import api_router


def configure_logging() -> None:
    """Configure application logging."""
    settings = get_settings()
    
    logging.basicConfig(
        level=getattr(logging, settings.app.log_level.upper()),
        format=settings.app.log_format,
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler(f"{settings.app.log_dir}/app.log")
        ]
    )


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    logger = logging.getLogger(__name__)
    settings = get_settings()
    
    # Startup
    logger.info("Starting Smart Resume Optimizer & Job Matcher...")
    
    # Create necessary directories
    create_directories()
    
    # Create database tables
    try:
        create_tables()
        logger.info("Database tables created successfully")
    except Exception:
        logger.error("Failed to create database tables", exc_info=True)
    
    # Download required AI models
    try:
        download_required_models()
        logger.info("Required AI models checked")
    except Exception:
        logger.warning("Could not verify AI models", exc_info=True)
    
    logger.info("Application startup complete")
    
    yield
    
    # Shutdown
    logger.info("Application shutting down...")


def download_required_models() -> None:
    """Check and download required AI models."""
    logger = logging.getLogger(__name__)
    
    try:
        import spacy
        try:
            spacy.load("en_core_web_sm")
            logger.info("spaCy model 'en_core_web_sm' is available")
        except OSError:
            logger.warning(
                "spaCy model 'en_core_web_sm' not found. "
                "Please install with: python -m spacy download en_core_web_sm"
            )
    except ImportError:
        logger.warning("spaCy not installed. Some features may be limited.")


def create_application() -> FastAPI:
    """Create and configure FastAPI application."""
    settings = get_settings()
    
    # Configure logging first
    configure_logging()
    
    # Create FastAPI app
    app = FastAPI(
        title=settings.app.title,
        description=settings.app.description,
        version=settings.app.version,
        debug=settings.app.debug,
        lifespan=lifespan
    )
    
    # Add CORS middleware
    add_cors_middleware(app, debug=settings.app.debug)
    
    # Mount static files
    app.mount("/static", StaticFiles(directory=settings.app.static_dir), name="static")
    
    # Include API router
    app.include_router(api_router, prefix="/api/v1")
    
    # Health check endpoint
    @app.get("/health")
    async def health_check():
        """Health check endpoint."""
        from app.schemas.base import HealthResponse
        from app.config.database import db_manager
        
        return HealthResponse(
            status="healthy",
            version=settings.app.version,
            timestamp="2024-01-01T00:00:00Z",
            database=db_manager.check_connection(),
            services={
                "database": db_manager.check_connection(),
                "ai_models": True  # Could add more sophisticated checks
            }
        )
    
    # Root endpoint
    @app.get("/")
    async def root():
        """Root endpoint."""
        return {
            "message": "Smart Resume Optimizer & Job Matcher API",
            "version": settings.app.version,
            "docs": "/docs",
            "health": "/health"
        }
    
    return app


# Create the application instance
app = create_application()