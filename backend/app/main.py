from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn
import os
from typing import Optional, Dict, Any
import json

from .api.analyze import analyze_endpoint
from .api.parse_only import parse_only_endpoint
from .api.improve_bullets import improve_bullets_endpoint
from .api.feedback import feedback_endpoint
from .api.health import health_endpoint
from .services.file_handler import FileHandler
from .services.parser import DocumentParser
from .services.scorer import ATSScorer
from .services.report_generator import ReportGenerator

# Initialize FastAPI app
app = FastAPI(
    title="ATS-Score API",
    description="Free ATS scoring service for resume and job description matching",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
file_handler = FileHandler()
parser = DocumentParser()
scorer = ATSScorer()
report_generator = ReportGenerator()

# Load skills taxonomy
with open("app/data/skills_taxonomy.json", "r") as f:
    skills_taxonomy = json.load(f)

@app.get("/api/v1/health")
async def health():
    """Health check endpoint"""
    return health_endpoint()

@app.post("/api/v1/analyze")
async def analyze(
    jd_text: Optional[str] = Form(None),
    jd_file: Optional[UploadFile] = File(None),
    resume_text: Optional[str] = Form(None),
    resume_file: Optional[UploadFile] = File(None),
    options: Optional[str] = Form('{"store": false, "language": "en"}')
):
    """Main analysis endpoint"""
    return await analyze_endpoint(
        jd_text, jd_file, resume_text, resume_file, options,
        file_handler, parser, scorer, skills_taxonomy
    )

@app.post("/api/v1/parse-only")
async def parse_only(
    jd_text: Optional[str] = Form(None),
    jd_file: Optional[UploadFile] = File(None),
    resume_text: Optional[str] = Form(None),
    resume_file: Optional[UploadFile] = File(None)
):
    """Parse-only endpoint"""
    return await parse_only_endpoint(
        jd_text, jd_file, resume_text, resume_file,
        file_handler, parser
    )

@app.post("/api/v1/improve-bullets")
async def improve_bullets(request: Dict[str, Any]):
    """Improve resume bullets endpoint"""
    return improve_bullets_endpoint(request)

@app.post("/api/v1/feedback")
async def feedback(request: Dict[str, Any]):
    """User feedback endpoint"""
    return feedback_endpoint(request)

@app.post("/api/v1/download-report")
async def download_report(request: Dict[str, Any]):
    """Download PDF report endpoint"""
    return await report_generator.generate_pdf_report(request)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
