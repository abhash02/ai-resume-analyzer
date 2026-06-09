from analyzer.keyword_matcher import normalize_text


SKILL_CATALOG = [
    {"name": "Python", "category": "Programming", "aliases": ["python"]},
    {"name": "Java", "category": "Programming", "aliases": ["java"]},
    {"name": "JavaScript", "category": "Programming", "aliases": ["javascript", "js"]},
    {"name": "TypeScript", "category": "Programming", "aliases": ["typescript", "ts"]},
    {"name": "C++", "category": "Programming", "aliases": ["c++"]},
    {"name": "C#", "category": "Programming", "aliases": ["c#"]},
    {"name": "Go", "category": "Programming", "aliases": ["go", "golang"]},
    {"name": "R", "category": "Programming", "aliases": ["r programming", " r "]},
    {"name": "SQL", "category": "Databases", "aliases": ["sql"]},
    {"name": "MySQL", "category": "Databases", "aliases": ["mysql"]},
    {"name": "PostgreSQL", "category": "Databases", "aliases": ["postgresql", "postgres"]},
    {"name": "MongoDB", "category": "Databases", "aliases": ["mongodb", "mongo"]},
    {"name": "NoSQL", "category": "Databases", "aliases": ["nosql"]},
    {"name": "Redis", "category": "Databases", "aliases": ["redis"]},
    {"name": "React", "category": "Web", "aliases": ["react", "react.js", "reactjs"]},
    {"name": "Angular", "category": "Web", "aliases": ["angular"]},
    {"name": "Vue.js", "category": "Web", "aliases": ["vue", "vue.js", "vuejs"]},
    {"name": "Node.js", "category": "Web", "aliases": ["node.js", "nodejs", "node"]},
    {"name": "Express.js", "category": "Web", "aliases": ["express.js", "expressjs", "express"]},
    {"name": "Django", "category": "Web", "aliases": ["django"]},
    {"name": "Flask", "category": "Web", "aliases": ["flask"]},
    {"name": "FastAPI", "category": "Web", "aliases": ["fastapi"]},
    {"name": "HTML", "category": "Web", "aliases": ["html", "html5"]},
    {"name": "CSS", "category": "Web", "aliases": ["css", "css3"]},
    {"name": "Bootstrap", "category": "Web", "aliases": ["bootstrap"]},
    {"name": "REST APIs", "category": "Web", "aliases": ["rest api", "rest apis", "restful api", "api development"]},
    {"name": "GraphQL", "category": "Web", "aliases": ["graphql"]},
    {"name": "Machine Learning", "category": "Data & AI", "aliases": ["machine learning", "ml"]},
    {"name": "Deep Learning", "category": "Data & AI", "aliases": ["deep learning"]},
    {"name": "NLP", "category": "Data & AI", "aliases": ["nlp", "natural language processing"]},
    {"name": "Computer Vision", "category": "Data & AI", "aliases": ["computer vision"]},
    {"name": "Pandas", "category": "Data & AI", "aliases": ["pandas"]},
    {"name": "NumPy", "category": "Data & AI", "aliases": ["numpy"]},
    {"name": "Scikit-learn", "category": "Data & AI", "aliases": ["scikit learn", "scikit-learn", "sklearn"]},
    {"name": "TensorFlow", "category": "Data & AI", "aliases": ["tensorflow"]},
    {"name": "PyTorch", "category": "Data & AI", "aliases": ["pytorch"]},
    {"name": "Data Analysis", "category": "Data & AI", "aliases": ["data analysis", "data analytics"]},
    {"name": "Data Visualization", "category": "Data & AI", "aliases": ["data visualization", "visualization"]},
    {"name": "Power BI", "category": "BI & Reporting", "aliases": ["power bi", "powerbi"]},
    {"name": "Tableau", "category": "BI & Reporting", "aliases": ["tableau"]},
    {"name": "Excel", "category": "BI & Reporting", "aliases": ["excel", "advanced excel"]},
    {"name": "AWS", "category": "Cloud", "aliases": ["aws", "amazon web services"]},
    {"name": "Azure", "category": "Cloud", "aliases": ["azure", "microsoft azure"]},
    {"name": "Google Cloud", "category": "Cloud", "aliases": ["gcp", "google cloud"]},
    {"name": "Docker", "category": "DevOps", "aliases": ["docker"]},
    {"name": "Kubernetes", "category": "DevOps", "aliases": ["kubernetes", "k8s"]},
    {"name": "Git", "category": "DevOps", "aliases": ["git", "github", "gitlab"]},
    {"name": "CI/CD", "category": "DevOps", "aliases": ["ci/cd", "ci cd", "continuous integration", "continuous deployment"]},
    {"name": "Jenkins", "category": "DevOps", "aliases": ["jenkins"]},
    {"name": "Linux", "category": "DevOps", "aliases": ["linux"]},
    {"name": "Terraform", "category": "DevOps", "aliases": ["terraform"]},
    {"name": "Unit Testing", "category": "Quality", "aliases": ["unit testing", "unit tests"]},
    {"name": "Automation Testing", "category": "Quality", "aliases": ["automation testing", "test automation", "selenium"]},
    {"name": "Agile", "category": "Project & Product", "aliases": ["agile"]},
    {"name": "Scrum", "category": "Project & Product", "aliases": ["scrum"]},
    {"name": "Jira", "category": "Project & Product", "aliases": ["jira"]},
    {"name": "Product Management", "category": "Project & Product", "aliases": ["product management"]},
    {"name": "Project Management", "category": "Project & Product", "aliases": ["project management"]},
    {"name": "Cybersecurity", "category": "Security", "aliases": ["cybersecurity", "cyber security"]},
    {"name": "Network Security", "category": "Security", "aliases": ["network security"]},
    {"name": "OAuth", "category": "Security", "aliases": ["oauth", "oauth2"]},
    {"name": "Figma", "category": "Design", "aliases": ["figma"]},
    {"name": "UI/UX", "category": "Design", "aliases": ["ui ux", "ui/ux", "user experience", "user interface"]},
    {"name": "Communication", "category": "Professional", "aliases": ["communication", "verbal communication", "written communication"]},
    {"name": "Leadership", "category": "Professional", "aliases": ["leadership", "team leadership"]},
    {"name": "Stakeholder Management", "category": "Professional", "aliases": ["stakeholder management", "stakeholders"]},
]

SKILL_CATEGORY = {skill["name"]: skill["category"] for skill in SKILL_CATALOG}


def detect_missing_skills(resume_text, job_description):
    resume_skills = detect_skills(resume_text)
    jd_skills = detect_skills(job_description)
    matched_skills = sorted(resume_skills.intersection(jd_skills), key=str.lower)
    missing_skills = sorted(jd_skills.difference(resume_skills), key=str.lower)
    coverage_percentage = round((len(matched_skills) / len(jd_skills)) * 100) if jd_skills else 0

    coverage_by_category = []
    categories = sorted({SKILL_CATEGORY[skill] for skill in jd_skills})
    for category in categories:
        jd_category_skills = {skill for skill in jd_skills if SKILL_CATEGORY[skill] == category}
        matched_count = len(jd_category_skills.intersection(matched_skills))
        missing_count = len(jd_category_skills.difference(matched_skills))
        total = len(jd_category_skills)
        coverage_by_category.append(
            {
                "category": category,
                "matched": matched_count,
                "missing": missing_count,
                "total": total,
                "percentage": round((matched_count / total) * 100) if total else 0,
            }
        )

    return {
        "resume_skills": sorted(resume_skills, key=str.lower),
        "jd_skills": sorted(jd_skills, key=str.lower),
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "coverage_percentage": int(coverage_percentage),
        "coverage_by_category": coverage_by_category,
    }


def detect_skills(text):
    normalized = f" {normalize_text(text)} "
    detected = set()
    for skill in SKILL_CATALOG:
        for alias in skill["aliases"]:
            alias_normalized = normalize_text(alias).strip()
            if not alias_normalized:
                continue
            if f" {alias_normalized} " in normalized:
                detected.add(skill["name"])
                break
    return detected
