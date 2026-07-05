from app.extractor import extract_candidate_profile, extract_job_profile


def test_extractor_finds_skills_tools_and_education():
    text = """
    Senior AI Engineer
    Built Python and SQL pipelines with FastAPI, Docker, and AWS.
    MSc Computer Science
    5 years of experience leading deployments and automation.
    """

    candidate = extract_candidate_profile(text)
    job = extract_job_profile(text)

    assert "python" in candidate.skills
    assert "sql" in candidate.skills
    assert "fastapi" in candidate.tools
    assert "docker" in candidate.tools
    assert "master's degree" in candidate.education
    assert job.seniority in {"senior", "mid-senior", "mid-level"}

