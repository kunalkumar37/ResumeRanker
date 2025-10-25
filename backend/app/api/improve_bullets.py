from typing import Dict, Any, List

def improve_bullets_endpoint(request: Dict[str, Any]) -> Dict[str, Any]:
    """Improve resume bullets endpoint"""
    bullet = request.get("bullet", "")
    target_skills = request.get("target_skills", [])
    
    if not bullet:
        return {"error": "Bullet text is required"}
    
    # Generate 3 improved bullet suggestions
    suggestions = generate_bullet_suggestions(bullet, target_skills)
    
    return {
        "original_bullet": bullet,
        "suggestions": suggestions
    }

def generate_bullet_suggestions(bullet: str, target_skills: List[str]) -> List[str]:
    """Generate improved bullet point suggestions"""
    suggestions = []
    
    # Basic template-based improvements
    if target_skills:
        skill_phrase = ", ".join(target_skills)
        suggestions.append(f"Developed and implemented {bullet} using {skill_phrase}")
        suggestions.append(f"Led {bullet} resulting in improved {skill_phrase} performance")
        suggestions.append(f"Optimized {bullet} with focus on {skill_phrase} best practices")
    else:
        suggestions.append(f"Successfully {bullet} resulting in measurable improvements")
        suggestions.append(f"Led cross-functional team to {bullet}")
        suggestions.append(f"Implemented {bullet} following industry best practices")
    
    return suggestions[:3]
