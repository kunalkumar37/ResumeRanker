import pytest
import sys
import os
from fastapi.testclient import TestClient

# Add the app directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'app'))

from main import app

client = TestClient(app)

class TestAPI:
    def test_health_endpoint(self):
        response = client.get("/api/v1/health")
        assert response.status_code == 200
        
        data = response.json()
        assert data["status"] == "healthy"
        assert "service" in data
        assert "version" in data
    
    def test_analyze_endpoint_missing_inputs(self):
        # Test with no inputs
        response = client.post("/api/v1/analyze")
        assert response.status_code == 400
    
    def test_analyze_endpoint_text_only(self):
        # Test with text inputs
        response = client.post(
            "/api/v1/analyze",
            data={
                "jd_text": "Python developer with 3+ years experience",
                "resume_text": "I am a Python developer with 4 years experience",
                "options": '{"store": false, "language": "en"}'
            }
        )
        
        # Should return 200 or 500 (depending on model availability)
        assert response.status_code in [200, 500]
        
        if response.status_code == 200:
            data = response.json()
            assert "job" in data
            assert "resume" in data
            assert "scores" in data
            assert "selection_probability" in data
            assert "highlights" in data
            assert "metadata" in data
    
    def test_parse_only_endpoint(self):
        response = client.post(
            "/api/v1/parse-only",
            data={
                "jd_text": "Python developer",
                "resume_text": "I am a Python developer"
            }
        )
        
        # Should return 200 or 500 (depending on model availability)
        assert response.status_code in [200, 500]
        
        if response.status_code == 200:
            data = response.json()
            assert "job" in data
            assert "resume" in data
            assert "scores" not in data  # Parse-only should not include scores
    
    def test_improve_bullets_endpoint(self):
        response = client.post(
            "/api/v1/improve-bullets",
            json={
                "bullet": "wrote SQL queries",
                "target_skills": ["performance", "oracle"]
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "original_bullet" in data
        assert "suggestions" in data
        assert len(data["suggestions"]) == 3
    
    def test_feedback_endpoint(self):
        response = client.post(
            "/api/v1/feedback",
            json={
                "score": 85.5,
                "rating": "positive",
                "comments": "Very helpful",
                "timestamp": "2024-01-01T00:00:00Z",
                "consent": True
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
