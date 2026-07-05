from __future__ import annotations

import re

from app.extractor import TERM_LIBRARY
from app.models import (
    CandidateProfile,
    EvidenceSnippet,
    JobProfile,
    ScoreBreakdown,
    ScoreComponent,
    SkillGapItem,
)


# ---------------------------------------------------------------------------
# Core skill importance map — skills that appear here are rated higher
# ---------------------------------------------------------------------------
_CRITICAL_SKILLS = {
    "python", "sql", "machine learning", "deep learning", "api development",
    "docker", "kubernetes", "aws", "gcp", "azure", "fastapi", "django",
    "pytorch", "tensorflow", "spark",
}

_LEARNING_HINTS: dict[str, str] = {
    "python": "Take a project-based Python course (e.g. Automate the Boring Stuff) and build a portfolio project.",
    "sql": "Practice SQL on LeetCode or HackerRank — focus on JOINs, window functions, and CTEs.",
    "machine learning": "Complete Andrew Ng's ML Specialization on Coursera and implement 2-3 end-to-end projects.",
    "deep learning": "Study fast.ai's Practical Deep Learning course and train a model on a real dataset.",
    "nlp": "Explore Hugging Face Transformers library and fine-tune a model on a text classification task.",
    "docker": "Containerize an existing project — learn Dockerfile, docker-compose, and multi-stage builds.",
    "kubernetes": "Set up a local K8s cluster with minikube and deploy a multi-service app.",
    "aws": "Get AWS Cloud Practitioner certified, then build a serverless app with Lambda + API Gateway.",
    "gcp": "Try Google Cloud Skills Boost labs — focus on BigQuery and Cloud Run.",
    "azure": "Complete Microsoft Learn's Azure Fundamentals path.",
    "fastapi": "Build a REST API with FastAPI, add authentication, and deploy it on a cloud platform.",
    "flask": "Create a web application with Flask, implement blueprints and database integration.",
    "django": "Build a full-stack app with Django, including ORM, templates, and REST framework.",
    "pandas": "Work through '10 Minutes to pandas' and analyze a real-world dataset from Kaggle.",
    "numpy": "Complete NumPy exercises on HackerRank and implement matrix operations from scratch.",
    "scikit-learn": "Build classification and regression pipelines with cross-validation on Kaggle datasets.",
    "pytorch": "Follow PyTorch's official tutorials and implement a CNN for image classification.",
    "tensorflow": "Complete TensorFlow Developer Certificate coursework on Coursera.",
    "git": "Practice branching strategies (Git Flow) and contribute to an open-source project.",
    "airflow": "Set up Apache Airflow locally and create a multi-step data pipeline DAG.",
    "spark": "Process a large dataset with PySpark — focus on DataFrames and Spark SQL.",
    "kafka": "Build a producer-consumer pipeline with Apache Kafka and a Python client.",
    "redis": "Implement caching and session management with Redis in a web application.",
    "api development": "Design and document a RESTful API following OpenAPI spec, implement versioning.",
    "data analysis": "Analyze a public dataset end-to-end: cleaning, EDA, visualization, and insights report.",
    "statistics": "Study hypothesis testing, distributions, and Bayesian inference with practical exercises.",
    "model deployment": "Deploy an ML model with FastAPI + Docker and set up CI/CD for automatic retraining.",
    "feature engineering": "Practice creating features from raw data in Kaggle competitions.",
    "prompt engineering": "Experiment with OpenAI API — study chain-of-thought, few-shot, and system prompt design.",
    "experimentation": "Design and analyze an A/B test with statistical significance calculations.",
    "leadership": "Lead a small team project and document your decision-making process.",
    "communication": "Present technical findings to non-technical audiences — practice data storytelling.",
    "problem solving": "Solve algorithm challenges on LeetCode and participate in hackathons.",
    "dbt": "Transform raw data using dbt models, tests, and documentation in a data warehouse.",
    "streamlit": "Build an interactive data dashboard with Streamlit and deploy it on Streamlit Cloud.",
    "pytest": "Write comprehensive unit and integration tests for a Python project using pytest fixtures.",
}


def score_match(
    candidate: CandidateProfile,
    job: JobProfile,
    cv_text: str,
) -> tuple[
    int,
    ScoreBreakdown,
    list[str],
    list[str],
    list[EvidenceSnippet],
    list[str],
    str,
    list[str],
    list[SkillGapItem],
    list[str],
    list[str],
]:
    candidate_terms = set(candidate.skills + candidate.tools)
    required_terms = _required_terms(job)
    matched = sorted(candidate_terms.intersection(required_terms))
    missing = sorted(required_terms.difference(candidate_terms))

    skill_component, skill_note = _skill_component(len(matched), len(required_terms))
    seniority_component, seniority_note = _seniority_component(candidate, job, cv_text)
    education_component, education_note = _education_component(candidate, job)
    evidence_snippets = evidence_component_snippets(cv_text, matched, candidate, job)
    evidence_component, evidence_note = _evidence_component(evidence_snippets)

    components = [
        ScoreComponent(
            name="Skill coverage",
            points=skill_component,
            maximum=70,
            note=skill_note,
        ),
        ScoreComponent(
            name="Seniority fit",
            points=seniority_component,
            maximum=15,
            note=seniority_note,
        ),
        ScoreComponent(
            name="Education fit",
            points=education_component,
            maximum=10,
            note=education_note,
        ),
        ScoreComponent(
            name="Evidence quality",
            points=evidence_component,
            maximum=5,
            note=evidence_note,
        ),
    ]

    total = min(100, sum(component.points for component in components))
    confidence = _confidence_label(required_terms, len(matched), len(cv_text))
    breakdown = ScoreBreakdown(total=total, components=components, confidence=confidence)
    warnings = _warnings(required_terms, cv_text, job)

    # Enhanced analysis
    verdict = _compute_verdict(total, confidence)
    strengths = _compute_strengths(candidate, job, matched, cv_text, total)
    skill_gaps = _compute_skill_gaps(missing, required_terms)
    recommendations = _compute_recommendations(total, matched, missing, candidate, job, cv_text)
    improvement_tips = _compute_improvement_tips(missing, candidate, job, cv_text)

    return (
        total, breakdown, matched, missing, evidence_snippets, warnings,
        verdict, strengths, skill_gaps, recommendations, improvement_tips,
    )


# ---------------------------------------------------------------------------
# Original helper functions
# ---------------------------------------------------------------------------

def _required_terms(job: JobProfile) -> set[str]:
    return set(job.skills + job.tools)


def _skill_component(matched_count: int, required_count: int) -> tuple[int, str]:
    if required_count == 0:
        return 25, "The job description did not surface enough skill terms for a strong comparison."
    ratio = matched_count / required_count
    points = round(70 * ratio)
    if ratio >= 0.75:
        note = "Most requested skills show up in the CV."
    elif ratio >= 0.4:
        note = "Several requested skills show up, but there are visible gaps."
    else:
        note = "Only a small share of the requested skills appear in the CV."
    return points, note


def _seniority_component(candidate: CandidateProfile, job: JobProfile, cv_text: str) -> tuple[int, str]:
    candidate_years = _max_years(cv_text)
    required_years = _max_years(" ".join(job.experience_clues))

    if required_years and candidate_years:
        if candidate_years >= required_years:
            return 15, "The CV shows enough experience to meet the stated seniority."
        if candidate_years >= max(1, required_years - 2):
            return 9, "The CV is close to the requested seniority but not a perfect match."
        return 3, "The CV appears lighter on experience than the role asks for."

    if job.seniority and candidate.experience_clues:
        return 10, "The CV includes experience clues, but the seniority signal is soft."
    if candidate.experience_clues:
        return 8, "The CV shows practical experience even though the job level is unclear."
    return 0, "No clear experience signal was found."


def _education_component(candidate: CandidateProfile, job: JobProfile) -> tuple[int, str]:
    if not job.education:
        return 5, "The job description does not ask for a specific education signal."
    if any(term in candidate.education for term in job.education):
        return 10, "The CV matches the education requirement."
    if candidate.education:
        return 5, "The CV includes education signals, but not the exact requirement."
    return 0, "No education match was found."


def _evidence_component(snippets: list[EvidenceSnippet]) -> tuple[int, str]:
    if not snippets:
        return 0, "No reliable evidence snippets could be anchored to the extracted terms."
    if len(snippets) >= 3:
        return 5, "The CV provides grounded support for the main conclusions."
    return 3, "The CV provides some grounded support, but the evidence set is small."


def evidence_component_snippets(
    cv_text: str,
    matched: list[str],
    candidate: CandidateProfile,
    job: JobProfile,
) -> list[EvidenceSnippet]:
    snippets: list[EvidenceSnippet] = []
    seen: set[str] = set()
    search_terms = matched[:4] + candidate.education[:2] + candidate.experience_clues[:2] + job.education[:2]
    for term in search_terms:
        snippet = _find_snippet(cv_text, term)
        if snippet and snippet.lower() not in seen:
            seen.add(snippet.lower())
            snippets.append(
                EvidenceSnippet(
                    term=term,
                    snippet=snippet,
                    category=_category_for_term(term),
                )
            )
    return snippets[:5]


def _find_snippet(text: str, term: str) -> str | None:
    lower_term = term.lower()
    chunks = re.split(r"(?<=[.!?])\s+|\n+", text.replace("\r", "\n"))
    for chunk in chunks:
        clean = chunk.strip()
        if not clean:
            continue
        if lower_term in clean.lower():
            return clean[:240]
    return None


def _category_for_term(term: str) -> str:
    for category, terms in TERM_LIBRARY.items():
        if term in terms:
            return category
    return "evidence"


def _max_years(text: str) -> int | None:
    matches = [int(match.group(1)) for match in re.finditer(r"(\d+)\+?\s+years?", text.lower())]
    if not matches:
        return None
    return max(matches)


def _confidence_label(required_terms: set[str], matched_count: int, text_length: int) -> str:
    if text_length < 500 or not required_terms:
        return "low"
    ratio = matched_count / max(len(required_terms), 1)
    if ratio >= 0.7:
        return "high"
    if ratio >= 0.35:
        return "medium"
    return "low"


def _warnings(required_terms: set[str], cv_text: str, job: JobProfile) -> list[str]:
    warnings: list[str] = []
    if len(cv_text.strip()) < 200:
        warnings.append("The CV text is very short, so the match is less reliable.")
    if not required_terms:
        warnings.append("The job description did not expose enough recognizable skill terms.")
    if job.title is None:
        warnings.append("The job title was not clear in the pasted description.")
    return warnings


# ---------------------------------------------------------------------------
# Enhanced analysis helpers
# ---------------------------------------------------------------------------

def _compute_verdict(score: int, confidence: str) -> str:
    if score >= 85:
        return "Strong Fit"
    if score >= 70:
        return "Good Fit"
    if score >= 50:
        return "Potential Fit"
    if score >= 30:
        return "Weak Fit"
    return "Not Recommended"


def _compute_strengths(
    candidate: CandidateProfile,
    job: JobProfile,
    matched: list[str],
    cv_text: str,
    score: int,
) -> list[str]:
    strengths: list[str] = []

    # Skill breadth
    total_candidate_skills = len(candidate.skills) + len(candidate.tools)
    if total_candidate_skills >= 8:
        strengths.append(f"Broad technical profile with {total_candidate_skills} recognized skills and tools.")
    elif total_candidate_skills >= 5:
        strengths.append(f"Solid technical foundation with {total_candidate_skills} recognized skills.")

    # Skill match ratio
    required = set(job.skills + job.tools)
    if required and len(matched) / len(required) >= 0.75:
        strengths.append("Covers 75%+ of the required skill set — strong alignment with the role.")
    elif required and len(matched) / len(required) >= 0.5:
        strengths.append("Covers more than half of the required skills — a reasonable baseline.")

    # Experience depth
    years = _max_years(cv_text)
    if years and years >= 5:
        strengths.append(f"Demonstrates {years}+ years of professional experience.")
    elif years and years >= 2:
        strengths.append(f"Shows {years}+ years of hands-on experience.")

    # Experience clues (action verbs)
    if len(candidate.experience_clues) >= 3:
        strengths.append("CV uses strong action verbs (built, deployed, led) — indicates hands-on delivery.")

    # Education
    if candidate.education:
        edu_str = ", ".join(candidate.education[:3])
        strengths.append(f"Education background includes: {edu_str}.")

    # Cloud / DevOps awareness
    devops_tools = {"docker", "kubernetes", "aws", "gcp", "azure", "airflow"}
    candidate_devops = set(candidate.tools).intersection(devops_tools)
    if len(candidate_devops) >= 2:
        strengths.append(f"Cloud/DevOps awareness with {', '.join(sorted(candidate_devops))}.")

    return strengths[:6]


def _compute_skill_gaps(missing: list[str], required_terms: set[str]) -> list[SkillGapItem]:
    gaps: list[SkillGapItem] = []
    for skill in missing:
        if skill in _CRITICAL_SKILLS:
            importance = "critical"
        elif skill in required_terms:
            importance = "important"
        else:
            importance = "nice-to-have"

        hint = _LEARNING_HINTS.get(skill, f"Explore online resources and build a small project using {skill}.")
        gaps.append(SkillGapItem(skill=skill, importance=importance, learning_hint=hint))

    # Sort: critical first, then important, then nice-to-have
    order = {"critical": 0, "important": 1, "nice-to-have": 2}
    gaps.sort(key=lambda g: order.get(g.importance, 2))
    return gaps


def _compute_recommendations(
    score: int,
    matched: list[str],
    missing: list[str],
    candidate: CandidateProfile,
    job: JobProfile,
    cv_text: str,
) -> list[str]:
    recs: list[str] = []

    if score >= 85:
        recs.append("Proceed to technical interview — candidate is a strong match.")
        if job.seniority in ("senior", "lead", "principal", "staff"):
            recs.append("Include a system design round to assess architectural thinking.")
    elif score >= 70:
        recs.append("Consider for phone screen — good skill overlap with a few gaps.")
    elif score >= 50:
        recs.append("Evaluate if the candidate can grow into the role — some skill gaps exist.")
        if missing:
            top_missing = ", ".join(missing[:3])
            recs.append(f"Focus interview questions on: {top_missing}.")
    else:
        recs.append("This candidate may not be the best fit for this specific role.")
        if matched:
            recs.append(f"However, their skills in {', '.join(matched[:3])} could be relevant to other openings.")

    # Seniority-specific advice
    years = _max_years(cv_text)
    if job.seniority == "senior" and years and years < 4:
        recs.append("Note: The candidate has limited years of experience for a senior-level role.")
    if job.seniority == "junior" and years and years >= 5:
        recs.append("Note: The candidate may be overqualified — discuss growth expectations.")

    # Evidence quality
    if len(candidate.experience_clues) < 2:
        recs.append("Request concrete examples of past projects during the interview — CV lacks detail.")

    return recs[:5]


def _compute_improvement_tips(
    missing: list[str],
    candidate: CandidateProfile,
    job: JobProfile,
    cv_text: str,
) -> list[str]:
    tips: list[str] = []

    # Missing skills advice
    if missing:
        top_missing = missing[:3]
        for skill in top_missing:
            hint = _LEARNING_HINTS.get(skill)
            if hint:
                tips.append(f"Add {skill} to your skillset: {hint}")
            else:
                tips.append(f"Consider learning {skill} and adding relevant projects to your CV.")

    # CV content quality
    if len(cv_text.strip()) < 800:
        tips.append("Expand your CV with more detail — quantify achievements (e.g. 'reduced latency by 40%').")

    if len(candidate.experience_clues) < 2:
        tips.append("Use action verbs like 'built', 'deployed', 'led', 'improved' to describe your experience.")

    # Education gap
    if job.education and not any(e in candidate.education for e in job.education):
        tips.append("Highlight relevant certifications or coursework that align with the role's education requirements.")

    # General polish
    total_skills = len(candidate.skills) + len(candidate.tools)
    if total_skills < 4:
        tips.append("List more technical skills explicitly — ATS systems scan for specific keywords.")

    return tips[:5]
