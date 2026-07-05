from __future__ import annotations

from pydantic import BaseModel, Field


class EvidenceSnippet(BaseModel):
    term: str
    snippet: str
    category: str


class CandidateProfile(BaseModel):
    skills: list[str] = Field(default_factory=list)
    tools: list[str] = Field(default_factory=list)
    education: list[str] = Field(default_factory=list)
    experience_clues: list[str] = Field(default_factory=list)


class JobProfile(BaseModel):
    title: str | None = None
    skills: list[str] = Field(default_factory=list)
    tools: list[str] = Field(default_factory=list)
    education: list[str] = Field(default_factory=list)
    experience_clues: list[str] = Field(default_factory=list)
    seniority: str | None = None


class ScoreComponent(BaseModel):
    name: str
    points: int
    maximum: int
    note: str


class ScoreBreakdown(BaseModel):
    total: int
    components: list[ScoreComponent] = Field(default_factory=list)
    confidence: str


class SkillGapItem(BaseModel):
    skill: str
    importance: str  # "critical", "important", "nice-to-have"
    learning_hint: str


class FitReport(BaseModel):
    fit_score: int
    score_breakdown: ScoreBreakdown
    matching_skills: list[str] = Field(default_factory=list)
    missing_skills: list[str] = Field(default_factory=list)
    summary: str
    evidence: list[EvidenceSnippet] = Field(default_factory=list)
    candidate: CandidateProfile
    job: JobProfile
    warnings: list[str] = Field(default_factory=list)
    verdict: str = ""
    strengths: list[str] = Field(default_factory=list)
    skill_gap_analysis: list[SkillGapItem] = Field(default_factory=list)
    recommendations: list[str] = Field(default_factory=list)
    improvement_tips: list[str] = Field(default_factory=list)
