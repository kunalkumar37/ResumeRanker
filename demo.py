#!/usr/bin/env python3
"""
Demo script for ATS-Score
This script demonstrates the core functionality without requiring the full web interface.
"""
import json
import sys
import os

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend', 'app'))

def demo_analysis():
    """Run a demo analysis with sample data"""
    print("🚀 ATS-Score Demo")
    print("=" * 50)
    
    # Sample job description
    jd_text = """
    Senior Backend Developer - Oracle Fusion
    Required: PL/SQL, Oracle Database, BI Publisher, VBCS. 3+ years experience. 
    Nice to have: Docker, AWS.
    """
    
    # Sample resume
    resume_text = """
    Kunal Kumar
    Email: kunal@example.com
    Phone: 123-456-7890
    
    Experience: Backend Developer at Heliware (Feb 2020 - Jul 2024)
    Skills: Python, PL/SQL, Oracle, BI Publisher, VBCS, SQL
    Education: BCA
    """
    
    print("📋 Job Description:")
    print(jd_text.strip())
    print("\n📄 Resume:")
    print(resume_text.strip())
    print("\n" + "=" * 50)
    
    try:
        # Import services
        from services.parser import DocumentParser
        from services.scorer import ATSScorer
        
        # Load skills taxonomy
        with open("backend/app/data/skills_taxonomy.json", "r") as f:
            skills_taxonomy = json.load(f)
        
        # Initialize services
        parser = DocumentParser()
        scorer = ATSScorer()
        
        print("🔍 Parsing documents...")
        
        # Parse documents
        jd_parsed = parser.parse_job_description(jd_text)
        resume_parsed = parser.parse_resume(resume_text)
        
        print("✅ Documents parsed successfully")
        print(f"   Job Title: {jd_parsed.get('title', 'Unknown')}")
        print(f"   Required Experience: {jd_parsed.get('min_experience_years', 0)} years")
        print(f"   Resume Name: {resume_parsed.get('name', 'Unknown')}")
        print(f"   Resume Experience: {resume_parsed.get('experience_years', 0)} years")
        
        print("\n🧮 Calculating scores...")
        
        # Calculate scores
        scores = scorer.calculate_scores(jd_parsed, resume_parsed, skills_taxonomy)
        
        print("✅ Scores calculated successfully")
        print(f"   TF-IDF Similarity: {scores['tfidf_similarity']:.3f}")
        print(f"   Semantic Similarity: {scores['semantic_similarity']:.3f}")
        print(f"   Skills Coverage: {scores['skills_coverage']:.3f}")
        print(f"   Experience Match: {scores['experience_match_score']:.3f}")
        print(f"   Final ATS Score: {scores['final_score']:.1f}/100")
        
        # Calculate selection probability
        selection_prob = scorer.calculate_selection_probability(scores['final_score'])
        print(f"   Selection Probability: {selection_prob['percent']}% ({selection_prob['bucket']})")
        
        # Generate highlights
        highlights = scorer.generate_highlights(jd_parsed, resume_parsed, skills_taxonomy)
        
        print("\n🎯 Analysis Results:")
        print(f"   Matched Skills: {', '.join(highlights['matched_keywords'][:5])}")
        print(f"   Missing Skills: {', '.join(highlights['missing_keywords'][:5])}")
        
        print("\n💡 Recommendations:")
        for i, rec in enumerate(highlights['recommended_phrases'][:3], 1):
            print(f"   {i}. {rec}")
        
        print("\n✅ Demo completed successfully!")
        print("\nTo run the full application:")
        print("1. Backend: cd backend && python start.py")
        print("2. Frontend: cd frontend && npm run dev")
        print("3. Open: http://localhost:3000")
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("Please install dependencies first:")
        print("cd backend && pip install -r requirements.txt")
    except Exception as e:
        print(f"❌ Demo failed: {e}")
        print("Please check the error and try again.")

if __name__ == "__main__":
    demo_analysis()
