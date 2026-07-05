from __future__ import annotations

from typing import Protocol

from app.models import CandidateProfile, FitReport, JobProfile


class SummaryClient(Protocol):
    def generate(self, prompt: str) -> str:
        raise NotImplementedError


def generate_summary(
    report: FitReport,
    candidate: CandidateProfile,
    job: JobProfile,
    llm_client: SummaryClient | None = None,
) -> str:
    if llm_client is not None:
        prompt = _build_prompt(report, candidate, job)
        try:
            return llm_client.generate(prompt).strip()
        except Exception:
            pass

    score = report.fit_score
    matched = ", ".join(report.matching_skills[:5]) or "a few adjacent skills"
    missing = ", ".join(report.missing_skills[:4]) or "no major gaps"
    title = job.title or "the role"

    if score >= 80:
        lead = "Strong match."
    elif score >= 60:
        lead = "Reasonable match."
    elif score >= 40:
        lead = "Partial match."
    else:
        lead = "Weak match."

    return (
        f"{lead} The CV shows {matched} for {title}, while the main gaps appear to be {missing}. "
        f"The evidence is grounded in the resume text, so this score is transparent rather than speculative."
    )


def _build_prompt(report: FitReport, candidate: CandidateProfile, job: JobProfile) -> str:
    return (
        "Write a concise recruiter-style screening summary.\n"
        f"Fit score: {report.fit_score}/100\n"
        f"Matching skills: {', '.join(report.matching_skills)}\n"
        f"Missing skills: {', '.join(report.missing_skills)}\n"
        f"Candidate skills: {', '.join(candidate.skills + candidate.tools)}\n"
        f"Job skills: {', '.join(job.skills + job.tools)}\n"
        "Keep it grounded in the supplied evidence and avoid buzzwords."
    )

