import re


def generate_feedback(ats_result, keyword_result, skills_result, resume_text, job_description):
    suggestions = []
    strengths = _build_strengths(ats_result, keyword_result, skills_result)

    missing_skills = skills_result.get("missing_skills", [])
    missing_keywords = keyword_result.get("missing_keywords", [])
    keyword_score = keyword_result.get("match_percentage", 0)
    skills_score = skills_result.get("coverage_percentage", 0)
    ats_checks = ats_result.get("checks", [])
    signals = ats_result.get("signals", {})

    if missing_skills:
        suggestions.append(
            {
                "priority": "High",
                "category": "Skills",
                "title": "Add relevant missing skills",
                "message": "Work these JD skills into your skills, experience, or project bullets where they are truthful: "
                + ", ".join(missing_skills[:10])
                + ".",
            }
        )

    if keyword_score < 65 and missing_keywords:
        suggestions.append(
            {
                "priority": "High",
                "category": "Keywords",
                "title": "Mirror important JD language",
                "message": "The resume misses several role-specific keywords. Add exact terms such as "
                + ", ".join(missing_keywords[:8])
                + " in natural context.",
            }
        )

    for check in ats_checks:
        if check["status"] == "fail" and check["label"] in {
            "Skills Section",
            "Education Section",
            "Experience Section",
            "Projects Section",
        }:
            suggestions.append(
                {
                    "priority": "Medium",
                    "category": "Structure",
                    "title": f"Create a clear {check['label'].lower()}",
                    "message": "Use a simple heading and concise bullets so ATS parsers can identify this section reliably.",
                }
            )

    if signals.get("measurable_count", 0) < 3:
        suggestions.append(
            {
                "priority": "Medium",
                "category": "Impact",
                "title": "Include measurable achievements",
                "message": "Rewrite responsibility-based bullets into outcomes with numbers, percentages, time saved, revenue, users, or quality improvements.",
            }
        )

    if signals.get("bullet_count", 0) < 5:
        suggestions.append(
            {
                "priority": "Medium",
                "category": "Formatting",
                "title": "Improve scan-friendly formatting",
                "message": "Use consistent bullet points under experience and projects. Keep each bullet focused on action, tool, and business result.",
            }
        )

    if _projects_need_more_detail(resume_text):
        suggestions.append(
            {
                "priority": "Medium",
                "category": "Projects",
                "title": "Strengthen project descriptions",
                "message": "For each project, include the problem, tools used, your contribution, and measurable outcome.",
            }
        )

    if _jd_mentions_certifications(job_description) and not _resume_mentions_certifications(resume_text):
        suggestions.append(
            {
                "priority": "Low",
                "category": "Certifications",
                "title": "Add relevant certifications",
                "message": "The JD appears to value certifications. Add current certifications or in-progress credentials that support the role.",
            }
        )

    if skills_score >= 75 and keyword_score >= 75 and ats_result.get("score", 0) >= 80:
        suggestions.append(
            {
                "priority": "Low",
                "category": "Polish",
                "title": "Fine-tune for the hiring team",
                "message": "The resume is well aligned. Tighten the summary and top bullets around the role's highest-impact responsibilities.",
            }
        )

    return {
        "strengths": strengths[:6],
        "suggestions": _dedupe_suggestions(suggestions)[:8],
    }


def _build_strengths(ats_result, keyword_result, skills_result):
    strengths = []
    passed_checks = [check["label"] for check in ats_result.get("checks", []) if check["status"] == "pass"]
    if "Contact Information" in passed_checks:
        strengths.append("Contact details are easy for recruiters and ATS tools to find.")
    if "Skills Section" in passed_checks:
        strengths.append("A dedicated skills section is present.")
    if "Experience Section" in passed_checks:
        strengths.append("Professional experience is clearly represented.")
    if keyword_result.get("match_percentage", 0) >= 70:
        strengths.append("The resume uses a strong share of the job description's keywords.")
    if skills_result.get("coverage_percentage", 0) >= 70:
        strengths.append("Detected skills align well with the role requirements.")
    if ats_result.get("signals", {}).get("measurable_count", 0) >= 3:
        strengths.append("Several bullets include measurable outcomes.")
    if not strengths:
        strengths.append("The resume has enough readable text to generate targeted improvements.")
    return strengths


def _projects_need_more_detail(resume_text):
    lower_text = resume_text.lower()
    has_project_section = "project" in lower_text
    has_tools_or_metrics = bool(re.search(r"\b(tech stack|tools|built with|using|users|%|\d+x|reduced|increased)\b", lower_text))
    return has_project_section and not has_tools_or_metrics


def _jd_mentions_certifications(job_description):
    return bool(
        re.search(
            r"\b(certification|certified|aws certified|pmp|scrum master|cissp|security\+|azure certified)\b",
            job_description,
            re.I,
        )
    )


def _resume_mentions_certifications(resume_text):
    return bool(re.search(r"\b(certification|certified|certificate|credential)\b", resume_text, re.I))


def _dedupe_suggestions(suggestions):
    seen = set()
    unique = []
    for suggestion in suggestions:
        key = (suggestion["category"], suggestion["title"])
        if key in seen:
            continue
        seen.add(key)
        unique.append(suggestion)
    priority_order = {"High": 0, "Medium": 1, "Low": 2}
    unique.sort(key=lambda item: priority_order.get(item["priority"], 3))
    return unique
