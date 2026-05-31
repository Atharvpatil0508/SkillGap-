from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from app.services.resume_parser import extract_text_from_pdf
from app.services.skill_extractor import extract_skills
from app.services.github_analyzer import get_github_stats
from app.services.ai_recommender import generate_roadmap
import shutil
import os

app = FastAPI(title="SkillGapAI - Universal Student Analyzer")

# Configure CORS Middleware so your Next.js frontend (port 3000) 
# can securely make HTTP requests to this FastAPI backend (port 8000)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Permits active connection requests from local development clients
    allow_credentials=True,
    allow_methods=["*"],  # Explicitly allows all REST verbs (POST, GET, OPTIONS, etc.)
    allow_headers=["*"],  # Accepts all structural header configurations
)

@app.get("/")
async def root():
    """
    Health check route to verify that the core uvicorn server process is running.
    """
    return {
        "status": "online",
        "message": "SkillGapAI API engine is active. Navigate to /docs to evaluate payloads."
    }

@app.post("/analyze-full-profile")
async def analyze_full_profile(
    file: UploadFile = File(...), 
    github_username: str = Form(...),
    target_role: str = Form(...)
):
    """
    Main Orchestration Endpoint:
    1. Temporarily streams and writes the student's uploaded PDF resume to disk.
    2. Runs structural extraction routines over the PDF text layers and GitHub public repos.
    3. Normalizes and combines the unique tech stack skills extracted.
    4. Passes the skills and target domain directly to Gemini for semantic validation.
    5. Safely unlinks temporary workspace file buffers.
    """
    temp_path = f"temp_{file.filename}"
    with open(temp_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    try:
        # 1. Multi-Channel Profile Data Extraction
        raw_text = extract_text_from_pdf(temp_path)
        resume_skills = extract_skills(raw_text)
        github_skills = get_github_stats(github_username)
        
        # 2. Universal Lowercase Normalization and Deduplication
        total_skills = list(set([s.lower().strip() for s in (resume_skills + github_skills)]))
        
        # 3. Direct Semantic AI Analysis Orchestration
        # Gemini compares these raw skills against live industry requirements for the role,
        # computing percentages, categorizations, and an advanced gap roadmap.
        ai_payload = generate_roadmap(target_role, total_skills)
        
        # 4. Return the fully resolved, uniform JSON dashboard data object
        return {
            "status": "success",
            "role_target": ai_payload.get("role_target", target_role),
            "match_score": ai_payload.get("match_score", 0),
            "user_profile": {
                "detected_skills": total_skills,
                "github_username": github_username
            },
            "detailed_gap": ai_payload.get("detailed_gap", {}),
            "learning_roadmap": ai_payload.get("learning_roadmap", {})
        }
    
    except Exception as e:
        return {
            "status": "error", 
            "message": f"Pipeline orchestration suspended via internal process crash: {str(e)}"
        }
    
    finally:
        # Garbage Collection: Keep local workspace files clean 
        if os.path.exists(temp_path):
            os.remove(temp_path)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)