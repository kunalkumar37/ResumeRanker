import pytest
import sys
import os

# Add the app directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'app'))

@pytest.fixture
def sample_jd_text():
    return """
    Senior Backend Developer - Oracle Fusion
    Required: PL/SQL, Oracle Database, BI Publisher, VBCS. 3+ years experience. 
    Nice to have: Docker, AWS.
    """

@pytest.fixture
def sample_resume_text():
    return """
    Kunal Kumar
    Email: kunal@example.com
    Phone: 123-456-7890
    
    Experience: Backend Developer at Heliware (Feb 2020 - Jul 2024)
    Skills: Python, PL/SQL, Oracle, BI Publisher, VBCS, SQL
    Education: BCA
    """

@pytest.fixture
def sample_skills_taxonomy():
    return [
        "Python", "Java", "JavaScript", "C++", "C#", "PHP", "Ruby", "Go", "Rust", "Swift", "Kotlin",
        "React", "Angular", "Vue", "Node.js", "Django", "Flask", "Spring", "Laravel", "Express",
        "AWS", "Azure", "GCP", "Docker", "Kubernetes", "Jenkins", "Git", "SQL", "MongoDB", "PostgreSQL", "MySQL"
    ]
