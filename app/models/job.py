"""
Job model for storing job postings from RSS feeds
"""

from sqlalchemy import Column, Integer, String, Text, DateTime, Float, JSON, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from typing import List, Dict, Optional
import json

from app.config.database import Base


class Job(Base):
    """Job posting model with matching capabilities"""
    
    __tablename__ = "jobs"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Job information
    title = Column(String, nullable=False, index=True)
    company = Column(String, nullable=False, index=True)
    description = Column(Text, nullable=False)
    location = Column(String, nullable=True)
    salary_min = Column(Float, nullable=True)
    salary_max = Column(Float, nullable=True)
    salary_currency = Column(String, default="USD")
    employment_type = Column(String, nullable=True)  # full-time, part-time, contract
    experience_level = Column(String, nullable=True)  # entry, mid, senior
    
    # URLs and source
    job_url = Column(String, nullable=False)
    company_url = Column(String, nullable=True)
    source = Column(String, nullable=False)  # indeed, glassdoor, remoteok
    source_id = Column(String, nullable=True)  # external job ID
    
    # Extracted information
    required_skills = Column(JSON, default=list)  # List of required skills
    preferred_skills = Column(JSON, default=list)  # List of preferred skills
    keywords = Column(JSON, default=list)  # List of important keywords
    benefits = Column(JSON, default=list)  # List of benefits
    
    # Metadata
    is_active = Column(Boolean, default=True)
    is_remote = Column(Boolean, default=False)
    is_featured = Column(Boolean, default=False)
    posted_date = Column(DateTime(timezone=True), nullable=True)
    expires_date = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    applications = relationship("Application", back_populates="job", cascade="all, delete-orphan")
    
    def add_required_skill(self, skill: str) -> None:
        """Add a required skill"""
        if self.required_skills is None:
            self.required_skills = []
            
        if skill.lower() not in [s.lower() for s in self.required_skills]:
            self.required_skills.append(skill)
    
    def add_preferred_skill(self, skill: str) -> None:
        """Add a preferred skill"""
        if self.preferred_skills is None:
            self.preferred_skills = []
            
        if skill.lower() not in [s.lower() for s in self.preferred_skills]:
            self.preferred_skills.append(skill)
    
    def add_keyword(self, keyword: str) -> None:
        """Add a keyword"""
        if self.keywords is None:
            self.keywords = []
            
        if keyword.lower() not in [k.lower() for k in self.keywords]:
            self.keywords.append(keyword)
    
    def add_benefit(self, benefit: str) -> None:
        """Add a benefit"""
        if self.benefits is None:
            self.benefits = []
            
        if benefit not in self.benefits:
            self.benefits.append(benefit)
    
    def get_all_skills(self) -> List[str]:
        """Get all skills (required + preferred)"""
        required = self.required_skills or []
        preferred = self.preferred_skills or []
        return list(set(required + preferred))
    
    def get_required_skills(self) -> List[str]:
        """Get required skills"""
        return self.required_skills or []
    
    def get_preferred_skills(self) -> List[str]:
        """Get preferred skills"""
        return self.preferred_skills or []
    
    def get_keywords(self) -> List[str]:
        """Get keywords"""
        return self.keywords or []
    
    def get_benefits(self) -> List[str]:
        """Get benefits"""
        return self.benefits or []
    
    def calculate_match_score(self, resume_skills: List[str]) -> float:
        """Calculate basic match score with resume skills"""
        job_skills = [skill.lower() for skill in self.get_all_skills()]
        candidate_skills = [skill.lower() for skill in resume_skills]
        
        if not job_skills:
            return 0.0
        
        matches = len(set(job_skills) & set(candidate_skills))
        return min((matches / len(job_skills)) * 100, 100.0)
    
    def get_salary_range(self) -> str:
        """Get formatted salary range"""
        if self.salary_min and self.salary_max:
            return f"{self.salary_currency} {self.salary_min:,.0f} - {self.salary_max:,.0f}"
        elif self.salary_min:
            return f"{self.salary_currency} {self.salary_min:,.0f}+"
        elif self.salary_max:
            return f"Up to {self.salary_currency} {self.salary_max:,.0f}"
        else:
            return "Salary not specified"
    
    def to_dict(self) -> dict:
        """Convert job to dictionary"""
        return {
            "id": self.id,
            "title": self.title,
            "company": self.company,
            "description": self.description[:500] + "..." if len(self.description) > 500 else self.description,
            "location": self.location,
            "salary_range": self.get_salary_range(),
            "employment_type": self.employment_type,
            "experience_level": self.experience_level,
            "job_url": self.job_url,
            "company_url": self.company_url,
            "source": self.source,
            "required_skills": self.get_required_skills(),
            "preferred_skills": self.get_preferred_skills(),
            "keywords": self.get_keywords(),
            "benefits": self.get_benefits(),
            "is_active": self.is_active,
            "is_remote": self.is_remote,
            "is_featured": self.is_featured,
            "posted_date": self.posted_date.isoformat() if self.posted_date else None,
            "expires_date": self.expires_date.isoformat() if self.expires_date else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "application_count": len(self.applications) if self.applications else 0
        }
    
    def to_search_dict(self) -> dict:
        """Convert job to dictionary for search results"""
        return {
            "id": self.id,
            "title": self.title,
            "company": self.company,
            "location": self.location,
            "salary_range": self.get_salary_range(),
            "employment_type": self.employment_type,
            "experience_level": self.experience_level,
            "is_remote": self.is_remote,
            "source": self.source,
            "posted_date": self.posted_date.isoformat() if self.posted_date else None,
            "required_skills": self.get_required_skills()[:5],  # Limit for display
            "job_url": self.job_url
        }
