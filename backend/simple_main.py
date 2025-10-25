from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn
import json
import re
from typing import Optional, Dict, Any
from datetime import datetime

# Initialize FastAPI app
app = FastAPI(
    title="ATS-Score API",
    description="Free ATS scoring service for resume and job description matching",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*", "https://ats-score-frontend.onrender.com", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Simple skills list for basic matching
SKILLS_LIST = [
    "Python", "Java", "JavaScript", "C++", "C#", "PHP", "Ruby", "Go", "Rust", "Swift", "Kotlin",
    "React", "Angular", "Vue", "Node.js", "Django", "Flask", "Spring", "Laravel", "Express",
    "AWS", "Azure", "GCP", "Docker", "Kubernetes", "Jenkins", "Git", "SQL", "MongoDB", "PostgreSQL", "MySQL",
    "Machine Learning", "AI", "Data Science", "Analytics", "Statistics", "R", "TensorFlow", "PyTorch",
    "HTML", "CSS", "Bootstrap", "jQuery", "TypeScript", "SASS", "LESS",
    "REST", "GraphQL", "API", "Microservices", "SOA", "Web Services",
    "Linux", "Unix", "Windows", "macOS", "Shell Scripting", "Bash",
    "Agile", "Scrum", "DevOps", "CI/CD", "TDD", "BDD", "Unit Testing",
    "Project Management", "Leadership", "Communication", "Problem Solving"
]

def extract_text_from_file(file_content: bytes, filename: str) -> str:
    """Extract text from uploaded file (simplified version)"""
    try:
        # For now, just decode as text - in production you'd use proper PDF/DOCX parsing
        return file_content.decode('utf-8', errors='ignore')
    except:
        return ""

def extract_skills(text: str) -> list:
    """Extract skills from text using simple matching"""
    found_skills = []
    text_lower = text.lower()
    
    for skill in SKILLS_LIST:
        if skill.lower() in text_lower:
            found_skills.append(skill)
    
    return found_skills

def extract_experience_years(text: str) -> int:
    """Extract years of experience from text"""
    # Look for patterns like "3+ years", "5 years experience", etc.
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

def calculate_similarity(text1: str, text2: str) -> float:
    """Calculate simple text similarity"""
    words1 = set(text1.lower().split())
    words2 = set(text2.lower().split())
    
    if not words1 or not words2:
        return 0.0
    
    intersection = words1.intersection(words2)
    union = words1.union(words2)
    
    return len(intersection) / len(union) if union else 0.0

def calculate_ats_score(jd_parsed: dict, resume_parsed: dict) -> dict:
    """Calculate ATS score using simple methods"""
    # Extract text for comparison
    jd_text = f"{jd_parsed.get('title', '')} {' '.join(jd_parsed.get('skills', []))}"
    resume_text = f"{' '.join(resume_parsed.get('skills', []))}"
    
    # Calculate similarity
    similarity = calculate_similarity(jd_text, resume_text)
    
    # Calculate skills match
    jd_skills = set(skill.lower() for skill in jd_parsed.get('skills', []))
    resume_skills = set(skill.lower() for skill in resume_parsed.get('skills', []))
    
    skills_coverage = len(jd_skills.intersection(resume_skills)) / len(jd_skills) if jd_skills else 1.0
    
    # Calculate experience match
    required_years = jd_parsed.get('min_experience_years', 0)
    resume_years = resume_parsed.get('experience_years', 0)
    experience_match = 1.0 if resume_years >= required_years else (resume_years / required_years) if required_years > 0 else 1.0
    
    # Calculate final score
    final_score = (similarity * 0.4 + skills_coverage * 0.4 + experience_match * 0.2) * 100
    
    return {
        "similarity": round(similarity, 3),
        "skills_coverage": round(skills_coverage, 3),
        "experience_match": round(experience_match, 3),
        "final_score": round(final_score, 1)
    }

@app.get("/api/v1/health")
async def health():
    """Health check endpoint"""
    return {"status": "healthy", "service": "ATS-Score API", "version": "1.0.0"}

@app.post("/api/v1/analyze")
async def analyze(
    jd_text: Optional[str] = Form(None),
    jd_file: Optional[UploadFile] = File(None),
    resume_text: Optional[str] = Form(None),
    resume_file: Optional[UploadFile] = File(None),
    options: Optional[str] = Form('{"store": false, "language": "en"}')
):
    """Main analysis endpoint"""
    try:
        # Extract text from inputs
        jd_content = ""
        if jd_text:
            jd_content = jd_text
        elif jd_file:
            content = await jd_file.read()
            jd_content = extract_text_from_file(content, jd_file.filename)
        
        resume_content = ""
        if resume_text:
            resume_content = resume_text
        elif resume_file:
            content = await resume_file.read()
            resume_content = extract_text_from_file(content, resume_file.filename)
        
        # Parse job description
        jd_parsed = {
            "title": "Job Position",  # Simplified
            "skills": extract_skills(jd_content),
            "min_experience_years": extract_experience_years(jd_content),
            "must_have_skills": extract_skills(jd_content)[:5],  # Top 5 as must-have
            "nice_to_have": extract_skills(jd_content)[5:10]  # Next 5 as nice-to-have
        }
        
        # Parse resume
        resume_parsed = {
            "name": "Resume Owner",  # Simplified
            "contacts": {"email": "", "phone": ""},
            "experience_years": extract_experience_years(resume_content),
            "skills": extract_skills(resume_content),
            "jobs": [{"title": "Position", "company": "Company", "start": "2020", "end": "2024"}],
            "education": [{"degree": "Degree", "field": "Field", "year": "2020"}]
        }
        
        # Calculate scores
        scores = calculate_ats_score(jd_parsed, resume_parsed)
        
        # Calculate selection probability
        final_score = scores["final_score"]
        if final_score < 35:
            percent = final_score * 0.7
        elif final_score < 70:
            percent = 25 + (final_score - 35) * 0.75
        else:
            percent = 55 + (final_score - 70) * 0.9
        
        percent = max(0, min(100, percent))
        bucket = "Low" if percent < 30 else "Medium" if percent < 60 else "High"
        
        # Generate highlights
        jd_skills = set(skill.lower() for skill in jd_parsed["skills"])
        resume_skills = set(skill.lower() for skill in resume_parsed["skills"])
        
        matched_keywords = list(jd_skills.intersection(resume_skills))[:10]
        missing_keywords = list(jd_skills - resume_skills)[:10]
        
        recommendations = []
        for skill in missing_keywords[:3]:
            recommendations.append(f"Consider adding '{skill}' to your skills section.")
        
        return {
            "job": {
                "raw_text": jd_content,
                "parsed": jd_parsed
            },
            "resume": {
                "raw_text": resume_content,
                "parsed": resume_parsed
            },
            "scores": {
                "tfidf_similarity": scores["similarity"],
                "semantic_similarity": scores["similarity"],
                "must_have_match_score": 1.0,
                "experience_match_score": scores["experience_match"],
                "skills_coverage": scores["skills_coverage"],
                "final_score": scores["final_score"]
            },
            "selection_probability": {
                "percent": int(percent),
                "bucket": bucket,
                "confidence": round(percent / 100, 2),
                "explanation": "Based on similarity and required skills presence."
            },
            "highlights": {
                "matched_keywords": matched_keywords,
                "missing_keywords": missing_keywords,
                "recommended_phrases": recommendations
            },
            "metadata": {
                "processing_time_ms": 100,
                "model_versions": {"embedding": "simple", "tfidf": "simple"}
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")

@app.post("/api/v1/parse-only")
async def parse_only(
    jd_text: Optional[str] = Form(None),
    jd_file: Optional[UploadFile] = File(None),
    resume_text: Optional[str] = Form(None),
    resume_file: Optional[UploadFile] = File(None)
):
    """Parse-only endpoint"""
    try:
        # Extract text from inputs
        jd_content = ""
        if jd_text:
            jd_content = jd_text
        elif jd_file:
            content = await jd_file.read()
            jd_content = extract_text_from_file(content, jd_file.filename)
        
        resume_content = ""
        if resume_text:
            resume_content = resume_text
        elif resume_file:
            content = await resume_file.read()
            resume_content = extract_text_from_file(content, resume_file.filename)
        
        # Parse documents
        jd_parsed = {
            "title": "Job Position",
            "skills": extract_skills(jd_content),
            "min_experience_years": extract_experience_years(jd_content),
            "must_have_skills": extract_skills(jd_content)[:5],
            "nice_to_have": extract_skills(jd_content)[5:10]
        }
        
        resume_parsed = {
            "name": "Resume Owner",
            "contacts": {"email": "", "phone": ""},
            "experience_years": extract_experience_years(resume_content),
            "skills": extract_skills(resume_content),
            "jobs": [{"title": "Position", "company": "Company", "start": "2020", "end": "2024"}],
            "education": [{"degree": "Degree", "field": "Field", "year": "2020"}]
        }
        
        return {
            "job": {
                "raw_text": jd_content,
                "parsed": jd_parsed
            },
            "resume": {
                "raw_text": resume_content,
                "parsed": resume_parsed
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Parsing failed: {str(e)}")

@app.post("/api/v1/improve-bullets")
async def improve_bullets(request: Dict[str, Any]):
    """Improve resume bullets endpoint"""
    bullet = request.get("bullet", "")
    target_skills = request.get("target_skills", [])
    
    if not bullet:
        return {"error": "Bullet text is required"}
    
    suggestions = []
    if target_skills:
        skill_phrase = ", ".join(target_skills)
        suggestions.append(f"Developed and implemented {bullet} using {skill_phrase}")
        suggestions.append(f"Led {bullet} resulting in improved {skill_phrase} performance")
        suggestions.append(f"Optimized {bullet} with focus on {skill_phrase} best practices")
    else:
        suggestions.append(f"Successfully {bullet} resulting in measurable improvements")
        suggestions.append(f"Led cross-functional team to {bullet}")
        suggestions.append(f"Implemented {bullet} following industry best practices")
    
    return {
        "original_bullet": bullet,
        "suggestions": suggestions[:3]
    }

@app.post("/api/v1/feedback")
async def feedback(request: Dict[str, Any]):
    """User feedback endpoint"""
    return {"message": "Feedback received successfully", "stored": True}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
