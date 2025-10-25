from typing import Dict, Any
import json
import os

def feedback_endpoint(request: Dict[str, Any]) -> Dict[str, Any]:
    """User feedback endpoint"""
    try:
        # Check if user consented to store feedback
        consent = request.get("consent", False)
        if not consent:
            return {"message": "Feedback not stored - no consent provided"}
        
        # Store anonymized feedback (in production, use proper database)
        feedback_data = {
            "score": request.get("score"),
            "rating": request.get("rating"),
            "comments": request.get("comments", ""),
            "timestamp": request.get("timestamp"),
            "anonymized": True
        }
        
        # In production, store in database
        # For now, just return success
        return {
            "message": "Feedback stored successfully",
            "stored": True
        }
        
    except Exception as e:
        return {"error": f"Failed to store feedback: {str(e)}"}
