import sys
import os

# Add the project root to sys.path
project_root = r"c:\Users\Nikhil\OneDrive\Desktop\AI-Resume"
if project_root not in sys.path:
    sys.path.append(project_root)

from utils.jd_matcher import match_job_description

def test():
    resume = "Python developer with experience in Flask and SQL."
    jd = "Looking for a Python developer with Flask experience."

    percent, matched, missing = match_job_description(resume, jd)
    print(f"Match: {percent}%")
    print(f"Matched: {matched}")
    print(f"Missing: {missing}")
    
    # Check types
    assert isinstance(percent, int), f"percent should be int, got {type(percent)}"
    assert isinstance(matched, list), f"matched should be list, got {type(matched)}"
    assert isinstance(missing, list), f"missing should be list, got {type(missing)}"
    
    # Check logic
    assert "python" in matched
    assert "flask" in matched
    print("Verification successful!")

if __name__ == "__main__":
    test()
