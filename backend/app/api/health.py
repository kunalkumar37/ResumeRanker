from typing import Dict, Any

def health_endpoint() -> Dict[str, Any]:
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "ATS-Score API",
        "version": "1.0.0"
    }
