# app/services/skill_extractor.py
import re

# Start small — expand this list over time, or load from a JSON file
SKILLS_TAXONOMY = [
    "python", "java", "javascript", "react", "fastapi", "django",
    "sql", "postgresql", "mongodb", "aws", "docker", "kubernetes",
    "machine learning", "nlp", "llm", "rag", "pytorch", "tensorflow",
    "git", "ci/cd", "rest api", "graphql", "typescript",
    # ...add more relevant to your target domain
]
EXPERIENCE_PATTERN = re.compile(
    r'(\d+)\+?\s*(?:to\s*\d+\s*)?years?\s*(?:of\s*)?experience',
    re.IGNORECASE
)

def extract_required_years(jd_text: str) -> int | None:
    """Returns the minimum years of experience required by the JD, if stated."""
    matches = EXPERIENCE_PATTERN.findall(jd_text)
    if not matches:
        return None
    return max(int(y) for y in matches)  # if multiple mentions, take the strictest

def extract_skills(text: str) -> set[str]:
    text_lower = text.lower()
    found = set()
    for skill in SKILLS_TAXONOMY:
        # word-boundary match so "java" doesn't match inside "javascript"
        pattern = r'\b' + re.escape(skill) + r'\b'
        if re.search(pattern, text_lower):
            found.add(skill)
    return found

def compute_skill_match(resume_text: str, jd_text: str) -> dict:
    resume_skills = extract_skills(resume_text)
    jd_skills = extract_skills(jd_text)

    matched = resume_skills & jd_skills
    missing = jd_skills - resume_skills

    match_score = round(len(matched) / len(jd_skills) * 100) if jd_skills else 0

    return {
        "matched_skills": sorted(matched),
        "missing_skills": sorted(missing),
        "match_score": match_score
    }
