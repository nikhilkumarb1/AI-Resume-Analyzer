def generate_suggestions(score, missing_skills, section_scores):
    """
    Generates actionable AI-like suggestions based on resume analysis.
    """
    suggestions = []

    # Score-based suggestions
    if score < 50:
        suggestions.append("Your resume needs significant improvement. Focus on adding core sections and clear formatting.")
    elif score < 75:
        suggestions.append("Your resume is average. Adding more relevant skills and project details could boost your chances.")
    else:
        suggestions.append("Great resume! Ensure it is tailored specifically to the job descriptions you apply for.")

    # Section-based suggestions
    if 'Section missing' in str(section_scores.get('Experience', '')):
        suggestions.append("Consider adding an 'Experience' section, even if it's volunteer work or internships.")
    if 'Section missing' in str(section_scores.get('Projects', '')):
        suggestions.append("Adding a 'Projects' section can significantly boost your profile, especially for tech roles.")
    
    # Skill-based suggestions
    if missing_skills:
        suggestions.append(f"Consider learning or adding these missing tech skills to your resume: {', '.join(missing_skills[:3])}.")

    # General best practices
    suggestions.append("Use quantifiable metrics (e.g., 'Improved performance by 20%') instead of generic statements.")
    suggestions.append("Ensure your resume is ATS-friendly by using standard fonts and avoiding complex tables or graphics.")

    return suggestions
