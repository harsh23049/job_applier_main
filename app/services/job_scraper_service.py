"""
Job scraping service for RSS feeds
"""

import feedparser
import requests
from typing import List, Dict, Optional
from datetime import datetime, timedelta
import logging
import re
from sqlalchemy.orm import Session

from ..models.job import Job
from ..utils.resume_parser import ResumeParser

logger = logging.getLogger(__name__)


class JobScraperService:
    """Service for scraping jobs from RSS feeds"""
    
    RSS_SOURCES = {
        'remoteok': {
            'url': 'https://remoteok.io/remote-dev-jobs.rss',
            'name': 'RemoteOK'
        },
        'weworkremotely': {
            'url': 'https://weworkremotely.com/categories/remote-programming-jobs.rss',
            'name': 'We Work Remotely'
        },
        'authenticjobs': {
            'url': 'https://authenticjobs.com/rss/custom.php?terms=&type=1,4&cats=5',
            'name': 'Authentic Jobs'
        }
    }
    
    @staticmethod
    def scrape_jobs(source: str = None, limit: int = 50) -> List[Dict]:
        """Scrape jobs from RSS feeds"""
        
        sources_to_scrape = []
        if source and source in JobScraperService.RSS_SOURCES:
            sources_to_scrape = [source]
        else:
            sources_to_scrape = list(JobScraperService.RSS_SOURCES.keys())
        
        all_jobs = []
        
        for source_key in sources_to_scrape:
            source_info = JobScraperService.RSS_SOURCES[source_key]
            
            try:
                jobs = JobScraperService._scrape_source(source_key, source_info, limit)
                all_jobs.extend(jobs)
                logger.info(f"Scraped {len(jobs)} jobs from {source_info['name']}")
                
            except Exception as e:
                logger.error(f"Failed to scrape {source_info['name']}: {e}")
        
        return all_jobs[:limit]
    
    @staticmethod
    def _scrape_source(source_key: str, source_info: Dict, limit: int) -> List[Dict]:
        """Scrape jobs from a specific RSS source"""
        
        try:
            # Parse RSS feed
            feed = feedparser.parse(source_info['url'])
            
            if not feed.entries:
                logger.warning(f"No entries found in {source_info['name']} RSS feed")
                return []
            
            jobs = []
            
            for entry in feed.entries[:limit]:
                try:
                    job_data = JobScraperService._parse_entry(entry, source_key, source_info['name'])
                    if job_data:
                        jobs.append(job_data)
                        
                except Exception as e:
                    logger.warning(f"Failed to parse job entry: {e}")
                    continue
            
            return jobs
            
        except Exception as e:
            logger.error(f"Failed to fetch RSS feed from {source_info['url']}: {e}")
            return []
    
    @staticmethod
    def _parse_entry(entry, source_key: str, source_name: str) -> Optional[Dict]:
        """Parse individual RSS entry into job data"""
        
        try:
            # Extract basic information
            title = entry.get('title', '').strip()
            description = entry.get('description', '') or entry.get('summary', '')
            link = entry.get('link', '')
            
            if not title or not link:
                return None
            
            # Clean HTML from description
            description = JobScraperService._clean_html(description)
            
            # Extract company name
            company = JobScraperService._extract_company(title, description, source_key)
            
            # Extract location
            location = JobScraperService._extract_location(title, description)
            
            # Extract employment type
            employment_type = JobScraperService._extract_employment_type(title, description)
            
            # Extract salary information
            salary_info = JobScraperService._extract_salary(description)
            
            # Parse published date
            published_date = None
            if hasattr(entry, 'published_parsed') and entry.published_parsed:
                published_date = datetime(*entry.published_parsed[:6])
            elif hasattr(entry, 'published'):
                try:
                    published_date = datetime.strptime(entry.published[:19], '%Y-%m-%dT%H:%M:%S')
                except (ValueError, AttributeError):
                    pass
            
            # Extract skills
            skills = JobScraperService._extract_skills_from_text(description)
            
            job_data = {
                'title': title,
                'company': company,
                'description': description,
                'location': location,
                'salary_min': salary_info.get('min'),
                'salary_max': salary_info.get('max'),
                'salary_currency': salary_info.get('currency', 'USD'),
                'employment_type': employment_type,
                'job_url': link,
                'source': source_name,
                'source_id': JobScraperService._generate_source_id(link),
                'required_skills': skills.get('required', []),
                'preferred_skills': skills.get('preferred', []),
                'is_remote': JobScraperService._is_remote_job(title, description, location),
                'posted_date': published_date
            }
            
            return job_data
            
        except Exception as e:
            logger.error(f"Error parsing job entry: {e}")
            return None
    
    @staticmethod
    def _clean_html(text: str) -> str:
        """Remove HTML tags and clean text"""
        
        # Remove HTML tags
        text = re.sub(r'<[^>]+>', '', text)
        
        # Decode HTML entities
        import html
        text = html.unescape(text)
        
        # Clean whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        
        return text
    
    @staticmethod
    def _extract_company(title: str, description: str, source_key: str) -> str:
        """Extract company name from title or description"""
        
        # Try to extract from title patterns
        company_patterns = [
            r'at\s+([A-Z][a-zA-Z\s&.,-]+?)(?:\s*[-|:])',
            r'@\s*([A-Z][a-zA-Z\s&.,-]+?)(?:\s*[-|:])',
            r'^([A-Z][a-zA-Z\s&.,-]+?)\s*[-:]',
        ]
        
        for pattern in company_patterns:
            match = re.search(pattern, title)
            if match:
                company = match.group(1).strip()
                if len(company) > 2 and company.lower() not in ['remote', 'full time', 'part time']:
                    return company
        
        # Try to extract from description
        desc_patterns = [
            r'(?:Company|Employer):\s*([A-Z][a-zA-Z\s&.,-]+)',
            r'(?:Join|Work at)\s+([A-Z][a-zA-Z\s&.,-]+)',
        ]
        
        for pattern in desc_patterns:
            match = re.search(pattern, description, re.IGNORECASE)
            if match:
                company = match.group(1).strip()
                if len(company) > 2:
                    return company
        
        return "Company Name Not Specified"
    
    @staticmethod
    def _extract_location(title: str, description: str) -> Optional[str]:
        """Extract location from title or description"""
        
        # Location patterns
        location_patterns = [
            r'(?:Remote|Worldwide|Global)',
            r'(?:USA|US|United States)',
            r'(?:UK|United Kingdom)',
            r'(?:EU|Europe)',
            r'[A-Z][a-z]+,\s*[A-Z]{2,}',  # City, State/Country
            r'[A-Z][a-z]+\s*[A-Z][a-z]+',  # City State
        ]
        
        text = title + " " + description
        
        for pattern in location_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(0).strip()
        
        return None
    
    @staticmethod
    def _extract_employment_type(title: str, description: str) -> Optional[str]:
        """Extract employment type"""
        
        text = (title + " " + description).lower()
        
        if any(term in text for term in ['full time', 'full-time', 'fulltime']):
            return 'full-time'
        elif any(term in text for term in ['part time', 'part-time', 'parttime']):
            return 'part-time'
        elif any(term in text for term in ['contract', 'contractor', 'freelance']):
            return 'contract'
        elif any(term in text for term in ['intern', 'internship']):
            return 'internship'
        
        return 'full-time'  # Default
    
    @staticmethod
    def _extract_salary(description: str) -> Dict:
        """Extract salary information"""
        
        salary_info = {'min': None, 'max': None, 'currency': 'USD'}
        
        # Salary patterns
        patterns = [
            r'\$(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)\s*[-to–]\s*\$(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)',
            r'\$(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)',
            r'(\d{1,3}(?:,\d{3})*)\s*[-to–]\s*(\d{1,3}(?:,\d{3})*)\s*(?:USD|dollars)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, description, re.IGNORECASE)
            if match:
                try:
                    if len(match.groups()) == 2:
                        salary_info['min'] = float(match.group(1).replace(',', ''))
                        salary_info['max'] = float(match.group(2).replace(',', ''))
                    else:
                        salary_info['min'] = float(match.group(1).replace(',', ''))
                    break
                except ValueError:
                    continue
        
        return salary_info
    
    @staticmethod
    def _extract_skills_from_text(text: str) -> Dict[str, List[str]]:
        """Extract skills from job description"""
        
        # Use the same skill extraction as resume parser
        skills = ResumeParser.extract_skills(text)
        
        # Categorize as required vs preferred based on context
        required_skills = []
        preferred_skills = []
        
        text_lower = text.lower()
        
        for skill in skills:
            skill_contexts = [
                f"required {skill.lower()}",
                f"must have {skill.lower()}",
                f"experience with {skill.lower()}",
                f"{skill.lower()} required"
            ]
            
            if any(context in text_lower for context in skill_contexts):
                required_skills.append(skill)
            else:
                preferred_skills.append(skill)
        
        # If no explicit requirements found, treat first half as required
        if not required_skills and skills:
            mid_point = len(skills) // 2
            required_skills = skills[:mid_point]
            preferred_skills = skills[mid_point:]
        
        return {
            'required': required_skills,
            'preferred': preferred_skills
        }
    
    @staticmethod
    def _is_remote_job(title: str, description: str, location: str) -> bool:
        """Determine if job is remote"""
        
        text = (title + " " + description + " " + (location or "")).lower()
        
        remote_indicators = [
            'remote', 'work from home', 'telecommute', 'distributed',
            'anywhere', 'worldwide', 'global', 'virtual'
        ]
        
        return any(indicator in text for indicator in remote_indicators)
    
    @staticmethod
    def _generate_source_id(url: str) -> str:
        """Generate unique source ID from URL"""
        
        import hashlib
        return hashlib.md5(url.encode()).hexdigest()[:12]
    
    @staticmethod
    def save_jobs_to_database(jobs: List[Dict], db: Session) -> int:
        """Save scraped jobs to database"""
        
        saved_count = 0
        
        for job_data in jobs:
            try:
                # Check if job already exists
                existing_job = db.query(Job).filter(
                    Job.source_id == job_data['source_id']
                ).first()
                
                if existing_job:
                    continue  # Skip duplicates
                
                # Create new job
                job = Job(**job_data)
                
                # Add skills
                for skill in job_data.get('required_skills', []):
                    job.add_required_skill(skill)
                
                for skill in job_data.get('preferred_skills', []):
                    job.add_preferred_skill(skill)
                
                db.add(job)
                saved_count += 1
                
            except Exception as e:
                logger.error(f"Failed to save job: {e}")
                continue
        
        try:
            db.commit()
            logger.info(f"Saved {saved_count} new jobs to database")
        except Exception as e:
            db.rollback()
            logger.error(f"Failed to commit jobs to database: {e}")
            saved_count = 0
        
        return saved_count
