import re


EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
PHONE_RE = re.compile(r"(\+?\d{1,3}[\s.-]?)?(\(?\d{3}\)?[\s.-]?\d{3}[\s.-]?\d{4})")
LINK_RE = re.compile(r"\b(linkedin\.com|github\.com|behance\.net|dribbble\.com|portfolio|personal\s+site)\b", re.I)
LOCATION_RE = re.compile(r"\b[A-Z][a-zA-Z .'-]+,\s?[A-Z]{2}\b")

SECTION_PATTERNS = {
    "skills": [
        r"^\s*(technical\s+skills|skills|core\s+competencies|technologies)\s*:?\s*$",
        r"\b(programming\s+languages|tools\s+and\s+technologies)\b",
    ],
    "education": [
        r"^\s*(education|academic\s+background|qualifications)\s*:?\s*$",
        r"\b(bachelor|master|ph\.?d|university|college|degree)\b",
    ],
    "experience": [
        r"^\s*(professional\s+experience|work\s+experience|experience|employment\s+history)\s*:?\s*$",
        r"\b(internship|intern|engineer|developer|analyst|manager|consultant)\b",
    ],
    "projects": [
        r"^\s*(projects|selected\s+projects|personal\s+projects|academic\s+projects)\s*:?\s*$",
        r"\b(project\s+summary|capstone|case\s+study)\b",
    ],
}

ACTION_VERBS = {
    "achieved",
    "analyzed",
    "architected",
    "automated",
    "built",
    "created",
    "delivered",
    "designed",
    "developed",
    "drove",
    "implemented",
    "improved",
    "increased",
    "launched",
    "led",
    "managed",
    "optimized",
    "reduced",
    "shipped",
    "streamlined",
}


def calculate_ats_score(resume_text, keyword_match_percentage=0, skills_coverage_percentage=0):
    checks = []
    strengths = []
    weaknesses = []
    lower_text = resume_text.lower()
    word_count = len(resume_text.split())

    contact_points = 0
    contact_details = []
    if EMAIL_RE.search(resume_text):
        contact_points += 5
        contact_details.append("email")
    if PHONE_RE.search(resume_text):
        contact_points += 5
        contact_details.append("phone")
    if LINK_RE.search(resume_text):
        contact_points += 3
        contact_details.append("profile link")
    if LOCATION_RE.search(resume_text):
        contact_points += 2
        contact_details.append("location")
    _add_check(
        checks,
        label="Contact Information",
        points=contact_points,
        max_points=15,
        detail=f"Found {', '.join(contact_details)}." if contact_details else "No clear contact details found.",
    )

    section_weights = {
        "skills": 10,
        "education": 8,
        "experience": 10,
        "projects": 7,
    }
    section_labels = {
        "skills": "Skills Section",
        "education": "Education Section",
        "experience": "Experience Section",
        "projects": "Projects Section",
    }
    for section, max_points in section_weights.items():
        found = _has_section(resume_text, SECTION_PATTERNS[section])
        _add_check(
            checks,
            label=section_labels[section],
            points=max_points if found else 0,
            max_points=max_points,
            detail="Detected in resume." if found else "Not clearly detected.",
        )

    bullet_count = _count_resume_bullets(resume_text)
    action_verb_count = sum(len(re.findall(rf"\b{verb}\b", lower_text)) for verb in ACTION_VERBS)
    measurable_count = len(
        re.findall(
            r"(\d+%|\$\s?\d+|\b\d+\s*(users|customers|clients|projects|hours|weeks|months|years|revenue|sales|team|people|tickets|reports)\b)",
            lower_text,
        )
    )

    formatting_points = 0
    formatting_notes = []
    if 300 <= word_count <= 1200:
        formatting_points += 4
        formatting_notes.append("ATS-friendly resume length")
    elif word_count >= 160:
        formatting_points += 2
        formatting_notes.append("usable resume length")
    if bullet_count >= 5:
        formatting_points += 4
        formatting_notes.append("bullet structure")
    elif action_verb_count >= 6:
        formatting_points += 3
        formatting_notes.append("action-oriented wording")
    if measurable_count >= 3:
        formatting_points += 4
        formatting_notes.append("measurable achievements")
    elif measurable_count >= 1:
        formatting_points += 2
        formatting_notes.append("some measurable outcomes")
    if len(resume_text) > 900:
        formatting_points += 3
        formatting_notes.append("readable extracted text")

    _add_check(
        checks,
        label="ATS Formatting Signals",
        points=formatting_points,
        max_points=15,
        detail=", ".join(formatting_notes) if formatting_notes else "Needs clearer text structure and measurable bullets.",
    )

    keyword_points = round(max(0, min(keyword_match_percentage, 100)) * 0.25, 1)
    skill_points = round(max(0, min(skills_coverage_percentage, 100)) * 0.10, 1)
    _add_check(
        checks,
        label="JD Keyword Alignment",
        points=keyword_points,
        max_points=25,
        detail=f"{keyword_match_percentage}% of extracted JD keywords matched.",
    )
    _add_check(
        checks,
        label="JD Skills Coverage",
        points=skill_points,
        max_points=10,
        detail=f"{skills_coverage_percentage}% of detected JD skills matched.",
    )

    score = round(sum(check["points"] for check in checks))

    for check in checks:
        ratio = check["points"] / check["max_points"] if check["max_points"] else 0
        if ratio >= 0.8:
            strengths.append(check["label"])
        elif ratio < 0.5:
            weaknesses.append(check["label"])

    return {
        "score": int(max(0, min(score, 100))),
        "checks": checks,
        "strengths": strengths,
        "weaknesses": weaknesses,
        "signals": {
            "word_count": word_count,
            "bullet_count": bullet_count,
            "action_verb_count": action_verb_count,
            "measurable_count": measurable_count,
        },
    }


def _has_section(text, patterns):
    return any(re.search(pattern, text, flags=re.I | re.M) for pattern in patterns)


def _count_resume_bullets(text):
    bullet_lines = 0
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith(("-", "*", "•", "·", "◦")):
            bullet_lines += 1
    return bullet_lines


def _add_check(checks, label, points, max_points, detail):
    status = "pass" if points >= max_points * 0.75 else "warn" if points > 0 else "fail"
    checks.append(
        {
            "label": label,
            "points": round(points, 1),
            "max_points": max_points,
            "status": status,
            "detail": detail,
        }
    )
