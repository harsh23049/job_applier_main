"""
Resume parsing utilities using pdfplumber and python-docx
"""

import re
import pdfplumber
from docx import Document
from typing import Dict, List, Optional, Tuple
import logging

logger = logging.getLogger(__name__)


class ResumeParser:
    """Parse resume content from PDF and DOCX files"""
    
    # Common section headers
    SECTION_HEADERS = {
        'contact': ['contact', 'personal information', 'personal details'],
        'summary': ['summary', 'profile', 'objective', 'about', 'overview'],
        'experience': ['experience', 'work experience', 'employment', 'work history', 'professional experience'],
        'education': ['education', 'academic background', 'qualifications', 'degrees'],
        'skills': ['skills', 'technical skills', 'core competencies', 'expertise', 'technologies'],
        'projects': ['projects', 'personal projects', 'key projects'],
        'certifications': ['certifications', 'licenses', 'certificates'],
        'awards': ['awards', 'honors', 'achievements', 'recognition']
    }
    
    # Contact information patterns
    EMAIL_PATTERN = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    PHONE_PATTERN = r'(\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}'
    LINKEDIN_PATTERN = r'linkedin\.com/in/[\w-]+'
    GITHUB_PATTERN = r'github\.com/[\w-]+'
    
    # Skills patterns
    COMMON_SKILLS = [
        # Programming Languages
        'python', 'java', 'javascript', 'typescript', 'c++', 'c#', 'php', 'ruby', 'go', 'rust',
        'swift', 'kotlin', 'scala', 'r', 'matlab', 'sql', 'html', 'css', 'sass', 'less',
        
        # Frameworks
        'react', 'angular', 'vue', 'node.js', 'express', 'django', 'flask', 'spring', 'laravel',
        'rails', 'asp.net', 'jquery', 'bootstrap', 'tailwind', 'next.js', 'nuxt.js',
        
        # Databases
        'mysql', 'postgresql', 'mongodb', 'redis', 'elasticsearch', 'sqlite', 'oracle',
        'cassandra', 'dynamodb', 'firebase',
        
        # Cloud & DevOps
        'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'jenkins', 'git', 'github', 'gitlab',
        'terraform', 'ansible', 'chef', 'puppet', 'vagrant',
        
        # Data Science & ML
        'machine learning', 'deep learning', 'tensorflow', 'pytorch', 'scikit-learn', 'pandas',
        'numpy', 'matplotlib', 'seaborn', 'jupyter', 'tableau', 'power bi',
        
        # Other Technologies
        'linux', 'windows', 'macos', 'apache', 'nginx', 'rest api', 'graphql', 'microservices',
        'agile', 'scrum', 'kanban', 'ci/cd', 'tdd', 'bdd'
    ]
    
    @staticmethod
    def extract_text_from_pdf(file_path: str) -> str:
        """Extract text from PDF file"""
        try:
            text = ""
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
            return text.strip()
        except Exception as e:
            logger.error(f"Error extracting text from PDF {file_path}: {e}")
            raise
    
    @staticmethod
    def extract_text_from_docx(file_path: str) -> str:
        """Extract text from DOCX file"""
        try:
            doc = Document(file_path)
            text = []
            
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    text.append(paragraph.text.strip())
            
            return "\n".join(text)
        except Exception as e:
            logger.error(f"Error extracting text from DOCX {file_path}: {e}")
            raise
    
    @staticmethod
    def extract_text(file_path: str, file_type: str) -> str:
        """Extract text based on file type"""
        file_type = file_type.lower()
        
        if file_type == 'pdf':
            return ResumeParser.extract_text_from_pdf(file_path)
        elif file_type in ['docx', 'doc']:
            return ResumeParser.extract_text_from_docx(file_path)
        else:
            raise ValueError(f"Unsupported file type: {file_type}")
    
    @staticmethod
    def clean_text(text: str) -> str:
        """Clean and normalize text"""
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove special characters but keep important punctuation
        text = re.sub(r'[^\w\s@.\-\(\)\+]', ' ', text)
        
        # Normalize line breaks
        text = re.sub(r'\n\s*\n', '\n\n', text)
        
        return text.strip()
    
    @staticmethod
    def extract_contact_info(text: str) -> Dict[str, Optional[str]]:
        """Extract contact information"""
        contact_info = {
            'email': None,
            'phone': None,
            'linkedin': None,
            'github': None
        }
        
        # Extract email
        email_match = re.search(ResumeParser.EMAIL_PATTERN, text, re.IGNORECASE)
        if email_match:
            contact_info['email'] = email_match.group()
        
        # Extract phone
        phone_match = re.search(ResumeParser.PHONE_PATTERN, text)
        if phone_match:
            contact_info['phone'] = phone_match.group()
        
        # Extract LinkedIn
        linkedin_match = re.search(ResumeParser.LINKEDIN_PATTERN, text, re.IGNORECASE)
        if linkedin_match:
            contact_info['linkedin'] = 'https://' + linkedin_match.group()
        
        # Extract GitHub
        github_match = re.search(ResumeParser.GITHUB_PATTERN, text, re.IGNORECASE)
        if github_match:
            contact_info['github'] = 'https://' + github_match.group()
        
        return contact_info
    
    @staticmethod
    def extract_skills(text: str) -> List[str]:
        """Extract skills from resume text"""
        text_lower = text.lower()
        found_skills = []
        
        for skill in ResumeParser.COMMON_SKILLS:
            if skill.lower() in text_lower:
                found_skills.append(skill.title())
        
        # Remove duplicates and sort
        return sorted(set(found_skills))
    
    @staticmethod
    def extract_experience_years(text: str) -> Optional[float]:
        """Extract years of experience"""
        patterns = [
            r'(\d+)\+?\s*years?\s*of\s*experience',
            r'(\d+)\+?\s*years?\s*experience',
            r'experience\s*:\s*(\d+)\+?\s*years?',
            r'(\d+)\+?\s*yr\s*experience'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                try:
                    return float(match.group(1))
                except ValueError:
                    continue
        
        return None
    
    @staticmethod
    def extract_education_level(text: str) -> Optional[str]:
        """Extract highest education level"""
        education_levels = {
            'phd': ['ph.d', 'phd', 'doctorate', 'doctoral'],
            'masters': ['master', 'mba', 'm.s.', 'ms', 'm.a.', 'ma', 'meng'],
            'bachelors': ['bachelor', 'b.s.', 'bs', 'b.a.', 'ba', 'b.eng', 'beng'],
            'associates': ['associate', 'a.s.', 'as', 'a.a.', 'aa'],
            'high school': ['high school', 'diploma', 'ged']
        }
        
        text_lower = text.lower()
        
        for level, keywords in education_levels.items():
            for keyword in keywords:
                if keyword in text_lower:
                    return level.title()
        
        return None
    
    @staticmethod
    def identify_sections(text: str) -> Dict[str, str]:
        """Identify and extract different sections of resume"""
        sections = {}
        lines = text.split('\n')
        current_section = None
        section_content = []
        
        for line in lines:
            line_clean = line.strip().lower()
            
            # Check if line is a section header
            found_section = None
            for section_type, headers in ResumeParser.SECTION_HEADERS.items():
                for header in headers:
                    if header in line_clean and len(line_clean) < 50:  # Headers are usually short
                        found_section = section_type
                        break
                if found_section:
                    break
            
            if found_section:
                # Save previous section
                if current_section and section_content:
                    sections[current_section] = '\n'.join(section_content).strip()
                
                # Start new section
                current_section = found_section
                section_content = []
            else:
                # Add line to current section
                if line.strip():
                    section_content.append(line.strip())
        
        # Save last section
        if current_section and section_content:
            sections[current_section] = '\n'.join(section_content).strip()
        
        return sections
    
    @staticmethod
    def parse_resume(file_path: str, file_type: str) -> Dict:
        """Main resume parsing function"""
        try:
            # Extract raw text
            raw_text = ResumeParser.extract_text(file_path, file_type)
            
            # Clean text
            cleaned_text = ResumeParser.clean_text(raw_text)
            
            # Extract information
            contact_info = ResumeParser.extract_contact_info(cleaned_text)
            skills = ResumeParser.extract_skills(cleaned_text)
            experience_years = ResumeParser.extract_experience_years(cleaned_text)
            education_level = ResumeParser.extract_education_level(cleaned_text)
            sections = ResumeParser.identify_sections(cleaned_text)
            
            return {
                'raw_text': raw_text,
                'formatted_text': cleaned_text,
                'contact_info': contact_info,
                'extracted_skills': skills,
                'experience_years': experience_years,
                'education_level': education_level,
                'sections': sections,
                'word_count': len(cleaned_text.split()),
                'character_count': len(cleaned_text)
            }
            
        except Exception as e:
            logger.error(f"Error parsing resume {file_path}", exc_info=True)
            raise RuntimeError(f"Failed to parse resume: {file_path}") from e
