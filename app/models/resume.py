"""
Resume model for storing parsed resume data and ATS scores
"""

from sqlalchemy import Column, Integer, String, Text, Float, JSON, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from typing import Dict, List, Optional
import json

from app.config.database import Base


class Resume(Base):
    """Resume model with ATS scoring and optimization features"""
    
    __tablename__ = "resumes"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # File information
    filename = Column(String, nullable=False)
    file_path = Column(String, nullable=True)
    file_type = Column(String, nullable=False)  # pdf, docx
    file_size = Column(Integer, nullable=True)
    
    # Parsed content
    raw_text = Column(Text, nullable=False)
    formatted_text = Column(Text, nullable=True)
    
    # ATS Scoring (out of 100)
    ats_score = Column(Float, default=0.0)
    skill_score = Column(Float, default=0.0)
    keyword_score = Column(Float, default=0.0)
    formatting_score = Column(Float, default=0.0)
    
    # Resume Health (1-5 stars)
    health_rating = Column(Float, default=0.0)
    
    # Extracted information
    extracted_skills = Column(JSON, default=list)  # List of skills
    extracted_keywords = Column(JSON, default=list)  # List of keywords
    contact_info = Column(JSON, default=dict)  # Contact information
    experience_years = Column(Float, nullable=True)
    education_level = Column(String, nullable=True)
    
    # Analysis results
    analysis_results = Column(JSON, default=dict)  # Detailed analysis
    optimization_suggestions = Column(JSON, default=list)  # Improvement suggestions
    
    # Metadata
    is_active = Column(Boolean, default=True)
    is_optimized = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    owner = relationship("User", back_populates="resumes")
    applications = relationship("Application", back_populates="resume", cascade="all, delete-orphan")
    
    def calculate_ats_score(self) -> float:
        """Calculate overall ATS score"""
        scores = [self.skill_score, self.keyword_score, self.formatting_score]
        valid_scores = [score for score in scores if score is not None and score > 0]
        
        if valid_scores:
            self.ats_score = sum(valid_scores) / len(valid_scores)
        else:
            self.ats_score = 0.0
            
        return self.ats_score
    
    def calculate_health_rating(self) -> float:
        """Calculate health rating (1-5 stars)"""
        if self.ats_score >= 90:
            self.health_rating = 5.0
        elif self.ats_score >= 80:
            self.health_rating = 4.0
        elif self.ats_score >= 70:
            self.health_rating = 3.0
        elif self.ats_score >= 60:
            self.health_rating = 2.0
        else:
            self.health_rating = 1.0
            
        return self.health_rating
    
    def add_skill(self, skill: str) -> None:
        """Add a skill to extracted skills"""
        if self.extracted_skills is None:
            self.extracted_skills = []
        
        if skill.lower() not in [s.lower() for s in self.extracted_skills]:
            self.extracted_skills.append(skill)
    
    def add_keyword(self, keyword: str) -> None:
        """Add a keyword to extracted keywords"""
        if self.extracted_keywords is None:
            self.extracted_keywords = []
            
        if keyword.lower() not in [k.lower() for k in self.extracted_keywords]:
            self.extracted_keywords.append(keyword)
    
    def set_contact_info(self, contact_data: dict) -> None:
        """Set contact information"""
        self.contact_info = contact_data
    
    def add_optimization_suggestion(self, suggestion: str, category: str = "general") -> None:
        """Add an optimization suggestion"""
        if self.optimization_suggestions is None:
            self.optimization_suggestions = []
            
        suggestion_obj = {
            "text": suggestion,
            "category": category,
            "priority": "medium"
        }
        
        self.optimization_suggestions.append(suggestion_obj)
    
    def set_analysis_results(self, results: dict) -> None:
        """Set detailed analysis results"""
        self.analysis_results = results
    
    def get_skills(self) -> List[str]:
        """Get list of extracted skills"""
        return self.extracted_skills or []
    
    def get_keywords(self) -> List[str]:
        """Get list of extracted keywords"""
        return self.extracted_keywords or []
    
    def get_suggestions(self) -> List[dict]:
        """Get optimization suggestions"""
        return self.optimization_suggestions or []
    
    def to_dict(self) -> dict:
        """Convert resume to dictionary"""
        return {
            "id": self.id,
            "user_id": self.user_id,
            "filename": self.filename,
            "file_type": self.file_type,
            "file_size": self.file_size,
            "ats_score": round(self.ats_score, 2) if self.ats_score else 0,
            "skill_score": round(self.skill_score, 2) if self.skill_score else 0,
            "keyword_score": round(self.keyword_score, 2) if self.keyword_score else 0,
            "formatting_score": round(self.formatting_score, 2) if self.formatting_score else 0,
            "health_rating": self.health_rating,
            "extracted_skills": self.get_skills(),
            "extracted_keywords": self.get_keywords(),
            "contact_info": self.contact_info or {},
            "experience_years": self.experience_years,
            "education_level": self.education_level,
            "optimization_suggestions": self.get_suggestions(),
            "is_active": self.is_active,
            "is_optimized": self.is_optimized,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "application_count": len(self.applications) if self.applications else 0
        }
