"""
Analytics model for tracking user activity and performance metrics
"""

from sqlalchemy import Column, Integer, String, DateTime, Float, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from typing import Dict, List, Optional
from datetime import datetime, timedelta, timezone

from app.config.database import Base


class Analytics(Base):
    """Analytics tracking model"""
    
    __tablename__ = "analytics"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Metrics
    total_resumes = Column(Integer, default=0)
    total_applications = Column(Integer, default=0)
    total_interviews = Column(Integer, default=0)
    total_offers = Column(Integer, default=0)
    total_rejections = Column(Integer, default=0)
    
    # Scores
    avg_resume_score = Column(Float, default=0.0)
    avg_match_score = Column(Float, default=0.0)
    highest_match_score = Column(Float, default=0.0)
    
    # Success rates
    interview_rate = Column(Float, default=0.0)  # interviews / applications
    offer_rate = Column(Float, default=0.0)      # offers / applications
    response_rate = Column(Float, default=0.0)   # responses / applications
    
    # Activity data
    activity_data = Column(JSON, default=dict)  # Daily/weekly activity
    skill_performance = Column(JSON, default=dict)  # Performance by skill
    industry_performance = Column(JSON, default=dict)  # Performance by industry
    
    # Time tracking
    last_calculated = Column(DateTime(timezone=True), server_default=func.now())
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="analytics")
    
    def calculate_metrics(self) -> None:
        """Calculate all analytics metrics"""
        from .application import ApplicationStatus
        
        # Get user's data
        user_resumes = self.user.resumes if self.user else []
        user_applications = self.user.applications if self.user else []
        
        # Basic counts
        self.total_resumes = len([r for r in user_resumes if r.is_active])
        self.total_applications = len(user_applications)
        
        # Application status counts
        self.total_interviews = len([
            app for app in user_applications 
            if app.status == ApplicationStatus.INTERVIEW.value
        ])
        
        self.total_offers = len([
            app for app in user_applications 
            if app.status == ApplicationStatus.ACCEPTED.value
        ])
        
        self.total_rejections = len([
            app for app in user_applications 
            if app.status == ApplicationStatus.REJECTED.value
        ])
        
        # Calculate scores
        if user_resumes:
            resume_scores = [r.ats_score for r in user_resumes if r.ats_score > 0]
            self.avg_resume_score = sum(resume_scores) / len(resume_scores) if resume_scores else 0.0
        
        if user_applications:
            match_scores = [app.match_score for app in user_applications if app.match_score]
            if match_scores:
                self.avg_match_score = sum(match_scores) / len(match_scores)
                self.highest_match_score = max(match_scores)
        
        # Calculate rates
        if self.total_applications > 0:
            self.interview_rate = (self.total_interviews / self.total_applications) * 100
            self.offer_rate = (self.total_offers / self.total_applications) * 100
            
            responses = self.total_interviews + self.total_offers + self.total_rejections
            self.response_rate = (responses / self.total_applications) * 100
        
        self.last_calculated = func.now()
    
    def update_activity_data(self, activity_type: str, date: datetime = None) -> None:
        """Update activity data"""
        if not date:
            date = datetime.now(timezone.utc)
        
        date_key = date.strftime("%Y-%m-%d")
        
        if not self.activity_data:
            self.activity_data = {}
        
        if date_key not in self.activity_data:
            self.activity_data[date_key] = {}
        
        if activity_type not in self.activity_data[date_key]:
            self.activity_data[date_key][activity_type] = 0
        
        self.activity_data[date_key][activity_type] += 1
    
    def get_weekly_activity(self) -> Dict[str, int]:
        """Get activity for the last 7 days"""
        if not self.activity_data:
            return {}
        
        end_date = datetime.now(timezone.utc)
        start_date = end_date - timedelta(days=7)
        
        weekly_data = {}
        current_date = start_date
        
        while current_date <= end_date:
            date_key = current_date.strftime("%Y-%m-%d")
            day_data = self.activity_data.get(date_key, {})
            
            weekly_data[date_key] = {
                "resumes_uploaded": day_data.get("resume_upload", 0),
                "applications_sent": day_data.get("application_sent", 0),
                "jobs_viewed": day_data.get("job_viewed", 0)
            }
            
            current_date += timedelta(days=1)
        
        return weekly_data
    
    def get_performance_summary(self) -> Dict:
        """Get performance summary"""
        return {
            "overview": {
                "total_resumes": self.total_resumes,
                "total_applications": self.total_applications,
                "total_interviews": self.total_interviews,
                "total_offers": self.total_offers,
                "total_rejections": self.total_rejections
            },
            "scores": {
                "avg_resume_score": round(self.avg_resume_score, 2),
                "avg_match_score": round(self.avg_match_score, 2),
                "highest_match_score": round(self.highest_match_score, 2)
            },
            "success_rates": {
                "interview_rate": round(self.interview_rate, 2),
                "offer_rate": round(self.offer_rate, 2),
                "response_rate": round(self.response_rate, 2)
            },
            "activity": self.get_weekly_activity()
        }
    
    def to_dict(self) -> dict:
        """Convert analytics to dictionary"""
        return {
            "id": self.id,
            "user_id": self.user_id,
            "metrics": {
                "total_resumes": self.total_resumes,
                "total_applications": self.total_applications,
                "total_interviews": self.total_interviews,
                "total_offers": self.total_offers,
                "total_rejections": self.total_rejections,
                "avg_resume_score": round(self.avg_resume_score, 2),
                "avg_match_score": round(self.avg_match_score, 2),
                "highest_match_score": round(self.highest_match_score, 2),
                "interview_rate": round(self.interview_rate, 2),
                "offer_rate": round(self.offer_rate, 2),
                "response_rate": round(self.response_rate, 2)
            },
            "last_calculated": self.last_calculated.isoformat() if self.last_calculated else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }
