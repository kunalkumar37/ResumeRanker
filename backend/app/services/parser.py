import spacy
import re
from typing import Dict, Any, List, Optional
from datetime import datetime
import json

class DocumentParser:
    """Parse job descriptions and resumes into structured data"""
    
    def __init__(self):
        # Load spaCy model
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            # Fallback if model not installed
            self.nlp = None
    
    def parse_job_description(self, text: str) -> Dict[str, Any]:
        """Parse job description into structured format"""
        if not text:
            return {}
        
        # Clean and normalize text
        text = self._normalize_text(text)
        
        # Extract title
        title = self._extract_job_title(text)
        
        # Extract skills
        skills = self._extract_skills(text)
        
        # Extract experience requirements
        min_experience = self._extract_experience_requirement(text)
        
        # Extract must-have skills
        must_have_skills = self._extract_must_have_skills(text)
        
        # Extract nice-to-have skills
        nice_to_have = self._extract_nice_to_have_skills(text)
        
        return {
            "title": title,
            "skills": skills,
            "min_experience_years": min_experience,
            "must_have_skills": must_have_skills,
            "nice_to_have": nice_to_have
        }
    
    def parse_resume(self, text: str) -> Dict[str, Any]:
        """Parse resume into structured format"""
        if not text:
            return {}
        
        # Clean and normalize text
        text = self._normalize_text(text)
        
        # Extract name
        name = self._extract_name(text)
        
        # Extract contact info
        contacts = self._extract_contacts(text)
        
        # Extract skills
        skills = self._extract_skills(text)
        
        # Extract experience
        experience_years, jobs = self._extract_experience(text)
        
        # Extract education
        education = self._extract_education(text)
        
        return {
            "name": name,
            "contacts": contacts,
            "experience_years": experience_years,
            "skills": skills,
            "jobs": jobs,
            "education": education
        }
    
    def _normalize_text(self, text: str) -> str:
        """Normalize text by removing extra whitespace and common artifacts"""
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        # Remove common PDF artifacts
        text = re.sub(r'[^\w\s@.,!?()-]', ' ', text)
        return text.strip()
    
    def _extract_job_title(self, text: str) -> str:
        """Extract job title from job description"""
        # Look for common patterns
        patterns = [
            r'(?:Job Title|Position|Role):\s*([^\n]+)',
            r'^([A-Z][^a-z]*\s+(?:Developer|Engineer|Manager|Analyst|Specialist|Coordinator|Director|Lead|Senior|Junior))',
            r'([A-Z][^a-z]*\s+(?:Developer|Engineer|Manager|Analyst|Specialist|Coordinator|Director|Lead|Senior|Junior))'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        
        # Fallback: first line if it looks like a title
        first_line = text.split('\n')[0].strip()
        if len(first_line) < 100 and any(word in first_line.lower() for word in ['developer', 'engineer', 'manager', 'analyst']):
            return first_line
        
        return "Unknown Position"
    
    def _extract_skills(self, text: str) -> List[str]:
        """Extract skills from text"""
        # Load skills taxonomy
        try:
            with open("app/data/skills_taxonomy.json", "r") as f:
                skills_taxonomy = json.load(f)
        except:
            skills_taxonomy = []
        
        found_skills = []
        text_lower = text.lower()
        
        # Check for exact matches
        for skill in skills_taxonomy:
            if skill.lower() in text_lower:
                found_skills.append(skill)
        
        # Also look for common skill patterns
        skill_patterns = [
            r'\b(?:Python|Java|JavaScript|C\+\+|C#|PHP|Ruby|Go|Rust|Swift|Kotlin)\b',
            r'\b(?:React|Angular|Vue|Node\.?js|Django|Flask|Spring|Laravel|Express)\b',
            r'\b(?:AWS|Azure|GCP|Docker|Kubernetes|Jenkins|Git|SQL|MongoDB|PostgreSQL|MySQL)\b',
            r'\b(?:Machine Learning|AI|Data Science|Analytics|Statistics|Python|R|TensorFlow|PyTorch)\b'
        ]
        
        for pattern in skill_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            found_skills.extend(matches)
        
        # Remove duplicates and return
        return list(set(found_skills))
    
    def _extract_experience_requirement(self, text: str) -> int:
        """Extract minimum experience requirement"""
        patterns = [
            r'(\d+)\+?\s*years?\s*(?:of\s*)?experience',
            r'(\d+)\+?\s*years?\s*(?:in\s*)?',
            r'minimum\s*(\d+)\s*years?'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return int(match.group(1))
        
        return 0
    
    def _extract_must_have_skills(self, text: str) -> List[str]:
        """Extract must-have skills"""
        must_have_patterns = [
            r'must\s+have[:\s]+([^.\n]+)',
            r'required[:\s]+([^.\n]+)',
            r'minimum\s+requirements[:\s]+([^.\n]+)'
        ]
        
        must_have_skills = []
        for pattern in must_have_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                # Split by common delimiters and extract skills
                skills = re.split(r'[,;]', match)
                must_have_skills.extend([skill.strip() for skill in skills if skill.strip()])
        
        return must_have_skills[:10]  # Limit to top 10
    
    def _extract_nice_to_have_skills(self, text: str) -> List[str]:
        """Extract nice-to-have skills"""
        nice_to_have_patterns = [
            r'nice\s+to\s+have[:\s]+([^.\n]+)',
            r'preferred[:\s]+([^.\n]+)',
            r'bonus[:\s]+([^.\n]+)'
        ]
        
        nice_to_have_skills = []
        for pattern in nice_to_have_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                skills = re.split(r'[,;]', match)
                nice_to_have_skills.extend([skill.strip() for skill in skills if skill.strip()])
        
        return nice_to_have_skills[:10]  # Limit to top 10
    
    def _extract_name(self, text: str) -> str:
        """Extract name from resume"""
        if self.nlp:
            doc = self.nlp(text[:500])  # Only process first 500 chars for efficiency
            for ent in doc.ents:
                if ent.label_ == "PERSON":
                    return ent.text.strip()
        
        # Fallback: first line if it looks like a name
        first_line = text.split('\n')[0].strip()
        if len(first_line) < 50 and not any(word in first_line.lower() for word in ['email', 'phone', 'address', 'resume', 'cv']):
            return first_line
        
        return "Unknown"
    
    def _extract_contacts(self, text: str) -> Dict[str, str]:
        """Extract contact information"""
        contacts = {}
        
        # Email
        email_match = re.search(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', text)
        if email_match:
            contacts["email"] = email_match.group()
        
        # Phone
        phone_match = re.search(r'(\+?1[-.\s]?)?\(?([0-9]{3})\)?[-.\s]?([0-9]{3})[-.\s]?([0-9]{4})', text)
        if phone_match:
            contacts["phone"] = phone_match.group()
        
        return contacts
    
    def _extract_experience(self, text: str) -> tuple[int, List[Dict[str, Any]]]:
        """Extract work experience"""
        jobs = []
        total_years = 0
        
        # Look for experience sections
        experience_section = self._find_section(text, ["experience", "work experience", "employment", "career"])
        
        if experience_section:
            # Extract job entries
            job_entries = re.findall(r'([^.\n]+(?:Developer|Engineer|Manager|Analyst|Specialist|Coordinator|Director|Lead|Senior|Junior)[^.\n]*)', experience_section, re.IGNORECASE)
            
            for job in job_entries[:5]:  # Limit to 5 most recent jobs
                # Extract dates
                dates = re.findall(r'(\d{4}|\d{1,2}/\d{4}|\d{1,2}-\d{4})', job)
                if len(dates) >= 2:
                    start_date = dates[0]
                    end_date = dates[1] if dates[1] != start_date else "Present"
                    
                    # Calculate years
                    try:
                        start_year = int(re.findall(r'\d{4}', start_date)[0])
                        end_year = datetime.now().year if end_date == "Present" else int(re.findall(r'\d{4}', end_date)[0])
                        years = end_year - start_year
                        total_years += max(0, years)
                    except:
                        pass
                
                jobs.append({
                    "title": job.split(' at ')[0].strip() if ' at ' in job else job.strip(),
                    "company": job.split(' at ')[1].split('(')[0].strip() if ' at ' in job else "Unknown",
                    "start": start_date if 'start_date' in locals() else "Unknown",
                    "end": end_date if 'end_date' in locals() else "Present"
                })
        
        return total_years, jobs
    
    def _extract_education(self, text: str) -> List[Dict[str, Any]]:
        """Extract education information"""
        education = []
        
        # Look for education section
        education_section = self._find_section(text, ["education", "academic", "qualifications"])
        
        if education_section:
            # Look for degree patterns
            degree_patterns = [
                r'(Bachelor|Master|PhD|B\.?S\.?|M\.?S\.?|B\.?A\.?|M\.?A\.?|B\.?Tech|M\.?Tech)\s+(?:in\s+)?([^,\n]+)',
                r'([^,\n]*(?:University|College|Institute)[^,\n]*)'
            ]
            
            for pattern in degree_patterns:
                matches = re.findall(pattern, education_section, re.IGNORECASE)
                for match in matches:
                    if isinstance(match, tuple):
                        degree, field = match
                        education.append({
                            "degree": degree.strip(),
                            "field": field.strip(),
                            "year": "Unknown"
                        })
                    else:
                        education.append({
                            "degree": "Unknown",
                            "field": match.strip(),
                            "year": "Unknown"
                        })
        
        return education[:3]  # Limit to 3 most recent
    
    def _find_section(self, text: str, section_names: List[str]) -> str:
        """Find a specific section in the text"""
        for section_name in section_names:
            pattern = rf'{section_name}[:\s]*([^#\n]*(?:\n[^#\n]*)*)'
            match = re.search(pattern, text, re.IGNORECASE | re.DOTALL)
            if match:
                return match.group(1).strip()
        return ""
