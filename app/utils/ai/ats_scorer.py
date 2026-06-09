"""
ATS (Applicant Tracking System) scoring utilities
"""

import re
from typing import Dict, List, Tuple
import logging

logger = logging.getLogger(__name__)


class ATSScorer:
    """Calculate ATS scores and resume health ratings"""
    
    # Keywords that boost ATS scores
    POWER_WORDS = [
        'achieved', 'analyzed', 'built', 'created', 'designed', 'developed',
        'enhanced', 'established', 'executed', 'generated', 'implemented',
        'improved', 'increased', 'led', 'managed', 'optimized', 'reduced',
        'resolved', 'streamlined', 'transformed'
    ]
    
    # Format scoring criteria
    FORMAT_CRITERIA = {
        'has_email': 15,
        'has_phone': 10,
        'has_linkedin': 10,
        'has_sections': 20,
        'proper_formatting': 15,
        'appropriate_length': 10,
        'consistent_formatting': 10,
        'clear_headers': 10
    }
    
    @staticmethod
    def calculate_skill_score(resume_skills: List[str], job_skills: List[str] = None) -> Tuple[float, Dict]:
        """Calculate skill-based score"""
        details = {
            'total_skills': len(resume_skills),
            'relevant_skills': 0,
            'missing_skills': [],
            'skill_diversity': 0
        }
        
        if not resume_skills:
            return 0.0, details
        
        # Base score for having skills
        base_score = min(len(resume_skills) * 2, 40)  # Max 40 points for 20+ skills
        
        # Skill diversity bonus
        skill_categories = ATSScorer._categorize_skills(resume_skills)
        diversity_bonus = min(len(skill_categories) * 5, 20)  # Max 20 points for 4+ categories
        details['skill_diversity'] = len(skill_categories)
        
        # Job relevance (if job skills provided)
        relevance_bonus = 0
        if job_skills:
            job_skills_lower = [skill.lower() for skill in job_skills]
            resume_skills_lower = [skill.lower() for skill in resume_skills]
            
            relevant_skills = set(job_skills_lower) & set(resume_skills_lower)
            missing_skills = set(job_skills_lower) - set(resume_skills_lower)
            
            details['relevant_skills'] = len(relevant_skills)
            details['missing_skills'] = list(missing_skills)
            
            if job_skills_lower:
                relevance_bonus = (len(relevant_skills) / len(job_skills_lower)) * 40
        
        total_score = min(base_score + diversity_bonus + relevance_bonus, 100)
        return total_score, details
    
    @staticmethod
    def calculate_keyword_score(text: str, target_keywords: List[str] = None) -> Tuple[float, Dict]:
        """Calculate keyword density and relevance score"""
        details = {
            'power_words_found': [],
            'keyword_density': 0,
            'target_keywords_found': [],
            'target_keywords_missing': []
        }
        
        text_lower = text.lower()
        
        # Power words score
        power_words_found = [word for word in ATSScorer.POWER_WORDS if word in text_lower]
        power_words_score = min(len(power_words_found) * 5, 30)  # Max 30 points
        details['power_words_found'] = power_words_found
        
        # Keyword density
        words = text_lower.split()
        if words:
            unique_words = len(set(words))
            keyword_density = (unique_words / len(words)) * 100
            density_score = min(keyword_density * 0.5, 20)  # Max 20 points
            details['keyword_density'] = keyword_density
        else:
            density_score = 0
        
        # Target keywords (if provided)
        target_score = 0
        if target_keywords:
            target_keywords_lower = [kw.lower() for kw in target_keywords]
            found_keywords = [kw for kw in target_keywords_lower if kw in text_lower]
            missing_keywords = [kw for kw in target_keywords_lower if kw not in text_lower]
            
            details['target_keywords_found'] = found_keywords
            details['target_keywords_missing'] = missing_keywords
            
            if target_keywords_lower:
                target_score = (len(found_keywords) / len(target_keywords_lower)) * 50
        
        total_score = min(power_words_score + density_score + target_score, 100)
        return total_score, details
    
    @staticmethod
    def calculate_formatting_score(text: str, contact_info: Dict, sections: Dict) -> Tuple[float, Dict]:
        """Calculate formatting and structure score"""
        score = 0
        details = {
            'criteria_met': [],
            'criteria_missing': []
        }
        
        # Contact information
        if contact_info.get('email'):
            score += ATSScorer.FORMAT_CRITERIA['has_email']
            details['criteria_met'].append('Has email address')
        else:
            details['criteria_missing'].append('Missing email address')
        
        if contact_info.get('phone'):
            score += ATSScorer.FORMAT_CRITERIA['has_phone']
            details['criteria_met'].append('Has phone number')
        else:
            details['criteria_missing'].append('Missing phone number')
        
        if contact_info.get('linkedin'):
            score += ATSScorer.FORMAT_CRITERIA['has_linkedin']
            details['criteria_met'].append('Has LinkedIn profile')
        else:
            details['criteria_missing'].append('Missing LinkedIn profile')
        
        # Sections
        required_sections = ['experience', 'skills', 'education']
        sections_found = [section for section in required_sections if section in sections]
        
        if len(sections_found) >= 2:
            score += ATSScorer.FORMAT_CRITERIA['has_sections']
            details['criteria_met'].append(f'Has required sections: {", ".join(sections_found)}')
        else:
            details['criteria_missing'].append('Missing required sections (experience, skills, education)')
        
        # Length check
        word_count = len(text.split())
        if 200 <= word_count <= 800:
            score += ATSScorer.FORMAT_CRITERIA['appropriate_length']
            details['criteria_met'].append(f'Appropriate length ({word_count} words)')
        else:
            details['criteria_missing'].append(f'Length issue ({word_count} words - ideal: 200-800)')
        
        # Basic formatting checks
        if ATSScorer._has_proper_formatting(text):
            score += ATSScorer.FORMAT_CRITERIA['proper_formatting']
            details['criteria_met'].append('Good basic formatting')
        else:
            details['criteria_missing'].append('Poor formatting detected')
        
        # Consistent formatting
        if ATSScorer._has_consistent_formatting(text):
            score += ATSScorer.FORMAT_CRITERIA['consistent_formatting']
            details['criteria_met'].append('Consistent formatting')
        else:
            details['criteria_missing'].append('Inconsistent formatting')
        
        # Clear headers
        if ATSScorer._has_clear_headers(sections):
            score += ATSScorer.FORMAT_CRITERIA['clear_headers']
            details['criteria_met'].append('Clear section headers')
        else:
            details['criteria_missing'].append('Unclear or missing section headers')
        
        return min(score, 100), details
    
    @staticmethod
    def calculate_overall_ats_score(skill_score: float, keyword_score: float, formatting_score: float) -> float:
        """Calculate overall ATS score"""
        # Weighted average: Skills 40%, Keywords 30%, Formatting 30%
        overall_score = (skill_score * 0.4) + (keyword_score * 0.3) + (formatting_score * 0.3)
        return min(overall_score, 100)
    
    @staticmethod
    def calculate_health_rating(ats_score: float) -> Tuple[float, str]:
        """Calculate health rating (1-5 stars) and description"""
        if ats_score >= 90:
            return 5.0, "Excellent - ATS Optimized"
        elif ats_score >= 80:
            return 4.0, "Very Good - Minor Improvements Needed"
        elif ats_score >= 70:
            return 3.0, "Good - Some Optimization Required"
        elif ats_score >= 60:
            return 2.0, "Fair - Significant Improvements Needed"
        else:
            return 1.0, "Poor - Major Optimization Required"
    
    @staticmethod
    def generate_optimization_suggestions(skill_details: Dict, keyword_details: Dict, 
                                        formatting_details: Dict) -> List[Dict]:
        """Generate optimization suggestions"""
        suggestions = []
        
        # Skill suggestions
        if skill_details['total_skills'] < 10:
            suggestions.append({
                'category': 'skills',
                'priority': 'high',
                'text': 'Add more relevant technical skills to your resume',
                'action': 'Add 5-10 more skills relevant to your target positions'
            })
        
        if skill_details['missing_skills']:
            suggestions.append({
                'category': 'skills',
                'priority': 'high',
                'text': f"Add missing skills: {', '.join(skill_details['missing_skills'][:5])}",
                'action': 'Include these skills if you have experience with them'
            })
        
        # Keyword suggestions
        if len(keyword_details['power_words_found']) < 5:
            suggestions.append({
                'category': 'keywords',
                'priority': 'medium',
                'text': 'Use more action verbs and power words',
                'action': 'Replace passive descriptions with active language using words like "achieved", "developed", "led"'
            })
        
        # Formatting suggestions
        for missing_criteria in formatting_details['criteria_missing']:
            priority = 'high' if 'email' in missing_criteria or 'sections' in missing_criteria else 'medium'
            suggestions.append({
                'category': 'formatting',
                'priority': priority,
                'text': missing_criteria,
                'action': ATSScorer._get_formatting_action(missing_criteria)
            })
        
        return suggestions
    
    @staticmethod
    def _categorize_skills(skills: List[str]) -> Dict[str, List[str]]:
        """Categorize skills into different types"""
        categories = {
            'programming': [],
            'frameworks': [],
            'databases': [],
            'cloud': [],
            'tools': [],
            'soft_skills': [],
            'other': []
        }
        
        programming_keywords = ['python', 'java', 'javascript', 'c++', 'c#', 'php', 'ruby', 'go', 'rust']
        framework_keywords = ['react', 'angular', 'vue', 'django', 'flask', 'spring', 'express']
        database_keywords = ['mysql', 'postgresql', 'mongodb', 'redis', 'sqlite', 'oracle']
        cloud_keywords = ['aws', 'azure', 'gcp', 'docker', 'kubernetes']
        tool_keywords = ['git', 'jenkins', 'jira', 'linux', 'windows']
        
        for skill in skills:
            skill_lower = skill.lower()
            if any(kw in skill_lower for kw in programming_keywords):
                categories['programming'].append(skill)
            elif any(kw in skill_lower for kw in framework_keywords):
                categories['frameworks'].append(skill)
            elif any(kw in skill_lower for kw in database_keywords):
                categories['databases'].append(skill)
            elif any(kw in skill_lower for kw in cloud_keywords):
                categories['cloud'].append(skill)
            elif any(kw in skill_lower for kw in tool_keywords):
                categories['tools'].append(skill)
            else:
                categories['other'].append(skill)
        
        return {k: v for k, v in categories.items() if v}
    
    @staticmethod
    def _has_proper_formatting(text: str) -> bool:
        """Check if text has proper formatting"""
        lines = text.split('\n')
        
        # Check for reasonable line length
        long_lines = [line for line in lines if len(line) > 100]
        if len(long_lines) > len(lines) * 0.8:  # Too many long lines
            return False
        
        # Check for some structure
        if len(lines) < 10:  # Too short
            return False
        
        return True
    
    @staticmethod
    def _has_consistent_formatting(text: str) -> bool:
        """Check for consistent formatting"""
        lines = text.split('\n')
        
        # Check for consistent bullet points or formatting
        bullet_patterns = [r'^\s*[-•*]\s', r'^\s*\d+\.\s', r'^\s*[a-zA-Z]\.\s']
        
        for pattern in bullet_patterns:
            matches = [line for line in lines if re.match(pattern, line)]
            if len(matches) >= 3:  # Found consistent bullet usage
                return True
        
        return len(lines) > 5  # Return based on content length
    
    @staticmethod
    def _has_clear_headers(sections: Dict) -> bool:
        """Check if resume has clear section headers"""
        required_sections = ['experience', 'skills']
        found_sections = [section for section in required_sections if section in sections]
        return len(found_sections) >= 2
    
    @staticmethod
    def _get_formatting_action(missing_criteria: str) -> str:
        """Get specific action for formatting improvement"""
        actions = {
            'Missing email address': 'Add a professional email address at the top of your resume',
            'Missing phone number': 'Include your phone number in the contact information',
            'Missing LinkedIn profile': 'Add your LinkedIn profile URL to increase credibility',
            'Missing required sections': 'Organize your resume with clear sections: Experience, Skills, Education',
            'Poor formatting detected': 'Use consistent fonts, spacing, and alignment throughout',
            'Inconsistent formatting': 'Ensure consistent bullet points, dates, and formatting styles',
            'Unclear or missing section headers': 'Use clear, bold section headers like "Work Experience", "Skills"'
        }
        
        for key, action in actions.items():
            if key.lower() in missing_criteria.lower():
                return action
        
        return 'Review and improve this aspect of your resume formatting'
