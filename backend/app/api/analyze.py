import json
import time
from typing import Optional, Dict, Any
from fastapi import UploadFile, HTTPException

async def analyze_endpoint(
    jd_text: Optional[str],
    jd_file: Optional[UploadFile],
    resume_text: Optional[str],
    resume_file: Optional[UploadFile],
    options: Optional[str],
    file_handler,
    parser,
    scorer,
    skills_taxonomy: Dict[str, Any]
) -> Dict[str, Any]:
    """Main analysis endpoint"""
    start_time = time.time()
    
    try:
        # Parse options
        options_dict = json.loads(options) if options else {"store": False, "language": "en"}
        
        # Validate input
        if not jd_text and not jd_file:
            raise HTTPException(status_code=400, detail="Either jd_text or jd_file is required")
        if not resume_text and not resume_file:
            raise HTTPException(status_code=400, detail="Either resume_text or resume_file is required")
        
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
        
        # Calculate scores
        scores = scorer.calculate_scores(jd_parsed, resume_parsed, skills_taxonomy)
        
        # Generate highlights and recommendations
        highlights = scorer.generate_highlights(jd_parsed, resume_parsed, skills_taxonomy)
        
        # Calculate selection probability
        selection_prob = scorer.calculate_selection_probability(scores["final_score"])
        
        processing_time = int((time.time() - start_time) * 1000)
        
        return {
            "job": {
                "raw_text": jd_content,
                "parsed": jd_parsed
            },
            "resume": {
                "raw_text": resume_content,
                "parsed": resume_parsed
            },
            "scores": scores,
            "selection_probability": selection_prob,
            "highlights": highlights,
            "metadata": {
                "processing_time_ms": processing_time,
                "model_versions": {
                    "embedding": "all-MiniLM-L6-v2",
                    "tfidf": "sklearn-1.2"
                }
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")
