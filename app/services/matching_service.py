"""
Job-Resume matching service using TF-IDF and spaCy
"""

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from typing import List, Dict, Tuple, Optional
import numpy as np
import logging
import re

logger = logging.getLogger(__name__)

# Try to import spaCy
try:
    import spacy
    nlp = None
    try:
        nlp = spacy.load("en_core_web_sm")
        logger.info("spaCy model loaded successfully")
    except OSError:
        logger.warning("spaCy model 'en_core_web_sm' not found")
except ImportError:
    logger.warning("spaCy not installed")
    nlp = None


class MatchingService:
    """Advanced job-resume matching using NLP techniques"""
    
    def __init__(self):
        self.vectorizer = TfidfVectorizer(
            max_features=5000,
            stop_words='english',
            ngram_range=(1, 2),
            lowercase=True,
            min_df=1,
            max_df=0.95
        )
        self.is_fitted = False
    
    def calculate_match_score(self, resume_text: str, job_description: str) -> Dict:
        """Calculate comprehensive match score between resume and job"""
        
        try:
            # 1. TF-IDF similarity
            tfidf_score = self._calculate_tfidf_similarity(resume_text, job_description)
            
            # 2. Skill matching
            skill_score, skill_details = self._calculate_skill_match(resume_text, job_description)
            
            # 3. Experience matching (if spaCy available)
            experience_score = self._calculate_experience_match(resume_text, job_description)
            
            # 4. Keyword matching
            keyword_score, keyword_details = self._calculate_keyword_match(resume_text, job_description)
            
            # 5. Calculate weighted overall score
            overall_score = (
                tfidf_score * 0.3 +
                skill_score * 0.35 +
                experience_score * 0.15 +
                keyword_score * 0.2
            )
            
            return {
                'overall_score': min(round(overall_score, 2), 100.0),
                'tfidf_score': round(tfidf_score, 2),
                'skill_score': round(skill_score, 2),
                'experience_score': round(experience_score, 2),
                'keyword_score': round(keyword_score, 2),
                'skill_details': skill_details,
                'keyword_details': keyword_details,
                'confidence': self._get_confidence_level(overall_score)
            }
            
        except Exception as e:
            logger.error(f"Error calculating match score: {e}")
            return {
                'overall_score': 0.0,
                'tfidf_score': 0.0,
                'skill_score': 0.0,
                'experience_score': 0.0,
                'keyword_score': 0.0,
                'skill_details': {'matched': [], 'missing': []},
                'keyword_details': {'matched': [], 'missing': []},
                'confidence': 'low',
                'error': str(e)
            }
    
    def _calculate_tfidf_similarity(self, resume_text: str, job_description: str) -> float:
        """Calculate TF-IDF cosine similarity"""
        
        try:
            # Prepare documents
            documents = [
                self._preprocess_text(resume_text),
                self._preprocess_text(job_description)
            ]
            
            # Fit and transform
            tfidf_matrix = self.vectorizer.fit_transform(documents)
            
            # Calculate cosine similarity
            similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
            
            # Convert to percentage
            return min(similarity * 100, 100.0)
            
        except Exception as e:
            logger.error(f"TF-IDF calculation error: {e}")
            return 0.0
    
    def _calculate_skill_match(self, resume_text: str, job_description: str) -> Tuple[float, Dict]:
        """Calculate skill-based matching score"""
        
        # Extract skills using predefined lists and patterns
        resume_skills = self._extract_skills(resume_text)
        job_skills = self._extract_skills(job_description)
        
        if not job_skills:
            return 50.0, {'matched': [], 'missing': [], 'resume_skills': resume_skills}
        
        # Find matches
        resume_skills_lower = [skill.lower() for skill in resume_skills]
        
        matched_skills = []
        missing_skills = []
        
        for job_skill in job_skills:
            if job_skill.lower() in resume_skills_lower:
                matched_skills.append(job_skill)
            else:
                missing_skills.append(job_skill)
        
        # Calculate score
        if job_skills:
            skill_score = (len(matched_skills) / len(job_skills)) * 100
        else:
            skill_score = 0.0
        
        details = {
            'matched': matched_skills,
            'missing': missing_skills,
            'resume_skills': resume_skills,
            'job_skills': job_skills,
            'match_ratio': round(len(matched_skills) / len(job_skills), 2) if job_skills else 0
        }
        
        return min(skill_score, 100.0), details
    
    def _calculate_experience_match(self, resume_text: str, job_description: str) -> float:
        """Calculate experience level matching"""
        
        try:
            # Extract experience requirements from job
            job_years = self._extract_years_experience(job_description)
            resume_years = self._extract_years_experience(resume_text)
            
            if job_years is None:
                return 75.0  # Default score when no requirement specified
            
            if resume_years is None:
                return 40.0  # Lower score when resume doesn't specify experience
            
            # Calculate experience match
            if resume_years >= job_years:
                # Overqualification check
                if resume_years > job_years * 2:
                    return 80.0  # Slightly lower for overqualification
                else:
                    return 95.0  # Good match
            else:
                # Underqualified - scale based on gap
                gap_ratio = resume_years / job_years
                if gap_ratio >= 0.8:
                    return 85.0  # Close enough
                elif gap_ratio >= 0.6:
                    return 65.0  # Significant gap
                else:
                    return 35.0  # Large gap
                    
        except Exception as e:
            logger.error(f"Experience matching error: {e}")
            return 50.0
    
    def _calculate_keyword_match(self, resume_text: str, job_description: str) -> Tuple[float, Dict]:
        """Calculate important keyword matching"""
        
        # Important keywords that boost matching
        important_keywords = self._extract_important_keywords(job_description)
        resume_text_lower = resume_text.lower()
        
        matched_keywords = []
        missing_keywords = []
        
        for keyword in important_keywords:
            if keyword.lower() in resume_text_lower:
                matched_keywords.append(keyword)
            else:
                missing_keywords.append(keyword)
        
        # Calculate score
        if important_keywords:
            keyword_score = (len(matched_keywords) / len(important_keywords)) * 100
        else:
            keyword_score = 70.0  # Default when no specific keywords identified
        
        details = {
            'matched': matched_keywords,
            'missing': missing_keywords,
            'total_keywords': len(important_keywords)
        }
        
        return min(keyword_score, 100.0), details
    
    def _preprocess_text(self, text: str) -> str:
        """Preprocess text for TF-IDF analysis"""
        
        # Clean and normalize text
        text = text.lower()
        
        # Remove special characters but keep important ones
        text = re.sub(r'[^\w\s\+\#\.]', ' ', text)
        
        # Normalize whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        
        return text
    
    def _extract_skills(self, text: str) -> List[str]:
        """Extract skills from text"""
        
        # Comprehensive skill list
        skills_list = [
            # Programming Languages
            'python', 'java', 'javascript', 'typescript', 'c++', 'c#', 'php', 'ruby', 'go',
            'rust', 'swift', 'kotlin', 'scala', 'r', 'matlab', 'sql', 'html', 'css', 'sass',
            
            # Frameworks & Libraries
            'react', 'angular', 'vue', 'node.js', 'express', 'django', 'flask', 'spring',
            'laravel', 'rails', 'asp.net', 'jquery', 'bootstrap', 'tailwind', 'next.js',
            
            # Databases
            'mysql', 'postgresql', 'mongodb', 'redis', 'elasticsearch', 'sqlite', 'oracle',
            'cassandra', 'dynamodb', 'firebase',
            
            # Cloud & DevOps
            'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'jenkins', 'git', 'github',
            'gitlab', 'terraform', 'ansible', 'chef', 'puppet',
            
            # Data Science & ML
            'machine learning', 'deep learning', 'tensorflow', 'pytorch', 'scikit-learn',
            'pandas', 'numpy', 'matplotlib', 'tableau', 'power bi',
            
            # Other Technologies
            'linux', 'windows', 'macos', 'apache', 'nginx', 'rest api', 'graphql',
            'microservices', 'agile', 'scrum', 'kanban'
        ]
        
        text_lower = text.lower()
        found_skills = []
        
        for skill in skills_list:
            if skill in text_lower:
                found_skills.append(skill.title())
        
        # Use spaCy for additional entity extraction if available
        if nlp:
            try:
                doc = nlp(text)
                for ent in doc.ents:
                    if ent.label_ in ['ORG', 'PRODUCT', 'LANGUAGE'] and len(ent.text) > 2:
                        skill_candidate = ent.text.strip()
                        if skill_candidate.lower() not in [s.lower() for s in found_skills]:
                            found_skills.append(skill_candidate)
            except Exception as e:
                logger.warning(f"spaCy skill extraction error: {e}")
        
        return list(set(found_skills))
    
    def _extract_years_experience(self, text: str) -> Optional[float]:
        """Extract years of experience from text"""
        
        patterns = [
            r'(\d+)\+?\s*years?\s*of\s*experience',
            r'(\d+)\+?\s*years?\s*experience',
            r'experience\s*[:.]?\s*(\d+)\+?\s*years?',
            r'(\d+)\+?\s*yr[s]?\s*experience',
            r'minimum\s*(\d+)\s*years?',
            r'at\s*least\s*(\d+)\s*years?'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text.lower())
            if match:
                try:
                    return float(match.group(1))
                except ValueError:
                    continue
        
        return None
    
    def _extract_important_keywords(self, job_description: str) -> List[str]:
        """Extract important keywords from job description"""
        
        # Keywords that often indicate important requirements
        important_patterns = [
            r'(?:required|must have|essential):\s*([^.]+)',
            r'(?:experience with|knowledge of):\s*([^.]+)',
            r'(?:proficient in|expertise in):\s*([^.]+)',
        ]
        
        keywords = []
        text_lower = job_description.lower()
        
        for pattern in important_patterns:
            matches = re.findall(pattern, text_lower)
            for match in matches:
                # Split by common separators
                parts = re.split(r'[,;/&\n]', match)
                for part in parts:
                    part = part.strip()
                    if len(part) > 2 and len(part) < 30:
                        keywords.append(part)
        
        # Also look for capitalized terms (often technologies)
        capitalized_pattern = r'\b[A-Z][a-zA-Z]+(?:\.[a-z]+|\+\+)?\b'
        capitalized_terms = re.findall(capitalized_pattern, job_description)
        
        for term in capitalized_terms:
            if len(term) > 2 and term not in keywords:
                keywords.append(term)
        
        return list(set(keywords[:20]))  # Limit to top 20 keywords
    
    def batch_calculate_matches(self, resume_text: str, job_descriptions: List[str]) -> List[Dict]:
        """Calculate matches for one resume against multiple jobs"""
        
        matches = []
        
        for i, job_desc in enumerate(job_descriptions):
            try:
                match_result = self.calculate_match_score(resume_text, job_desc)
                match_result['job_index'] = i
                matches.append(match_result)
                
            except Exception as e:
                logger.error(f"Error calculating match for job {i}: {e}")
                matches.append({
                    'job_index': i,
                    'overall_score': 0.0,
                    'error': str(e)
                })
        
        # Sort by overall score (descending)
        matches.sort(key=lambda x: x.get('overall_score', 0), reverse=True)
        
        return matches
    
    def _get_confidence_level(self, score: float) -> str:
        """Get confidence level based on match score"""
        if score > 70:
            return 'high'
        elif score > 40:
            return 'medium'
        else:
            return 'low'
