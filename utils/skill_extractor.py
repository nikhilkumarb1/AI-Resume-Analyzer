import re
import random

# Comprehensive sample list of technical and soft skills
# In a real app, this could be loaded from a database or a separate JSON file
KNOWN_SKILLS = [
    # Programming Languages
    'python', 'java', 'c++', 'c#', 'javascript', 'typescript', 'ruby', 'go', 'rust', 'swift', 'kotlin', 'php', 'sql', 'html', 'css',
    # Frameworks & Libraries
    'flask', 'django', 'fastapi', 'spring boot', 'react', 'angular', 'vue', 'node.js', 'express', 'jquery', 'bootstrap', 'tailwind',
    # Data Science & ML
    'pandas', 'numpy', 'scikit-learn', 'tensorflow', 'keras', 'pytorch', 'matplotlib', 'seaborn', 'machine learning', 'deep learning', 'nlp', 'data analysis',
    # Databases
    'mysql', 'postgresql', 'sqlite', 'mongodb', 'redis', 'cassandra', 'elasticsearch', 'oracle',
    # DevOps & Tools
    'git', 'github', 'gitlab', 'docker', 'kubernetes', 'aws', 'azure', 'gcp', 'jenkins', 'ci/cd', 'linux', 'bash', 'jira', 'agile', 'scrum',
    # Soft Skills
    'communication', 'teamwork', 'leadership', 'problem solving', 'critical thinking', 'time management', 'adaptability', 'project management'
]

def extract_skills(text):
    """
    Extracts skills from the given text by matching against a predefined list of known skills.
    Returns a list of unique skills found (in lowercase).
    """
    if not text:
        return []
        
    text_lower = text.lower()
    found_skills = set()
    
    for skill in KNOWN_SKILLS:
        # We use regex with word boundaries to ensure we match whole words
        # e.g., 'c' shouldn't match the 'c' in 'react'
        # re.escape handles special chars like 'c++'
        pattern = r'\b' + re.escape(skill) + r'\b'
        if re.search(pattern, text_lower):
            found_skills.add(skill)
            
    return list(found_skills)

def compare_skills(found_skills, job_role="general"):
    """
    Compares found skills with expected skills for a given job role.
    This is a simplified mock mapping for demonstration.
    """
    role_requirements = {
        "python_developer": ['python', 'flask', 'django', 'sql', 'git', 'api'],
        "data_analyst": ['python', 'sql', 'excel', 'pandas', 'data analysis', 'tableau'],
        "full_stack_developer": ['javascript', 'html', 'css', 'react', 'node.js', 'sql', 'mongodb'],
        "ai_ml_intern": ['python', 'machine learning', 'pandas', 'numpy', 'scikit-learn'],
        "general": ['communication', 'problem solving', 'teamwork'] # Baseline
    }
    
    expected_skills = role_requirements.get(job_role.lower().replace(" ", "_"), role_requirements["general"])
    
    found_lower = [s.lower() for s in found_skills]
    
    missing_skills = [skill for skill in expected_skills if skill not in found_lower]
    recommended_skills = [skill for skill in KNOWN_SKILLS if skill not in found_lower and skill not in missing_skills]
    # Provide up to 5 random recommendations
    recommended_skills = random.sample(recommended_skills, min(5, len(recommended_skills)))
    
    return {
        "found": found_skills,
        "missing": missing_skills,
        "recommended": recommended_skills
    }
