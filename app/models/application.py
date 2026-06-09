"""
Application model for tracking job applications
"""

from sqlalchemy import Column, Integer, String, Text, DateTime, Float, ForeignKey, Boolean, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from typing import Dict, Optional
from enum import Enum
from datetime import datetime, timezone

from app.config.database import Base


class ApplicationStatus(str, Enum):
    """Application status enumeration"""
    DRAFT = "draft"
    PENDING = "pending"
    SENT = "sent"
    VIEWED = "viewed"
    INTERVIEW = "interview"
    REJECTED = "rejected"
    ACCEPTED = "accepted"
    WITHDRAWN = "withdrawn"


class Application(Base):
    """Job application tracking model"""
    
    __tablename__ = "applications"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    resume_id = Column(Integer, ForeignKey("resumes.id"), nullable=False)
    job_id = Column(Integer, ForeignKey("jobs.id"), nullable=False)
    
    # Application details
    status = Column(String, default=ApplicationStatus.DRAFT.value)
    match_score = Column(Float, nullable=True)  # Resume-job match score
    
    # Cover letter
    cover_letter = Column(Text, nullable=True)
    cover_letter_generated = Column(Boolean, default=False)
    
    # Email details
    email_subject = Column(String, nullable=True)
    email_body = Column(Text, nullable=True)
    email_sent = Column(Boolean, default=False)
    email_sent_at = Column(DateTime(timezone=True), nullable=True)
    email_response = Column(JSON, nullable=True)  # SMTP response details
    
    # Application tracking
    application_notes = Column(Text, nullable=True)
    follow_up_date = Column(DateTime(timezone=True), nullable=True)
    interview_date = Column(DateTime(timezone=True), nullable=True)
    response_date = Column(DateTime(timezone=True), nullable=True)
    
    # Metadata
    applied_via = Column(String, nullable=True)  # email, website, linkedin
    applied_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="applications")
    resume = relationship("Resume", back_populates="applications")
    job = relationship("Job", back_populates="applications")
    
    def update_status(self, new_status: ApplicationStatus) -> None:
        """Update application status"""
        self.status = new_status.value
        
        if new_status == ApplicationStatus.SENT and not self.applied_at:
            self.applied_at = func.now()
        elif new_status == ApplicationStatus.INTERVIEW and not self.interview_date:
            self.interview_date = func.now()
        elif new_status in [ApplicationStatus.REJECTED, ApplicationStatus.ACCEPTED] and not self.response_date:
            self.response_date = func.now()
    
    def set_cover_letter(self, cover_letter: str, generated: bool = False) -> None:
        """Set cover letter content"""
        self.cover_letter = cover_letter
        self.cover_letter_generated = generated
    
    def set_email_details(self, subject: str, body: str) -> None:
        """Set email subject and body"""
        self.email_subject = subject
        self.email_body = body
    
    def mark_email_sent(self, smtp_response: dict = None) -> None:
        """Mark email as sent"""
        self.email_sent = True
        self.email_sent_at = func.now()
        if smtp_response:
            self.email_response = smtp_response
        
        # Update status if still draft or pending
        if self.status in [ApplicationStatus.DRAFT.value, ApplicationStatus.PENDING.value]:
            self.update_status(ApplicationStatus.SENT)
    
    def add_note(self, note: str) -> None:
        """Add a note to existing application notes"""
        if self.application_notes:
            self.application_notes += f"\n\n{func.now().isoformat()}: {note}"
        else:
            self.application_notes = f"{func.now().isoformat()}: {note}"
    
    def calculate_days_since_applied(self) -> Optional[int]:
        """Calculate days since application was sent"""
        if not self.applied_at:
            return None
        
        from datetime import datetime
        delta = datetime.now(timezone.utc) - self.applied_at
        return delta.days
    
    def calculate_days_since_created(self) -> int:
        """Calculate days since application was created"""
        from datetime import datetime
        delta = datetime.now(timezone.utc) - self.created_at
        return delta.days
    
    def get_status_display(self) -> str:
        """Get human-readable status"""
        status_map = {
            ApplicationStatus.DRAFT.value: "Draft",
            ApplicationStatus.PENDING.value: "Pending",
            ApplicationStatus.SENT.value: "Sent",
            ApplicationStatus.VIEWED.value: "Viewed",
            ApplicationStatus.INTERVIEW.value: "Interview",
            ApplicationStatus.REJECTED.value: "Rejected",
            ApplicationStatus.ACCEPTED.value: "Accepted",
            ApplicationStatus.WITHDRAWN.value: "Withdrawn"
        }
        return status_map.get(self.status, self.status.title())
    
    def is_active(self) -> bool:
        """Check if application is still active (not rejected/accepted/withdrawn)"""
        inactive_statuses = [
            ApplicationStatus.REJECTED.value,
            ApplicationStatus.ACCEPTED.value,
            ApplicationStatus.WITHDRAWN.value
        ]
        return self.status not in inactive_statuses
    
    def to_dict(self) -> dict:
        """Convert application to dictionary"""
        return {
            "id": self.id,
            "user_id": self.user_id,
            "resume_id": self.resume_id,
            "job_id": self.job_id,
            "status": self.status,
            "status_display": self.get_status_display(),
            "match_score": round(self.match_score, 2) if self.match_score else None,
            "cover_letter_generated": self.cover_letter_generated,
            "email_sent": self.email_sent,
            "email_sent_at": self.email_sent_at.isoformat() if self.email_sent_at else None,
            "applied_via": self.applied_via,
            "applied_at": self.applied_at.isoformat() if self.applied_at else None,
            "follow_up_date": self.follow_up_date.isoformat() if self.follow_up_date else None,
            "interview_date": self.interview_date.isoformat() if self.interview_date else None,
            "response_date": self.response_date.isoformat() if self.response_date else None,
            "days_since_applied": self.calculate_days_since_applied(),
            "days_since_created": self.calculate_days_since_created(),
            "is_active": self.is_active(),
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            # Include related data if loaded
            "job": self.job.to_search_dict() if self.job else None,
            "resume_filename": self.resume.filename if self.resume else None
        }
