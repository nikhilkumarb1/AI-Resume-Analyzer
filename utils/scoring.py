import re
from typing import Any

def calculate_resume_score(text, extracted_skills):
    """
    Calculates a resume score out of 100 based on presence of key sections, 
    contact info, and skill density.
    """
    if not text:
        return 0, "Needs Improvement", {}

    score: int = 0
    text_lower = text.lower()
    details: dict[str, Any] = {}

    # 1. Contact Info (20 points max)
    # Check for email
    email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    if re.search(email_pattern, text):
        score += 10
        details['Contact'] = 'Found Email (+10 points)'
    else:
        details['Contact'] = 'Missing Email'

    # Check for phone number (simplistic regex for demonstration)
    phone_pattern = r'\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}'
    if re.search(phone_pattern, text):
        score += 10
        details['Contact'] += ', Found Phone (+10 points)'
    else:
        details['Contact'] += ', Missing Phone'

    # 2. Key Sections Presence (40 points max, 10 each)
    sections = {
        'Education': ['education', 'academic background', 'qualification'],
        'Experience': ['experience', 'work history', 'employment'],
        'Projects': ['projects', 'personal projects', 'academic projects'],
        'Skills': ['skills', 'technical skills', 'core competencies']
    }
    
    section_scores = {}
    for section_name, keywords in sections.items():
        found = any(keyword in text_lower for keyword in keywords)
        if found:
            score += 10  # type: ignore
            section_scores[section_name] = 'Section present (+10 points)'
        else:
            section_scores[section_name] = 'Section missing'
            
    details['Sections'] = section_scores

    # 3. Skills Density (20 points max)
    # 2 points per skill found, max 20 points
    num_skills = len(extracted_skills)
    skill_score = min(num_skills * 2, 20)
    score += skill_score
    details['Skills Density'] = f'Found {num_skills} skills (+{skill_score} points)'

    # 4. Length Quality (10 points max)
    # Ideally, a resume should be around 300 to 1000 words.
    word_count = len(text.split())
    if 300 <= word_count <= 1000:
        score += 10
        details['Length Quality'] = 'Good length (+10 points)'
    elif word_count < 300:
        score += 5
        details['Length Quality'] = 'Too short (+5 points)'
    else:
        score += 5
        details['Length Quality'] = 'A bit too long (+5 points)'

    # 5. Formatting/Links Presence (10 points max)
    links_score = 0
    if 'linkedin.com' in text_lower:
        links_score += 5
    if 'github.com' in text_lower:
        links_score += 5
        
    score += links_score
    if links_score > 0:
         details['Links'] = f'Found Professional Links (+{links_score} points)'
    else:
         details['Links'] = 'No LinkedIn/GitHub links found'


    # Determine Category
    if score >= 80:
        category = "Excellent"
    elif score >= 60:
        category = "Good"
    elif score >= 40:
        category = "Average"
    else:
        category = "Needs Improvement"

    return score, category, details
