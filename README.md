# ATS Resume Analyzer

A complete Flask web application that analyzes a PDF resume against a pasted job description. It extracts resume text, calculates an explainable ATS score, compares JD keywords, detects missing skills, generates improvement suggestions, and visualizes the results with Plotly.

## Project Structure

```text
resume_analyzer/
├── app.py
├── requirements.txt
├── README.md
├── analyzer/
│   ├── __init__.py
│   ├── pdf_parser.py
│   ├── ats_scorer.py
│   ├── keyword_matcher.py
│   ├── skill_detector.py
│   └── feedback_engine.py
├── templates/
│   ├── index.html
│   └── results.html
├── static/
│   ├── css/
│   │   └── style.css
│   ├── js/
│   │   └── main.js
│   └── assets/
│       └── .gitkeep
└── uploads/
    └── .gitkeep
```

## Features

- PDF resume upload with file type, header, and size validation.
- Text extraction using `pdfplumber` with `PyPDF2` fallback.
- Job description text input.
- ATS score out of 100 with visible scoring checks.
- JD keyword extraction and weighted keyword match percentage.
- Missing skills detection from a curated skill catalog.
- Resume strengths and improvement suggestions.
- Plotly gauge, pie, and stacked bar charts.
- Responsive Bootstrap 5 interface with light and dark themes.

## Setup

```bash
cd resume_analyzer
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:5000` in your browser.

## How The Scoring Works

The ATS score is built from five explainable areas:

- Contact information: email, phone, profile link, and location.
- Resume sections: skills, education, experience, and projects.
- ATS formatting signals: readable text, bullet structure, resume length, and measurable achievements.
- JD keyword alignment: weighted match against extracted job description keywords.
- JD skills coverage: detected skills from the JD that also appear in the resume.

The analyzer is deterministic and runs locally. It does not send resumes or job descriptions to an external AI service.

## Notes

- Scanned PDFs need OCR before analysis because this app extracts text directly from the PDF.
- The skill detector uses a curated catalog in `analyzer/skill_detector.py`; add skills and aliases there to tune the app for specific domains.
- For production, set a strong `SECRET_KEY` environment variable and run behind a production WSGI server.
