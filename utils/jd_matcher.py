from typing import List
import re

def match_job_description(resume_text, jd_text):
    """
    Matches the resume text against the Job Description (JD) text.
    Returns a match percentage and lists of matched/missing keywords.
    """
    if not resume_text or not jd_text:
        return 0, [], []

    resume_lower = resume_text.lower()
    jd_lower = jd_text.lower()

    # Simple tokenization: extract words (alphanumeric strings of length >= 3)
    # Ignoring common stop words for a slightly better primitive matching
    stop_words = {'the', 'and', 'with', 'for', 'from', 'this', 'that', 'are', 'you', 'will', 'have', 'your', 'our', 'what', 'who'}
    
    jd_words = re.findall(r'\b[a-z]{3,}\b', jd_lower)
    jd_keywords = set([w for w in jd_words if w not in stop_words])
    
    if not jd_keywords:
        return 0, [], []

    matched_keywords: List[str] = []
    missing_keywords: List[str] = []

    for word in jd_keywords:
        if re.search(r'\b' + re.escape(word) + r'\b', resume_lower):
            matched_keywords.append(word)
        else:
            missing_keywords.append(word)

    match_percentage = int((len(matched_keywords) / len(jd_keywords)) * 100)
    
    # Sort for better presentation
    matched_keywords = sorted(matched_keywords)
    missing_keywords = sorted(missing_keywords)

    # Keep top essential missing keywords to avoid overwhelming the user
    if len(missing_keywords) > 20:
        missing_keywords = [missing_keywords[i] for i in range(20)]

    return match_percentage, matched_keywords, missing_keywords
