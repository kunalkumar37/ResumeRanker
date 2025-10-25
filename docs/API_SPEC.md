# ATS-Score API Specification

## Base URL
```
/api/v1
```

## Endpoints

### POST /analyze
Main analysis endpoint that accepts job description and resume, returns structured analysis.

**Request (multipart/form-data):**
- `jd_text` (string, optional) - Job description text
- `jd_file` (file, optional) - Job description file (PDF/DOCX/TXT)
- `resume_text` (string, optional) - Resume text
- `resume_file` (file, optional) - Resume file (PDF/DOCX/TXT)
- `options` (json, optional) - `{"store": false, "language": "en"}`

**Response:**
```json
{
  "job": {
    "raw_text": "...",
    "parsed": {
      "title": "Senior Backend Developer",
      "skills": ["python","django","rest","sql"],
      "min_experience_years": 3,
      "must_have_skills": ["python","sql"],
      "nice_to_have": ["aws","docker"]
    }
  },
  "resume": {
    "raw_text": "...",
    "parsed": {
      "name": "Kunal Kumar",
      "contacts": {"email":"...","phone":"..."},
      "experience_years": 4,
      "skills": ["python","sql","oracle"],
      "jobs": [{"title":"Backend Dev", "company":"X", "start":"2019-06", "end":"2021-12"}],
      "education": [{"degree":"B.Tech","field":"CS","year":"2023"}]
    }
  },
  "scores": {
    "tfidf_similarity": 0.72,
    "semantic_similarity": 0.81,
    "must_have_match_score": 0.75,
    "experience_match_score": 1.0,
    "final_score": 83.2
  },
  "selection_probability": {
    "percent": 62,
    "bucket": "Medium",
    "confidence": 0.62,
    "explanation": "Based on similarity and required skills presence."
  },
  "highlights": {
    "matched_keywords": ["python","sql","rest"],
    "missing_keywords": ["aws","docker"],
    "recommended_phrases": [
      "Add 'AWS' to skills if you have experience with AWS services (EC2, S3).",
      "Add 'Docker' and a bullet about containerizing apps."
    ]
  },
  "metadata": {
    "processing_time_ms": 420,
    "model_versions": {"embedding":"all-MiniLM-L6-v2","tfidf":"sklearn-1.2"}
  }
}
```

### POST /parse-only
Parse uploaded files without scoring.

**Request:** Same as /analyze
**Response:** Only parsed job and resume data (no scores)

### POST /improve-bullets
Generate improved resume bullet suggestions.

**Request:**
```json
{
  "bullet": "wrote SQL queries",
  "target_skills": ["performance","oracle"]
}
```

**Response:**
```json
{
  "original_bullet": "wrote SQL queries",
  "suggestions": [
    "Developed and implemented wrote SQL queries using performance, oracle",
    "Led wrote SQL queries resulting in improved performance, oracle performance",
    "Optimized wrote SQL queries with focus on performance, oracle best practices"
  ]
}
```

### POST /feedback
Submit user feedback (opt-in).

**Request:**
```json
{
  "score": 83.2,
  "rating": "positive",
  "comments": "Very helpful analysis",
  "timestamp": "2024-01-01T00:00:00Z",
  "consent": true
}
```

### GET /health
Health check endpoint.

**Response:**
```json
{
  "status": "healthy",
  "service": "ATS-Score API",
  "version": "1.0.0"
}
```

## Error Responses

All endpoints return appropriate HTTP status codes:
- 400: Bad Request (missing required fields)
- 500: Internal Server Error (processing failed)

Error response format:
```json
{
  "detail": "Error message"
}
```

## Rate Limits

- 30 requests per minute per IP address
- File size limit: 10MB per upload
- Supported formats: PDF, DOCX, TXT
