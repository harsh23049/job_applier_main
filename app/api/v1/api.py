"""
API v1 router aggregation.
Combines all v1 endpoint routers into a single API router.
"""

from fastapi import APIRouter

from app.api.v1.endpoints import (
    auth,
    resumes,
    jobs,
    applications, 
    analytics,
    dashboard
)

api_router = APIRouter()

# Include all endpoint routers
api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(resumes.router, prefix="/resumes", tags=["Resumes"])
api_router.include_router(jobs.router, prefix="/jobs", tags=["Jobs"])
api_router.include_router(applications.router, prefix="/applications", tags=["Applications"])
api_router.include_router(analytics.router, prefix="/analytics", tags=["Analytics"])
api_router.include_router(dashboard.router, prefix="/dashboard", tags=["Dashboard"])

# API info endpoint
@api_router.get("/info")
async def api_info():
    """Get API information."""
    return {
        "title": "Smart Resume Optimizer & Job Matcher API",
        "description": "AI-powered resume optimization and job matching platform",
        "version": "1.0.0",
        "endpoints": {
            "authentication": "/api/v1/auth",
            "resumes": "/api/v1/resumes", 
            "jobs": "/api/v1/jobs",
            "applications": "/api/v1/applications",
            "analytics": "/api/v1/analytics",
            "dashboard": "/api/v1/dashboard"
        },
        "features": [
            "User authentication with JWT",
            "Resume upload and parsing (PDF/DOCX)",
            "ATS scoring and optimization",
            "Job aggregation from RSS feeds",
            "AI-powered job matching",
            "Cover letter generation",
            "Application automation",
            "Analytics dashboard",
            "Export to PDF/CSV"
        ]
    }
