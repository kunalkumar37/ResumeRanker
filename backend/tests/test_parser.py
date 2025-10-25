import pytest
import sys
import os

# Add the app directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'app'))

from services.parser import DocumentParser

class TestDocumentParser:
    def setup_method(self):
        self.parser = DocumentParser()
    
    def test_parse_job_description(self):
        jd_text = """
        Senior Backend Developer - Oracle Fusion
        Required: PL/SQL, Oracle Database, BI Publisher, VBCS. 3+ years experience. 
        Nice to have: Docker, AWS.
        """
        
        result = self.parser.parse_job_description(jd_text)
        
        assert 'title' in result
        assert 'skills' in result
        assert 'min_experience_years' in result
        assert 'must_have_skills' in result
        assert 'nice_to_have' in result
        
        # Check if skills are extracted
        assert len(result['skills']) > 0
        assert result['min_experience_years'] == 3
    
    def test_parse_resume(self):
        resume_text = """
        Kunal Kumar
        Email: kunal@example.com
        Phone: 123-456-7890
        
        Experience: Backend Developer at Heliware (Feb 2020 - Jul 2024)
        Skills: Python, PL/SQL, Oracle, BI Publisher, VBCS, SQL
        Education: BCA
        """
        
        result = self.parser.parse_resume(resume_text)
        
        assert 'name' in result
        assert 'contacts' in result
        assert 'skills' in result
        assert 'experience_years' in result
        assert 'jobs' in result
        assert 'education' in result
        
        # Check if name is extracted
        assert result['name'] != 'Unknown'
        assert len(result['skills']) > 0
    
    def test_extract_skills(self):
        text = "I have experience with Python, JavaScript, React, and AWS."
        skills = self.parser._extract_skills(text)
        
        assert len(skills) > 0
        assert any('python' in skill.lower() for skill in skills)
    
    def test_extract_experience_requirement(self):
        text = "Minimum 5 years of experience required"
        years = self.parser._extract_experience_requirement(text)
        
        assert years == 5
    
    def test_normalize_text(self):
        text = "This   is    a    test    with    extra    spaces"
        normalized = self.parser._normalize_text(text)
        
        assert "  " not in normalized
        assert normalized == "This is a test with extra spaces"
