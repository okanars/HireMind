from __future__ import annotations

import re

from app.models import CandidateProfile, JobProfile


TERM_LIBRARY = {
    "skills": {
        "python": ("python", "python3"),
        "sql": ("sql", "postgresql", "postgres", "mysql", "sqlite"),
        "machine learning": ("machine learning", "ml"),
        "deep learning": ("deep learning",),
        "nlp": ("nlp", "natural language processing"),
        "data analysis": ("data analysis", "analytics", "analytical"),
        "statistics": ("statistics", "statistical"),
        "model deployment": ("model deployment", "deployment", "serving"),
        "feature engineering": ("feature engineering",),
        "api development": ("api development", "apis", "rest api", "rest apis"),
        "prompt engineering": ("prompt engineering",),
        "experimentation": ("experimentation", "a/b testing", "ab testing"),
        "leadership": ("leadership", "led", "managed", "mentored"),
        "communication": ("communication", "stakeholder", "presentation"),
        "problem solving": ("problem solving", "problem-solver"),
    },
    "tools": {
        "fastapi": ("fastapi",),
        "flask": ("flask",),
        "django": ("django",),
        "pandas": ("pandas",),
        "numpy": ("numpy",),
        "scikit-learn": ("scikit-learn", "sklearn"),
        "pytorch": ("pytorch",),
        "tensorflow": ("tensorflow",),
        "docker": ("docker", "containers", "containerization"),
        "kubernetes": ("kubernetes", "k8s"),
        "git": ("git", "github", "gitlab"),
        "aws": ("aws", "amazon web services"),
        "gcp": ("gcp", "google cloud"),
        "azure": ("azure", "microsoft azure"),
        "airflow": ("airflow",),
        "spark": ("spark", "pyspark"),
        "dbt": ("dbt",),
        "kafka": ("kafka",),
        "redis": ("redis",),
        "pytest": ("pytest",),
        "streamlit": ("streamlit",),
    },
    "education": {
        "bachelor's degree": ("bachelor", "b.sc", "b.s.", "bs degree", "bachelor's", "bsc", "bs"),
        "master's degree": ("master", "m.sc", "m.s.", "master's", "msc", "ms", "master of science"),
        "phd": ("phd", "doctorate"),
        "computer science": ("computer science",),
        "data science": ("data science",),
        "engineering": ("engineering",),
    },
}

ROLE_LEVELS = ("junior", "mid", "senior", "staff", "lead", "principal", "head")


def extract_candidate_profile(text: str) -> CandidateProfile:
    lower_text = text.lower()
    skills = _find_terms(lower_text, "skills")
    tools = _find_terms(lower_text, "tools")
    education = _find_terms(lower_text, "education")
    experience_clues = _extract_clues(text)
    return CandidateProfile(
        skills=skills,
        tools=tools,
        education=education,
        experience_clues=experience_clues,
    )


def extract_job_profile(text: str) -> JobProfile:
    lower_text = text.lower()
    title = _extract_title(text)
    skills = _find_terms(lower_text, "skills")
    tools = _find_terms(lower_text, "tools")
    education = _find_terms(lower_text, "education")
    experience_clues = _extract_clues(text)
    seniority = _extract_seniority(lower_text)
    return JobProfile(
        title=title,
        skills=skills,
        tools=tools,
        education=education,
        experience_clues=experience_clues,
        seniority=seniority,
    )


def _find_terms(text: str, category: str) -> list[str]:
    found: list[str] = []
    for canonical, aliases in TERM_LIBRARY[category].items():
        if any(_contains_alias(text, alias) for alias in aliases):
            found.append(canonical)
    return found


def _contains_alias(text: str, alias: str) -> bool:
    escaped = re.escape(alias.lower())
    if alias.isalnum():
        pattern = rf"\b{escaped}\b"
    else:
        pattern = escaped
    return re.search(pattern, text) is not None


def _extract_title(text: str) -> str | None:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    if not lines:
        return None
    first = lines[0]
    if len(first.split()) <= 12 and len(first) <= 90:
        return first
    return None


def _extract_seniority(text: str) -> str | None:
    for level in ROLE_LEVELS:
        if level in text:
            return level
    match = re.search(r"(\d+)\+?\s+years?", text)
    if match:
        years = int(match.group(1))
        if years >= 8:
            return "senior"
        if years >= 5:
            return "mid-senior"
        if years >= 3:
            return "mid-level"
        return "junior"
    return None


def _extract_clues(text: str) -> list[str]:
    clues: list[str] = []
    clue_patterns = [
        r"\b\d+\+?\s+years?\b",
        r"\b(built|developed|shipped|deployed|led|managed|improved|reduced|automated|launched)\b",
    ]
    for line in [line.strip() for line in text.splitlines() if line.strip()]:
        lower_line = line.lower()
        if any(re.search(pattern, lower_line) for pattern in clue_patterns):
            clues.append(line)
    return _deduplicate(clues)[:6]


def _deduplicate(items: list[str]) -> list[str]:
    seen: set[str] = set()
    ordered: list[str] = []
    for item in items:
        key = item.lower()
        if key not in seen:
            seen.add(key)
            ordered.append(item)
    return ordered
