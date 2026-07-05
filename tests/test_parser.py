from pathlib import Path

from docx import Document

from app.parser import parse_document


def test_parse_document_reads_docx(tmp_path: Path):
    path = tmp_path / "cv.docx"
    document = Document()
    document.add_paragraph("Jane Doe")
    document.add_paragraph("Python, SQL, FastAPI")
    document.save(path)

    text = parse_document(path)

    assert "Jane Doe" in text
    assert "FastAPI" in text

