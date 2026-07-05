from __future__ import annotations

from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from app.core.config import get_settings
from app.parser import parse_document
from app.models import FitReport
from app.services.screening import analyze_screening
from app.storage import cleanup_temp_file, save_upload_to_temp

router = APIRouter()


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@router.post("/analyze", response_model=FitReport)
async def analyze(file: UploadFile = File(...), job_description: str = Form(...)):
    settings = get_settings()
    if not job_description.strip():
        raise HTTPException(status_code=400, detail="Job description cannot be empty.")

    if not file.filename:
        raise HTTPException(status_code=400, detail="Please upload a PDF or DOCX file.")

    temp_path = await save_upload_to_temp(file, settings)
    try:
        cv_text = parse_document(temp_path)
        report = analyze_screening(cv_text=cv_text, job_description=job_description)
        return report.model_dump()
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    finally:
        cleanup_temp_file(temp_path)
