import pytest
import sys
import os

# Add the app directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'app'))

from services.scorer import ATSScorer

class TestATSScorer:
    def setup_method(self):
        self.scorer = ATSScorer()
    
    def test_calculate_tfidf_similarity(self):
        jd_text = "Python developer with SQL experience"
        resume_text = "I am a Python developer with SQL skills"
        
        similarity = self.scorer._calculate_tfidf_similarity(jd_text, resume_text)
        
        assert 0 <= similarity <= 1
        assert similarity > 0  # Should have some similarity
    
    def test_calculate_experience_match(self):
        jd_parsed = {'min_experience_years': 3}
        resume_parsed = {'experience_years': 5}
        
        match = self.scorer._calculate_experience_match(jd_parsed, resume_parsed)
        
        assert match == 1.0  # Resume has more experience than required
    
    def test_calculate_experience_match_insufficient(self):
        jd_parsed = {'min_experience_years': 5}
        resume_parsed = {'experience_years': 3}
        
        match = self.scorer._calculate_experience_match(jd_parsed, resume_parsed)
        
        assert match == 3/5  # Proportional match
    
    def test_skill_match(self):
        required_skill = "Python"
        resume_skills = ["Python", "JavaScript", "React"]
        skills_taxonomy = ["Python", "JavaScript", "React"]
        
        match = self.scorer._skill_match(required_skill, resume_skills, skills_taxonomy)
        
        assert match == True
    
    def test_skill_match_fuzzy(self):
        required_skill = "Python Programming"
        resume_skills = ["Python"]
        skills_taxonomy = ["Python"]
        
        match = self.scorer._skill_match(required_skill, resume_skills, skills_taxonomy)
        
        assert match == True  # Should match with fuzzy matching
    
    def test_calculate_final_score(self):
        # Test with good scores
        final_score = self.scorer._calculate_final_score(
            tfidf_sim=0.8,
            semantic_sim=0.8,
            must_have=1.0,
            experience=1.0,
            skills_coverage=0.8
        )
        
        assert 0 <= final_score <= 100
        assert final_score > 50  # Should be a good score
    
    def test_calculate_selection_probability(self):
        # Test high score
        prob = self.scorer.calculate_selection_probability(85)
        assert prob['percent'] > 60
        assert prob['bucket'] == 'High'
        
        # Test low score
        prob = self.scorer.calculate_selection_probability(25)
        assert prob['percent'] < 30
        assert prob['bucket'] == 'Low'
    
    def test_generate_recommendations(self):
        missing_keywords = ["AWS", "Docker", "Kubernetes"]
        must_have_skills = ["AWS", "Docker"]
        
        recommendations = self.scorer._generate_recommendations(missing_keywords, must_have_skills)
        
        assert len(recommendations) <= 3
        assert all(isinstance(rec, str) for rec in recommendations)
        assert any("AWS" in rec for rec in recommendations)
