import re

from sklearn.feature_extraction.text import CountVectorizer, ENGLISH_STOP_WORDS

try:
    from nltk.stem import PorterStemmer
except Exception:
    PorterStemmer = None


CUSTOM_STOP_WORDS = {
    "ability",
    "able",
    "applicant",
    "candidate",
    "company",
    "description",
    "duties",
    "etc",
    "excellent",
    "experience",
    "familiar",
    "including",
    "job",
    "knowledge",
    "minimum",
    "preferred",
    "qualification",
    "qualifications",
    "required",
    "requirement",
    "requirements",
    "responsibilities",
    "responsibility",
    "role",
    "strong",
    "team",
    "using",
    "work",
    "working",
    "years",
}

STOP_WORDS = sorted(set(ENGLISH_STOP_WORDS).union(CUSTOM_STOP_WORDS))
TOKEN_PATTERN = r"(?u)\b[a-z][a-z0-9+#.]{1,}\b"
STEMMER = PorterStemmer() if PorterStemmer else None

SPECIAL_REPLACEMENTS = {
    "c++": "cplusplus",
    "c#": "csharp",
    ".net": "dotnet",
    "node.js": "nodejs",
    "react.js": "reactjs",
    "vue.js": "vuejs",
    "next.js": "nextjs",
    "ci/cd": "ci cd",
    "power bi": "powerbi",
}

CANONICAL_KEYWORDS = {
    "api": "API",
    "apis": "APIs",
    "aws": "AWS",
    "azure": "Azure",
    "ci cd": "CI/CD",
    "cplusplus": "C++",
    "csharp": "C#",
    "css": "CSS",
    "devops": "DevOps",
    "docker": "Docker",
    "dotnet": ".NET",
    "etl": "ETL",
    "excel": "Excel",
    "figma": "Figma",
    "flask": "Flask",
    "gcp": "GCP",
    "git": "Git",
    "graphql": "GraphQL",
    "html": "HTML",
    "java": "Java",
    "javascript": "JavaScript",
    "jira": "Jira",
    "kubernetes": "Kubernetes",
    "linux": "Linux",
    "machine learning": "Machine Learning",
    "mongodb": "MongoDB",
    "mysql": "MySQL",
    "nextjs": "Next.js",
    "nodejs": "Node.js",
    "nosql": "NoSQL",
    "postgresql": "PostgreSQL",
    "powerbi": "Power BI",
    "python": "Python",
    "react": "React",
    "reactjs": "React",
    "rest": "REST",
    "saas": "SaaS",
    "sql": "SQL",
    "tableau": "Tableau",
    "typescript": "TypeScript",
    "ui": "UI",
    "ux": "UX",
    "vuejs": "Vue.js",
}

IMPORTANT_SHORT_TERMS = {"ai", "bi", "go", "r", "ui", "ux"}
GENERIC_TERMS = {
    "communication",
    "collaboration",
    "cross functional",
    "fast paced",
    "high quality",
    "problem solving",
    "written verbal",
}


def analyze_keyword_match(resume_text, job_description, max_keywords=35):
    keyword_items = extract_keywords(job_description, max_keywords=max_keywords)
    resume_normalized = normalize_text(resume_text)
    resume_tokens = set(_tokens(resume_normalized))
    resume_stems = {_stem(token) for token in resume_tokens}

    matched = []
    missing = []
    total_weight = 0
    matched_weight = 0

    for item in keyword_items:
        total_weight += item["weight"]
        if _keyword_present(item["normalized"], resume_normalized, resume_tokens, resume_stems):
            matched.append(item["display"])
            matched_weight += item["weight"]
        else:
            missing.append(item["display"])

    match_percentage = round((matched_weight / total_weight) * 100) if total_weight else 0

    return {
        "match_percentage": int(match_percentage),
        "matched_keywords": matched,
        "missing_keywords": missing,
        "all_keywords": [item["display"] for item in keyword_items],
    }


def extract_keywords(job_description, max_keywords=35):
    normalized = normalize_text(job_description)
    if not normalized:
        return []

    vectorizer = CountVectorizer(
        lowercase=False,
        ngram_range=(1, 2),
        max_features=120,
        stop_words=STOP_WORDS,
        token_pattern=TOKEN_PATTERN,
    )

    try:
        matrix = vectorizer.fit_transform([normalized])
    except ValueError:
        return []

    terms = vectorizer.get_feature_names_out()
    frequencies = matrix.toarray()[0]
    candidates = []

    for term, frequency in zip(terms, frequencies):
        term = term.strip()
        if not _is_useful_term(term):
            continue
        is_phrase = " " in term
        weight = float(frequency) * (1.35 if is_phrase else 1.0)
        if _looks_like_tool_or_skill(term):
            weight += 1.0
        candidates.append(
            {
                "normalized": term,
                "display": canonicalize_keyword(term),
                "weight": round(weight, 2),
            }
        )

    candidates.sort(key=lambda item: (item["weight"], len(item["normalized"])), reverse=True)
    selected = []
    seen = set()
    for candidate in candidates:
        normalized_key = candidate["normalized"]
        display_key = candidate["display"].lower()
        if display_key in seen:
            continue
        if _is_redundant_keyword(normalized_key, selected):
            continue
        selected.append(candidate)
        seen.add(display_key)
        if len(selected) >= max_keywords:
            break

    return selected


def normalize_text(text):
    normalized = text.lower()
    for source, target in SPECIAL_REPLACEMENTS.items():
        normalized = normalized.replace(source, target)
    normalized = re.sub(r"[/_,:;|(){}\[\]\n\r\t]", " ", normalized)
    normalized = re.sub(r"[^a-z0-9+#.\s-]", " ", normalized)
    normalized = normalized.replace("-", " ")
    normalized = re.sub(r"\s+", " ", normalized).strip()
    return normalized


def canonicalize_keyword(term):
    if term in CANONICAL_KEYWORDS:
        return CANONICAL_KEYWORDS[term]
    words = term.split()
    return " ".join(CANONICAL_KEYWORDS.get(word, word.capitalize()) for word in words)


def _tokens(text):
    return re.findall(TOKEN_PATTERN, text)


def _keyword_present(keyword, normalized_text, resume_tokens, resume_stems):
    if " " in keyword:
        return re.search(rf"(?<![a-z0-9]){re.escape(keyword)}(?![a-z0-9])", normalized_text) is not None
    if keyword in resume_tokens:
        return True
    return _stem(keyword) in resume_stems


def _stem(token):
    if not STEMMER:
        return token
    return STEMMER.stem(token)


def _is_useful_term(term):
    if term in GENERIC_TERMS:
        return False
    tokens = term.split()
    if any(token in CUSTOM_STOP_WORDS for token in tokens):
        return False
    if len(tokens) == 1 and len(tokens[0]) < 3 and tokens[0] not in IMPORTANT_SHORT_TERMS:
        return False
    if any(token.isdigit() for token in tokens):
        return False
    return True


def _looks_like_tool_or_skill(term):
    skill_hints = {
        "agile",
        "analytics",
        "api",
        "aws",
        "azure",
        "cloud",
        "data",
        "database",
        "devops",
        "docker",
        "excel",
        "flask",
        "git",
        "javascript",
        "kubernetes",
        "learning",
        "python",
        "react",
        "sql",
        "tableau",
        "testing",
    }
    return any(token in skill_hints for token in term.split())


def _is_redundant_keyword(term, selected):
    term_tokens = set(term.split())
    for item in selected:
        selected_tokens = set(item["normalized"].split())
        if term_tokens == selected_tokens:
            return True
        if len(term_tokens) == 1 and term_tokens.issubset(selected_tokens):
            return True
    return False
