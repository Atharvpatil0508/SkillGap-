# pyrefly: ignore [missing-import]
import os
import json
import time
from dotenv import load_dotenv
import google.genai as genai
from google.genai import types
import groq  # NEW: Import Groq for the lightning-fast free fallback
from app.services.matcher import JOB_ROLES_DB

load_dotenv()
gemini_api_key = os.getenv("GEMINI_API_KEY")
groq_api_key = os.getenv("GROQ_API_KEY")

if not gemini_api_key:
    gemini_api_key = "AIzaSyCFso1P7CqdP7mQH8kLixOeMq7G22KHj0Y"

gemini_client = genai.Client(api_key=gemini_api_key)

def generate_roadmap(role, user_skills, pace="accelerated", is_returning=False, previous_score=0, mastered_skills=None):
    if mastered_skills is None:
        mastered_skills = []
        
    memory_context = ""
    if is_returning:
        mastery_text = f"Amazing! They have successfully mastered these skills since their last scan: {', '.join(mastered_skills)}." if mastered_skills else "They have not acquired the previously assigned skills yet. Encourage them to keep pushing."
        
        memory_context = f"""
        [MEMORY CONTEXT: This student is returning to you! Their previous match score was {previous_score}%. 
        {mastery_text}
        If they mastered new skills, CONGRATULATE them in the project_idea text, strictly remove those skills from the missing gap list, boost their match_score, and elevate the difficulty of their new Phase 2 milestones!]
        """
    
    prompt = f"""
    You are an expert Industry Tech Recruiter and Senior Engineering Mentor.
    Analyze this candidate's profile for the target role and generate a deeply detailed, highly technical action plan.
    {memory_context}
    
    TARGET ROLE: {role}
    CANDIDATE CURRENT SKILLS: {', '.join(user_skills)}
    REQUESTED LEARNING PACE: {pace.title()}
    
    INSTRUCTIONS FOR DEEP DETAILING:
    1. GAP ANALYSIS: Group required industry skills into 3-4 professional categories.
       - NEVER use generic terms like 'Backend' or 'Databases'. Use highly specific terms like 'AWS EC2 & S3', 'Kubernetes Clusters', 'PostgreSQL Connection Pooling', 'Microsoft Active Directory'.
       - List explicitly missing domain-specific skills based on current industry demands.

    2. REAL-WORLD PROJECT & CERTIFICATIONS (project_idea): Write a highly descriptive, comprehensive paragraph detailing a specific, industry-applicable project that solves a genuine business problem.
       - Explicitly state the exact technologies for frontend, backend, database, and deployment.
       - CRITICAL: In this paragraph, strongly recommend 1 or 2 specific, highly respected INDUSTRY CERTIFICATIONS the candidate should pursue to land this job (e.g., AWS Certified Solutions Architect, CompTIA Security+, CKA).

    3. DYNAMIC MILESTONE ROADMAP (weeks): Based on the explicitly missing skills, calculate a REALISTIC number of weeks required to master these gaps. 
       - If they only have minor gaps, the roadmap should be short (e.g., 2 to 4 weeks).
       - If they have major gaps, expand the roadmap (e.g., 6 to 12 weeks).
       - Generate exactly ONE milestone per week.
       - Under 'tasks', give hyper-granular, advanced instructions. Do NOT say 'Learn Docker'. Say 'Containerize the Node.js application using Docker multi-stage builds and configure networking via docker-compose.'

    Return ONLY a valid JSON object matching this exact schema:
    {{
        "role_target": "Cleaned up Role Name (e.g., Senior DevOps Engineer)",
        "match_score": 45,
        "detailed_gap": {{
            "Cloud Infrastructure & Virtualization": {{
                "total": 3,
                "matched": 0,
                "missing": ["AWS EC2/S3", "Terraform Infrastructure as Code", "Kubernetes Orchestration"]
            }}
        }},
        "learning_roadmap": {{
            "weeks": [
                {{
                    "week": 1,
                    "topic": "Container Orchestration & Microservices",
                    "tasks": [
                        "Specific, hyper-granular technical task 1.",
                        "Specific, hyper-granular technical task 2."
                    ]
                }}
            ],
            "project_idea": "A real-world infrastructure project description... Recommended Certifications: AWS Certified DevOps Engineer - Professional."
        }}
    }}
    """
    
    # ---------------------------------------------------------
    # ROUTER PHASE 1: Try Gemini
    # ---------------------------------------------------------
    max_gemini_retries = 3
    delay = 3  
    
    for attempt in range(max_gemini_retries):
        try:
            print(f"🤖 Routing request to Gemini (Attempt {attempt + 1}/{max_gemini_retries})...")
            response = gemini_client.models.generate_content(
                model="gemini-2.5-flash", # FIXED: Reverted to the valid 2.5 model
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json"
                )
            )
            
            if not response.text:
                raise ValueError("Gemini returned no content")

            text = response.text.strip()
            
            # Bulletproof JSON Stripping Logic
            if text.startswith("```"):
                lines = text.split("\n")
                if len(lines) > 0 and (lines[0].startswith("```json") or lines[0].startswith("```")):
                    lines = lines[1:]
                if len(lines) > 0 and lines[-1].startswith("```"):
                    lines = lines[:-1]
                text = "\n".join(lines).strip()
                
            return json.loads(text)
        
        except Exception as e:
            error_str = str(e).upper()
            print(f"⚠️ Gemini attempt failed: {error_str}")
            
            if any(x in error_str for x in ["503", "UNAVAILABLE", "429", "RESOURCE_EXHAUSTED", "LIMIT"]):
                if attempt < max_gemini_retries - 1:
                    print(f"⏳ Gemini rate limit hit. Cooling down for {delay} seconds...")
                    time.sleep(delay)
                    delay *= 2
                    continue
            
            print("⏭️ Gemini exhausted. Immediately routing to Groq...")
            break

    # ---------------------------------------------------------
    # ROUTER PHASE 2: Fallback to Groq (Lightning Fast & Free)
    # ---------------------------------------------------------
    if groq_api_key:
        print("🔄 Activating Groq fallback engine...")
        try:
            groq_client = groq.Groq(api_key=groq_api_key)
            completion = groq_client.chat.completions.create(
                model="llama-3.3-70b-versatile", # FIXED: Upgraded to Groq's active flagship model
                messages=[
                    {"role": "system", "content": "You are an expert technical recruiter. Output ONLY raw, valid JSON matching the exact requested schema. No markdown formatting, no conversational text."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=2000,
                response_format={"type": "json_object"}
            )
            
            groq_text = completion.choices[0].message.content.strip()
            return json.loads(groq_text)
            
        except Exception as groq_e:
            print(f"❌ Groq Fallback also failed: {str(groq_e).upper()}")
    else:
        print("⚠️ No Groq key found in .env. Skipping Groq fallback.")

    # ---------------------------------------------------------
    # ROUTER PHASE 3: Highly Detailed Local Fallback
    # ---------------------------------------------------------
    print("🛡️ All AI Models exhausted. Booting Local Fallback Engine...")
    return generate_local_fallback(role, user_skills, pace)

def generate_local_fallback(role, user_skills, pace):
    role_key = role.lower().strip()
    role_target = role.title()
    matched_role = None
    
    for r in JOB_ROLES_DB.keys():
        if r in role_key or role_key in r:
            matched_role = r
            break
            
    if not matched_role:
        match_score = 35
        detailed_gap = {
            "Core Technologies & OS": {
                "total": 4, "matched": 1, "missing": [f"Advanced {role_target} Libraries", "Linux Systems Administration", "TCP/IP Networking Basics"]
            },
            "Engineering & Security": {
                "total": 3, "matched": 0, "missing": ["Identity & Access Management (AD/IAM)", "Automation Scripting (Bash/Python)", "Cloud Architectures (AWS/Azure)"]
            }
        }
        
        milestone_count = 8 if pace == "deep-dive" else 4
        fallback_topics = [
            "Architecture & Fundamentals", "Core Implementation", "Scripting & Automation", 
            "Database/State Management", "Security & Auditing", "Networking & Optimization", 
            "Containerization (Docker)", "Production Deployment & CI/CD"
        ]
        
        weeks = []
        for i in range(min(milestone_count, len(fallback_topics))):
            weeks.append({
                "week": i + 1,
                "topic": fallback_topics[i],
                "tasks": [
                    f"Research industry standards related to {fallback_topics[i]}.",
                    f"Implement clean-code principles and high-availability patterns for {role_target}.",
                    "Integrate these concepts into a local sandbox environment."
                ]
            })
            
        project_idea = f"Design and implement a production-ready infrastructure for a {role_target} showcase. Focus on performance tuning, system security, and automated cloud workflows. Recommended Certification: AWS Certified Solutions Architect or CompTIA Security+."
    else:
        role_data = JOB_ROLES_DB[matched_role]
        required_skills = role_data["required"]
        categories = role_data["categories"]
        
        user_skills_set = set([s.lower().strip() for s in user_skills])
        matching_skills = list(user_skills_set.intersection(set(required_skills)))
        
        match_score = round((len(matching_skills) / len(required_skills)) * 100) if required_skills else 40
        
        detailed_gap = {}
        for cat_name, cat_skills in categories.items():
            cat_user_has = [s for s in cat_skills if s in user_skills_set]
            detailed_gap[cat_name] = {
                "total": len(cat_skills),
                "matched": len(cat_user_has),
                "missing": [s for s in cat_skills if s not in user_skills_set]
            }
            
        missing_by_cat = []
        for cat_name, cat_data in detailed_gap.items():
            if cat_data["missing"]:
                missing_by_cat.append((cat_name, cat_data["missing"]))
                
        weeks = []
        
        if not missing_by_cat:
            weeks = [
                {"week": 1, "topic": "System Optimization", "tasks": ["Perform deep memory profiling.", "Set up connection pooling.", "Configure CI/CD pipelines for production."]}
            ]
            project_idea = f"An advanced architectural showcase for a senior {role_target}. Recommended Certification: Specific Advanced Level Certification for this stack."
        else:
            weeks_per_category = 2 if pace == "deep-dive" else 1
            week_num = 1
            for cat_name, skills in missing_by_cat:
                for _ in range(weeks_per_category):
                    skills_list = ", ".join([s.title() for s in skills[:3]])
                    
                    dynamic_tasks = []
                    if "Frontend" in cat_name or "UI" in cat_name:
                        dynamic_tasks = [
                            f"Initialize a modern project scaffold implementing {skills_list}.",
                            "Configure state management architecture and client-side routing protocols.",
                            "Establish component lifecycle optimization and responsive rendering metrics."
                        ]
                    elif "Backend" in cat_name or "API" in cat_name:
                        dynamic_tasks = [
                            f"Construct a secure RESTful API gateway integrating {skills_list}.",
                            "Implement JWT authentication middleware and role-based access control.",
                            "Design scalable controller logic handling complex data serialization."
                        ]
                    elif "Database" in cat_name or "Data" in cat_name:
                        dynamic_tasks = [
                            f"Design normalized relational schemas or scalable document structures using {skills_list}.",
                            "Write optimized query aggregation pipelines and implement connection pooling.",
                            "Execute automated database migrations and handle stateful persistence."
                        ]
                    else:
                        dynamic_tasks = [
                            f"Integrate {skills_list} into a continuous deployment pipeline.",
                            "Establish environment isolation, variable management, and staging clusters.",
                            "Configure automated container orchestration and health-check monitoring."
                        ]

                    weeks.append({
                        "week": week_num,
                        "topic": f"Mastering {cat_name}: {skills_list}",
                        "tasks": dynamic_tasks
                    })
                    week_num += 1
                    
            project_idea = f"Build a comprehensive real-world application integrating {', '.join([s.title() for _, sks in missing_by_cat for s in sks][:4])}. Focus on scalable architecture. Recommended Certification: Look into passing the official developer/administrator exam for your primary technology stack."

    return {
        "role_target": role_target,
        "match_score": match_score,
        "detailed_gap": detailed_gap,
        "learning_roadmap": {
            "weeks": weeks,
            "project_idea": project_idea
        }
    }