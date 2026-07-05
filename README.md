# HireMind

HireMind is an AI-powered candidate screening assistant built with FastAPI and a modern, high-performance vanilla HTML/CSS/JS frontend.

It parses CVs (PDF & DOCX), matches them against a job description, and generates a structured screening report filled with deep metrics, interactive simulations, and actionable hiring insights.

![HireMind Demo](app/static/demo.gif)

---

## Key Features

### 🔍 Deep Recruitment Analytics
- **Fit Score**: Dynamic weighted score based on skill coverage, seniority, education, and evidence quality.
- **Match Verdict**: Clear classification tag (`Strong Fit`, `Good Fit`, `Potential Fit`, `Weak Fit`, `Not Recommended`).
- **Candidate Strengths**: Actionable positive highlights extracted directly from CV keywords and years of experience clues.
- **Skill Gap Analysis**: Importance categorization (`critical`, `important`, `nice-to-have`) for missing skills alongside recommended learning paths.
- **Recruiter Recommendations**: Actionable next steps for hiring managers (e.g. key interview focus areas).
- **CV Improvement Tips**: Constructive feedback for candidates to improve their resumes.
- **ATS Guard**: Automated warning indicator tracking text density and layout suitability for ATS processors.

### ⚡ Premium Interactive Experience
- **What-If Simulator**: Reactively click on missing skills to simulate CV upgrades and watch the score ring and fit index grow instantly.
- **Interactive Chip Linker**: Click on any matching skill to instantly smooth-scroll to and highlight the exact evidence snippet in the CV.
- **Loading Skeleton**: Shimmer skeleton animations for a professional feel during server analysis.
- **Dark & Light Themes**: Sleek Ivory light theme and modern Slate-Indigo dark theme. Preferences are preserved via `localStorage`.
- **Celebration confettis**: Interactive canvas confetti celebrating candidates scoring 90% or above.

---

## Tech Stack

- **Backend**: FastAPI (Python 3.9+)
- **Frontend**: Vanilla HTML5, CSS3 (Modern custom design system, glassmorphism), ES6 Javascript
- **CV Parsing**: `pypdf` and `python-docx`
- **Testing**: `pytest`
- **Packaging**: `pyproject.toml`
- **Deployment**: Docker

---

## Project Structure

```text
app/
  api/          # API Route controllers
  core/         # Config and settings
  static/       # Frontend assets (index.html, styles.css, app.js)
  services/     # Screening service orchestration
  extractor.py  # Text pattern recognition & library
  generator.py  # Recruiter executive summary generator
  main.py       # FastAPI application entrypoint
  models.py     # Pydantic data schemas
  parser.py     # DOCX and PDF document extraction
  scorer.py     # Multi-component matching logic
  storage.py    # Temporary file storage handling
tests/          # Unit tests suite
```

---

## Local Setup

### 1. Create a virtual environment
```bash
python -m venv .venv
source .venv/bin/activate
```

### 2. Install dependencies
```bash
pip install -e ".[dev]"
```

### 3. Copy the configuration file
```bash
cp .env.example .env
```

### 4. Run the app
```bash
uvicorn app.main:app --reload
```

### 5. Access the app
Open your browser and navigate to:
```text
http://127.0.0.1:8000
```

---

## Docker Deployment

To build and run the application inside a container:

```bash
docker build -t hiremind .
docker run --rm -p 8000:8000 hiremind
```

---

## Running Tests

Verify code correctness and scoring calculations:

```bash
pytest
```

---

## API Endpoints

### `GET /api/health`
Health check status.

### `POST /api/analyze`
Multipart form endpoint.

**Request fields:**
- `file`: PDF or DOCX file
- `job_description`: Job description text string

**Example Curl:**
```bash
curl -X POST http://127.0.0.1:8000/api/analyze \
  -F "file=@candidate.docx" \
  -F "job_description=Senior developer with Python, FastAPI, Docker, and SQL."
```

**Response schema fields:**
- `fit_score`: overall match score (0-100)
- `score_breakdown`: detailed component breakdown
- `matching_skills`: list of found skills/tools
- `missing_skills`: list of absent skills/tools
- `summary`: text summary statement
- `evidence`: CV text quotes with category classification
- `verdict`: fit evaluation tag
- `strengths`: list of candidate strengths
- `skill_gap_analysis`: list of missing skills with importance level and advice hints
- `recommendations`: list of recruiter next-step suggestions
- `improvement_tips`: list of candidate CV improvements

---

## Optional LLM Support
By default, the application runs a deterministic parser and generator for robust, fast, and local-first execution.
To leverage LLM generation, implement the `SummaryClient` interface in `app/generator.py` and inject your preferred SDK.
