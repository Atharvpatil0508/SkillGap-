import spacy
from spacy.pipeline import EntityRuler

def extract_skills(text):
    nlp = spacy.load("en_core_web_md")
    
    if "entity_ruler" not in nlp.pipe_names:
        ruler = nlp.add_pipe("entity_ruler", before="ner")
    else:
        ruler = nlp.get_pipe("entity_ruler")

    # Expanded Universal Skill List
    # We use lowercase here for the patterns to match everything
    skills_database = [
        "python", "java", "javascript", "typescript", "node.js", "react", "next.js", 
        "vue", "angular", "flutter", "dart", "kotlin", "swift", "c++", "c#", "php", 
        "ruby", "go", "rust", "sql", "postgresql", "mongodb", "mysql", "redis", 
        "firebase", "aws", "azure", "docker", "kubernetes", "fastapi", "django", 
        "flask", "spring boot", "hibernate", "html", "css", "tailwind css", 
        "bootstrap", "git", "github", "jenkins", "terraform", "graphql", "rest api"
    ]
    
    patterns = [{"label": "SKILL", "pattern": [{"LOWER": s}]} for s in skills_database]
    ruler.add_patterns(patterns)
    
    doc = nlp(text)
    
    # We extract and normalize to lowercase for consistency
    found_skills = set()
    for ent in doc.ents:
        if ent.label_ == "SKILL":
            found_skills.add(ent.text.strip().lower()) 
            
    return list(found_skills)