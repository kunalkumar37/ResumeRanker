import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sentence_transformers import SentenceTransformer
from typing import Dict, Any, List, Tuple
import re
from rapidfuzz import fuzz

class ATSScorer:
    """Calculate ATS scores using TF-IDF and semantic similarity"""
    
    def __init__(self):
        # Initialize TF-IDF vectorizer
        self.tfidf_vectorizer = TfidfVectorizer(
            stop_words='english',
            ngram_range=(1, 2),
            max_features=5000
        )
        
        # Initialize sentence transformer model
        try:
            self.sentence_model = SentenceTransformer('all-MiniLM-L6-v2')
        except:
            self.sentence_model = None
    
    def calculate_scores(self, jd_parsed: Dict[str, Any], resume_parsed: Dict[str, Any], skills_taxonomy: List[str]) -> Dict[str, float]:
        """Calculate all ATS scores"""
        # Extract text for scoring
        jd_text = self._extract_text_for_scoring(jd_parsed)
        resume_text = self._extract_text_for_scoring(resume_parsed)
        
        # TF-IDF similarity
        tfidf_similarity = self._calculate_tfidf_similarity(jd_text, resume_text)
        
        # Semantic similarity
        semantic_similarity = self._calculate_semantic_similarity(jd_text, resume_text)
        
        # Must-have skills match
        must_have_match = self._calculate_must_have_match(jd_parsed, resume_parsed, skills_taxonomy)
        
        # Experience match
        experience_match = self._calculate_experience_match(jd_parsed, resume_parsed)
        
        # Skills coverage
        skills_coverage = self._calculate_skills_coverage(jd_parsed, resume_parsed, skills_taxonomy)
        
        # Calculate final score
        final_score = self._calculate_final_score(
            tfidf_similarity, semantic_similarity, must_have_match, 
            experience_match, skills_coverage
        )
        
        return {
            "tfidf_similarity": round(tfidf_similarity, 3),
            "semantic_similarity": round(semantic_similarity, 3),
            "must_have_match_score": round(must_have_match, 3),
            "experience_match_score": round(experience_match, 3),
            "skills_coverage": round(skills_coverage, 3),
            "final_score": round(final_score, 1)
        }
    
    def _extract_text_for_scoring(self, parsed: Dict[str, Any]) -> str:
        """Extract relevant text for scoring"""
        text_parts = []
        
        # Add skills
        if 'skills' in parsed:
            text_parts.extend(parsed['skills'])
        
        # Add title
        if 'title' in parsed and parsed['title']:
            text_parts.append(parsed['title'])
        
        # Add must-have skills for JD
        if 'must_have_skills' in parsed:
            text_parts.extend(parsed['must_have_skills'])
        
        # Add nice-to-have skills for JD
        if 'nice_to_have' in parsed:
            text_parts.extend(parsed['nice_to_have'])
        
        # Add job titles from resume
        if 'jobs' in parsed:
            for job in parsed['jobs']:
                if 'title' in job:
                    text_parts.append(job['title'])
        
        return ' '.join(text_parts)
    
    def _calculate_tfidf_similarity(self, jd_text: str, resume_text: str) -> float:
        """Calculate TF-IDF cosine similarity"""
        try:
            # Combine texts for fitting
            combined_texts = [jd_text, resume_text]
            
            # Fit and transform
            tfidf_matrix = self.tfidf_vectorizer.fit_transform(combined_texts)
            
            # Calculate cosine similarity
            similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
            
            return float(similarity)
        except:
            return 0.0
    
    def _calculate_semantic_similarity(self, jd_text: str, resume_text: str) -> float:
        """Calculate semantic similarity using sentence transformers"""
        if not self.sentence_model:
            return 0.0
        
        try:
            # Chunk long texts
            jd_chunks = self._chunk_text(jd_text, max_length=512)
            resume_chunks = self._chunk_text(resume_text, max_length=512)
            
            # Get embeddings
            jd_embeddings = self.sentence_model.encode(jd_chunks)
            resume_embeddings = self.sentence_model.encode(resume_chunks)
            
            # Calculate average similarity across chunks
            similarities = []
            for jd_emb in jd_embeddings:
                for resume_emb in resume_embeddings:
                    sim = cosine_similarity([jd_emb], [resume_emb])[0][0]
                    similarities.append(sim)
            
            return float(np.mean(similarities)) if similarities else 0.0
        except:
            return 0.0
    
    def _chunk_text(self, text: str, max_length: int = 512) -> List[str]:
        """Chunk text into smaller pieces"""
        words = text.split()
        chunks = []
        
        for i in range(0, len(words), max_length):
            chunk = ' '.join(words[i:i + max_length])
            chunks.append(chunk)
        
        return chunks if chunks else [text]
    
    def _calculate_must_have_match(self, jd_parsed: Dict[str, Any], resume_parsed: Dict[str, Any], skills_taxonomy: List[str]) -> float:
        """Calculate must-have skills match score"""
        must_have_skills = jd_parsed.get('must_have_skills', [])
        resume_skills = resume_parsed.get('skills', [])
        
        if not must_have_skills:
            return 1.0  # No must-have skills means perfect match
        
        matched_skills = 0
        for required_skill in must_have_skills:
            if self._skill_match(required_skill, resume_skills, skills_taxonomy):
                matched_skills += 1
        
        return matched_skills / len(must_have_skills)
    
    def _skill_match(self, required_skill: str, resume_skills: List[str], skills_taxonomy: List[str]) -> bool:
        """Check if a required skill matches any resume skill"""
        required_skill_lower = required_skill.lower().strip()
        
        for resume_skill in resume_skills:
            resume_skill_lower = resume_skill.lower().strip()
            
            # Exact match
            if required_skill_lower == resume_skill_lower:
                return True
            
            # Fuzzy match
            if fuzz.ratio(required_skill_lower, resume_skill_lower) > 80:
                return True
            
            # Check if one is contained in the other
            if required_skill_lower in resume_skill_lower or resume_skill_lower in required_skill_lower:
                return True
        
        return False
    
    def _calculate_experience_match(self, jd_parsed: Dict[str, Any], resume_parsed: Dict[str, Any]) -> float:
        """Calculate experience match score"""
        required_years = jd_parsed.get('min_experience_years', 0)
        resume_years = resume_parsed.get('experience_years', 0)
        
        if required_years == 0:
            return 1.0  # No experience requirement
        
        if resume_years >= required_years:
            return 1.0
        else:
            return resume_years / required_years
    
    def _calculate_skills_coverage(self, jd_parsed: Dict[str, Any], resume_parsed: Dict[str, Any], skills_taxonomy: List[str]) -> float:
        """Calculate skills coverage score"""
        jd_skills = jd_parsed.get('skills', [])
        resume_skills = resume_parsed.get('skills', [])
        
        if not jd_skills:
            return 1.0  # No skills to match
        
        matched_skills = 0
        for jd_skill in jd_skills:
            if self._skill_match(jd_skill, resume_skills, skills_taxonomy):
                matched_skills += 1
        
        return matched_skills / len(jd_skills)
    
    def _calculate_final_score(self, tfidf_sim: float, semantic_sim: float, must_have: float, 
                             experience: float, skills_coverage: float) -> float:
        """Calculate final ATS score"""
        # Apply must-have penalty
        if must_have < 1.0:
            penalty = 0.7
        else:
            penalty = 1.0
        
        # Weighted combination
        final_score = (
            0.40 * semantic_sim +
            0.40 * tfidf_sim +
            0.15 * skills_coverage +
            0.05 * experience
        ) * penalty
        
        # Scale to 0-100
        return max(0, min(100, final_score * 100))
    
    def generate_highlights(self, jd_parsed: Dict[str, Any], resume_parsed: Dict[str, Any], skills_taxonomy: List[str]) -> Dict[str, Any]:
        """Generate highlights and recommendations"""
        jd_skills = jd_parsed.get('skills', [])
        resume_skills = resume_parsed.get('skills', [])
        must_have_skills = jd_parsed.get('must_have_skills', [])
        
        # Find matched and missing keywords
        matched_keywords = []
        missing_keywords = []
        
        for skill in jd_skills:
            if self._skill_match(skill, resume_skills, skills_taxonomy):
                matched_keywords.append(skill)
            else:
                missing_keywords.append(skill)
        
        # Generate recommendations
        recommendations = self._generate_recommendations(missing_keywords, must_have_skills)
        
        return {
            "matched_keywords": matched_keywords[:10],  # Limit to top 10
            "missing_keywords": missing_keywords[:10],  # Limit to top 10
            "recommended_phrases": recommendations
        }
    
    def _generate_recommendations(self, missing_keywords: List[str], must_have_skills: List[str]) -> List[str]:
        """Generate actionable recommendations"""
        recommendations = []
        
        # Prioritize must-have missing skills
        must_have_missing = [skill for skill in missing_keywords if skill in must_have_skills]
        
        for skill in must_have_missing[:3]:
            recommendations.append(f"Add '{skill}' to your skills section if you have experience with it.")
        
        # Add other missing skills
        other_missing = [skill for skill in missing_keywords if skill not in must_have_skills]
        for skill in other_missing[:2]:
            recommendations.append(f"Consider adding '{skill}' to strengthen your application.")
        
        # Fill up to 3 recommendations
        while len(recommendations) < 3:
            recommendations.append("Review the job description for additional keywords to include.")
        
        return recommendations[:3]
    
    def calculate_selection_probability(self, final_score: float) -> Dict[str, Any]:
        """Calculate selection probability from final score"""
        if final_score < 35:
            percent = final_score * 0.7
        elif final_score < 70:
            percent = 25 + (final_score - 35) * 0.75
        else:
            percent = 55 + (final_score - 70) * 0.9
        
        percent = max(0, min(100, percent))
        
        if percent < 30:
            bucket = "Low"
        elif percent < 60:
            bucket = "Medium"
        else:
            bucket = "High"
        
        return {
            "percent": int(percent),
            "bucket": bucket,
            "confidence": round(percent / 100, 2),
            "explanation": "Based on similarity and required skills presence."
        }
