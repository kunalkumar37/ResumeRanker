from typing import Optional, Dict, Any
from fastapi import UploadFile, HTTPException

async def parse_only_endpoint(
    jd_text: Optional[str],
    jd_file: Optional[UploadFile],
    resume_text: Optional[str],
    resume_file: Optional[UploadFile],
    file_handler,
    parser
) -> Dict[str, Any]:
    """Parse-only endpoint"""
    try:
        # Extract text from inputs
        jd_content = ""
        if jd_text:
            jd_content = jd_text
        elif jd_file:
            jd_content = await file_handler.extract_text(jd_file)
        
        resume_content = ""
        if resume_text:
            resume_content = resume_text
        elif resume_file:
            resume_content = await file_handler.extract_text(resume_file)
        
        # Parse documents
        jd_parsed = parser.parse_job_description(jd_content)
        resume_parsed = parser.parse_resume(resume_content)
        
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
