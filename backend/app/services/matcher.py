# Expanded Industry Standard Roles & Skills Database
JOB_ROLES_DB = {
    "full stack developer": {
        "required": [
            "html", "css", "javascript", "typescript", "react", "next.js", 
            "node.js", "express", "python", "fastapi", "mongodb", "postgresql", 
            "git", "docker", "rest api", "tailwind css"
        ],
        "categories": {
            "Frontend": ["html", "css", "javascript", "typescript", "react", "next.js", "tailwind css"],
            "Backend": ["node.js", "express", "python", "fastapi", "rest api"],
            "Database": ["mongodb", "postgresql"],
            "DevOps & Tools": ["git", "docker"]
        }
    },
    "ml engineer": {
        "required": [
            "python", "numpy", "pandas", "scikit-learn", "tensorflow", "pytorch", 
            "git", "docker", "sql", "fastapi", "data cleaning", "statistics", 
            "mlops", "aws", "linux"
        ],
        "categories": {
            "Core Programming & Data": ["python", "numpy", "pandas", "sql", "statistics"],
            "Machine Learning Frameworks": ["scikit-learn", "tensorflow", "pytorch"],
            "Deployment & APIs": ["fastapi", "docker", "aws"],
            "Engineering Practices": ["git", "linux", "mlops"]
        }
    },
    "android developer": {
        "required": [
            "kotlin", "java", "android studio", "jetpack compose", "retrofit", 
            "room database", "git", "firebase", "mvvm architecture", "rest api"
        ],
        "categories": {
            "Languages & Core": ["kotlin", "java"],
            "UI & Frameworks": ["android studio", "jetpack compose"],
            "Data & Networking": ["retrofit", "room database", "firebase", "rest api"],
            "Architecture": ["git", "mvvm architecture"]
        }
    }
}

def calculate_skill_gap(user_skills, target_role):
    role_key = target_role.lower().strip()
    
    # Simple semantic match if they type variations
    matched_role = None
    for role in JOB_ROLES_DB.keys():
        if role in role_key or role_key in role:
            matched_role = role
            break
            
    if not matched_role:
        return {
            "error": f"Role '{target_role}' will be analyzed dynamically by AI.",
            "current_skills": user_skills,
            "missing_skills": [f"Core technologies for {target_role}"]
        }
        
    role_data = JOB_ROLES_DB[matched_role]
    required_skills = role_data["required"]
    categories = role_data["categories"]
    
    # Normalize user skills
    user_skills_set = set([s.lower().strip() for s in user_skills])
    
    # Calculate Gaps
    matching_skills = list(user_skills_set.intersection(set(required_skills)))
    missing_skills = list(set(required_skills).difference(user_skills_set))
    
    # Calculate visual metrics for the student
    match_percentage = round((len(matching_skills) / len(required_skills)) * 100) if required_skills else 0
    
    # Categorize missing skills so the frontend can build charts
    category_breakdown = {}
    for cat_name, cat_skills in categories.items():
        cat_user_has = [s for s in cat_skills if s in user_skills_set]
        category_breakdown[cat_name] = {
            "total": len(cat_skills),
            "matched": len(cat_user_has),
            "missing": [s for s in cat_skills if s not in user_skills_set]
        }
        
    return {
        "target_role": matched_role.title(),
        "match_percentage": match_percentage,
        "matching_skills": matching_skills,
        "missing_skills": missing_skills,
        "category_breakdown": category_breakdown
    }