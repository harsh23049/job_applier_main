"""
Application constants and enums.
Centralized location for all application-wide constants.
"""

from enum import Enum


class UserRole(str, Enum):
    """User role enumeration."""
    ADMIN = "admin"
    USER = "user"
    PREMIUM = "premium"


class ApplicationStatus(str, Enum):
    """Job application status enumeration."""
    PENDING = "pending"
    SENT = "sent"
    VIEWED = "viewed"
    RESPONDED = "responded"
    REJECTED = "rejected"
    ACCEPTED = "accepted"


class JobType(str, Enum):
    """Job type enumeration."""
    FULL_TIME = "full_time"
    PART_TIME = "part_time"
    CONTRACT = "contract"
    INTERNSHIP = "internship"
    FREELANCE = "freelance"
    REMOTE = "remote"


class ResumeSection(str, Enum):
    """Resume section enumeration."""
    CONTACT = "contact"
    SUMMARY = "summary"
    EXPERIENCE = "experience"
    EDUCATION = "education"
    SKILLS = "skills"
    PROJECTS = "projects"
    CERTIFICATIONS = "certifications"
    LANGUAGES = "languages"


class FileType(str, Enum):
    """Supported file types."""
    PDF = "pdf"
    DOCX = "docx"
    TXT = "txt"


class ExportFormat(str, Enum):
    """Export format options."""
    PDF = "pdf"
    CSV = "csv"
    JSON = "json"


# File size limits (in bytes)
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
MAX_RESUME_TEXT_LENGTH = 50000  # 50k characters

# Supported file extensions
ALLOWED_RESUME_EXTENSIONS = [".pdf", ".docx"]
ALLOWED_IMAGE_EXTENSIONS = [".jpg", ".jpeg", ".png", ".gif"]

# ATS Scoring weights
ATS_WEIGHTS = {
    "keyword_match": 0.3,
    "skill_match": 0.25,
    "experience_match": 0.2,
    "education_match": 0.1,
    "formatting": 0.15
}

# Job matching weights
MATCHING_WEIGHTS = {
    "tfidf_similarity": 0.4,
    "skill_overlap": 0.3,
    "experience_level": 0.2,
    "location_match": 0.1
}

# Email templates
EMAIL_TEMPLATES = {
    "welcome": "Welcome to Smart Resume Optimizer!",
    "password_reset": "Reset your password",
    "application_sent": "Your application has been sent",
    "weekly_summary": "Your weekly job application summary"
}

# API response messages
MESSAGES = {
    "success": "Operation completed successfully",
    "created": "Resource created successfully",
    "updated": "Resource updated successfully",
    "deleted": "Resource deleted successfully",
    "not_found": "Resource not found",
    "unauthorized": "Authentication required",
    "forbidden": "Access denied",
    "invalid_input": "Invalid input provided",
    "internal_error": "Internal server error occurred"
}

# Pagination defaults
DEFAULT_PAGE_SIZE = 20
MAX_PAGE_SIZE = 100

# Cache timeouts (in seconds)
CACHE_TIMEOUTS = {
    "user_session": 3600,  # 1 hour
    "job_listings": 1800,  # 30 minutes
    "analytics": 900,      # 15 minutes
    "ai_results": 7200     # 2 hours
}

# Background job priorities
JOB_PRIORITIES = {
    "high": 1,
    "normal": 5,
    "low": 10
}

# Regex patterns
PATTERNS = {
    "email": r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$",
    "phone": r"^\+?1?-?\.?\s?\(?(\d{3})\)?[-.\s]?(\d{3})[-.\s]?(\d{4})$",
    "linkedin_url": r"^https?://(www\.)?linkedin\.com/in/[\w-]+/?$",
    "github_url": r"^https?://(www\.)?github\.com/[\w-]+/?$"
}
