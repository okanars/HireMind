from fastapi.testclient import TestClient
from docx import Document

from app.main import app


client = TestClient(app)


def test_analyze_endpoint_returns_report(tmp_path):
    path = tmp_path / "candidate.docx"
    document = Document()
    document.add_paragraph("Jane Doe")
    document.add_paragraph("Python, SQL, Docker, FastAPI")
    document.add_paragraph("MSc Computer Science")
    document.save(path)

    with path.open("rb") as handle:
        response = client.post(
            "/api/analyze",
            files={"file": ("candidate.docx", handle, "application/vnd.openxmlformats-officedocument.wordprocessingml.document")},
            data={"job_description": "Senior backend engineer with Python, FastAPI, Docker, SQL, and a master's degree."},
        )

    assert response.status_code == 200
    payload = response.json()
    assert payload["fit_score"] > 0
    assert payload["matching_skills"]
    assert payload["summary"]

