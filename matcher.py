import re
from pathlib import Path

FOLDER = Path(__file__).with_name("sandbox")
SKILLS = ["python", "java", "c++", "javascript", "html", "css", "react", "sql",
          "mysql", "mongodb", "django", "flask", "fastapi", "git", "docker",
          "aws", "linux", "machine learning", "pandas", "rest api"]


def skills_in(filename):
    name = Path(filename).name
    matches = sorted(FOLDER.rglob(name)) if name.lower().endswith(".txt") else []
    if not matches:
        return None
    text = matches[0].read_text(encoding="utf-8-sig", errors="replace").lower()
    return {s for s in SKILLS
            if re.search(rf"(?<![a-z0-9]){re.escape(s)}(?![a-z0-9+])", text)}


def match_resume(resume_file, job_file):
    """Compare the skills in a resume text file with a job description."""
    resume, job = skills_in(resume_file), skills_in(job_file)
    if resume is None or job is None:
        return "Both files must be .txt files in the sandbox folder."
    if not job:
        return "No known skills found in the job description."
    have, missing = sorted(job & resume), sorted(job - resume)
    return (f"Match: {100 * len(have) // len(job)}%\n"
            f"Matched: {', '.join(have) or 'none'}\n"
            f"Missing: {', '.join(missing) or 'none'}")
