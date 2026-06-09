import os
import uuid
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import plotly.io as pio
from flask import Flask, flash, redirect, render_template, request, url_for
from werkzeug.exceptions import RequestEntityTooLarge
from werkzeug.utils import secure_filename

from analyzer.ats_scorer import calculate_ats_score
from analyzer.feedback_engine import generate_feedback
from analyzer.keyword_matcher import analyze_keyword_match
from analyzer.pdf_parser import PDFParseError, extract_text_from_pdf, validate_pdf_upload
from analyzer.skill_detector import detect_missing_skills


BASE_DIR = Path(__file__).resolve().parent
UPLOAD_FOLDER = BASE_DIR / "uploads"
MAX_FILE_SIZE_MB = 8

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "resume-analyzer-dev-secret")
app.config["UPLOAD_FOLDER"] = str(UPLOAD_FOLDER)
app.config["MAX_CONTENT_LENGTH"] = MAX_FILE_SIZE_MB * 1024 * 1024

UPLOAD_FOLDER.mkdir(exist_ok=True)


@app.context_processor
def inject_app_settings():
    return {"max_file_size_mb": MAX_FILE_SIZE_MB}


@app.route("/", methods=["GET"])
def index():
    return render_template("index.html")


@app.route("/analyze", methods=["POST"])
def analyze():
    resume_file = request.files.get("resume")
    job_description = request.form.get("job_description", "").strip()
    saved_path = None

    try:
        validation_errors = validate_pdf_upload(resume_file, max_size_mb=MAX_FILE_SIZE_MB)
        if validation_errors:
            for error in validation_errors:
                flash(error, "danger")
            return redirect(url_for("index"))

        if len(job_description.split()) < 30:
            flash("Paste a fuller job description so the analyzer has enough context.", "danger")
            return redirect(url_for("index"))

        filename = secure_filename(resume_file.filename)
        saved_path = UPLOAD_FOLDER / f"{uuid.uuid4().hex}_{filename}"
        resume_file.save(saved_path)

        resume_text = extract_text_from_pdf(saved_path)
        if len(resume_text.split()) < 60:
            flash(
                "The PDF was readable, but it contained too little extractable text. "
                "Try uploading a text-based resume PDF instead of a scanned image.",
                "danger",
            )
            return redirect(url_for("index"))

        keyword_result = analyze_keyword_match(resume_text, job_description)
        skills_result = detect_missing_skills(resume_text, job_description)
        ats_result = calculate_ats_score(
            resume_text=resume_text,
            keyword_match_percentage=keyword_result["match_percentage"],
            skills_coverage_percentage=skills_result["coverage_percentage"],
        )
        feedback = generate_feedback(
            ats_result=ats_result,
            keyword_result=keyword_result,
            skills_result=skills_result,
            resume_text=resume_text,
            job_description=job_description,
        )

        analysis = {
            "ats_score": ats_result["score"],
            "keyword_match_score": keyword_result["match_percentage"],
            "skills_coverage_score": skills_result["coverage_percentage"],
            "matched_keywords": keyword_result["matched_keywords"],
            "missing_keywords": keyword_result["missing_keywords"],
            "all_keywords": keyword_result["all_keywords"],
            "missing_skills": skills_result["missing_skills"],
            "matched_skills": skills_result["matched_skills"],
            "jd_skills": skills_result["jd_skills"],
            "coverage_by_category": skills_result["coverage_by_category"],
            "ats_checks": ats_result["checks"],
            "resume_strengths": feedback["strengths"],
            "improvement_suggestions": feedback["suggestions"],
            "resume_word_count": len(resume_text.split()),
            "jd_word_count": len(job_description.split()),
        }

        charts = build_charts(
            ats_score=analysis["ats_score"],
            keyword_match_score=analysis["keyword_match_score"],
            skills_result=skills_result,
            matched_keywords=analysis["matched_keywords"],
            missing_keywords=analysis["missing_keywords"],
        )

        return render_template("results.html", analysis=analysis, charts=charts)

    except PDFParseError as exc:
        flash(str(exc), "danger")
        return redirect(url_for("index"))
    except Exception:
        app.logger.exception("Resume analysis failed")
        flash("Something went wrong while analyzing the resume. Please try again.", "danger")
        return redirect(url_for("index"))
    finally:
        if saved_path and saved_path.exists():
            saved_path.unlink(missing_ok=True)


@app.errorhandler(RequestEntityTooLarge)
def handle_large_upload(_error):
    flash(f"Resume PDF must be {MAX_FILE_SIZE_MB} MB or smaller.", "danger")
    return redirect(url_for("index"))


def build_charts(
    ats_score,
    keyword_match_score,
    skills_result,
    matched_keywords,
    missing_keywords,
):
    common_layout = {
        "paper_bgcolor": "rgba(0,0,0,0)",
        "plot_bgcolor": "rgba(0,0,0,0)",
        "font": {"family": "Inter, system-ui, -apple-system, BlinkMacSystemFont, Segoe UI, sans-serif"},
        "margin": {"l": 28, "r": 28, "t": 42, "b": 28},
    }

    gauge = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=ats_score,
            number={"suffix": "/100", "font": {"size": 34}},
            title={"text": "ATS Score"},
            gauge={
                "axis": {"range": [0, 100], "tickwidth": 1},
                "bar": {"color": "#0f766e"},
                "bgcolor": "rgba(0,0,0,0)",
                "borderwidth": 0,
                "steps": [
                    {"range": [0, 45], "color": "#f5d2d6"},
                    {"range": [45, 75], "color": "#f6e6bf"},
                    {"range": [75, 100], "color": "#cfe8d7"},
                ],
                "threshold": {
                    "line": {"color": "#be3a46", "width": 3},
                    "thickness": 0.75,
                    "value": 80,
                },
            },
        )
    )
    gauge.update_layout(height=300, **common_layout)

    matched_count = len(matched_keywords)
    missing_count = len(missing_keywords)
    if matched_count + missing_count == 0:
        matched_count = 1
        labels = ["No JD keywords found"]
        values = [1]
        colors = ["#8a938b"]
    else:
        labels = ["Matched", "Missing"]
        values = [matched_count, missing_count]
        colors = ["#277c43", "#be3a46"]

    keyword_pie = go.Figure(
        go.Pie(
            labels=labels,
            values=values,
            hole=0.58,
            marker={"colors": colors},
            textinfo="label+percent",
            hovertemplate="%{label}: %{value}<extra></extra>",
        )
    )
    keyword_pie.update_layout(
        title={"text": f"Keyword Match: {keyword_match_score}%"},
        height=300,
        showlegend=False,
        **common_layout,
    )

    coverage_df = pd.DataFrame(skills_result.get("coverage_by_category", []))
    skills_chart = go.Figure()
    if coverage_df.empty:
        skills_chart.add_trace(
            go.Bar(
                x=["No JD skills found"],
                y=[0],
                marker_color="#8a938b",
                hovertemplate="%{x}<extra></extra>",
            )
        )
    else:
        skills_chart.add_trace(
            go.Bar(
                name="Matched",
                x=coverage_df["category"],
                y=coverage_df["matched"],
                marker_color="#0f766e",
                hovertemplate="%{x}<br>Matched: %{y}<extra></extra>",
            )
        )
        skills_chart.add_trace(
            go.Bar(
                name="Missing",
                x=coverage_df["category"],
                y=coverage_df["missing"],
                marker_color="#d68b2a",
                hovertemplate="%{x}<br>Missing: %{y}<extra></extra>",
            )
        )
    skills_chart.update_layout(
        title={"text": "Skills Coverage"},
        barmode="stack",
        height=320,
        xaxis={"tickangle": -20},
        yaxis={"title": "Skills"},
        legend={"orientation": "h", "y": 1.1, "x": 0},
        **common_layout,
    )

    return {
        "ats_gauge": pio.to_json(gauge, validate=False),
        "keyword_pie": pio.to_json(keyword_pie, validate=False),
        "skills_bar": pio.to_json(skills_chart, validate=False),
    }


if __name__ == "__main__":
    app.run(debug=True)
