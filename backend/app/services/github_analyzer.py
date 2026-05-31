# pyrefly: ignore [missing-import]
from github import Github

def get_github_stats(username):
    # For MVP, we use public access (no token needed for basic hits)
    g = Github() 
    try:
        user = g.get_user(username)
        repos = user.get_repos()
        
        languages = {}
        for repo in repos:
            if not repo.fork: # Only count their original work
                lang = repo.language
                if lang:
                    languages[lang] = languages.get(lang, 0) + 1
        
        # Return top languages as a list of skills
        return list(languages.keys())
    except Exception as e:
        print(f"Error fetching GitHub: {e}")
        return []