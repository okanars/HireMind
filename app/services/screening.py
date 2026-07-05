from __future__ import annotations

from app.extractor import extract_candidate_profile, extract_job_profile
from app.generator import generate_summary
from app.models import FitReport
from app.scorer import score_match


def analyze_screening(cv_text: str, job_description: str) -> FitReport:
    candidate = extract_candidate_profile(cv_text)
    job = extract_job_profile(job_description)

    (
        fit_score, breakdown, matching_skills, missing_skills,
        evidence, warnings, verdict, strengths, skill_gaps,
        recommendations, improvement_tips,
    ) = score_match(
        candidate=candidate,
        job=job,
        cv_text=cv_text,
    )

    report = FitReport(
        fit_score=fit_score,
        score_breakdown=breakdown,
        matching_skills=matching_skills,
        missing_skills=missing_skills,
        summary="",
        evidence=evidence,
        candidate=candidate,
        job=job,
        warnings=warnings,
        verdict=verdict,
        strengths=strengths,
        skill_gap_analysis=skill_gaps,
        recommendations=recommendations,
        improvement_tips=improvement_tips,
    )
    report.summary = generate_summary(report, candidate, job)
    return report
