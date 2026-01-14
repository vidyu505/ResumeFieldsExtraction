import re
import spacy
import json
from pathlib import Path


nlp = spacy.load("en_core_web_sm")

BASE_DIR = Path(__file__).resolve().parent  # app/services


EMAIL_RE = r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-z]{2,}"
PHONE_RE = r"\+?\d[\d -]{8,}\d"
EXPERIENCE_RE = r"(\d+(\.\d+)?\+?\s*(years?|yrs?))"
DATE_RE = re.compile(r"(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec|\d{4})", re.I)



def load_skills():
    filepath = BASE_DIR.parent / "skills.json"  # app/skills.json
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)
    
SKILL_KEYWORDS = load_skills()

def normalize(text: str) -> str:
    return re.sub(r"[^a-z0-9+.# ]", " ", text.lower())

def extract_grouped_skills(text: str) -> dict:
    text = normalize(text)

    found = {category: [] for category in SKILL_KEYWORDS}

    for category, skills in SKILL_KEYWORDS.items():
        for skill in skills:
            pattern = rf"\b{re.escape(skill)}\b"
            if re.search(pattern, text):
                if skill not in found[category]:
                    found[category].append(skill)

    # Remove empty categories
    found = {k: v for k, v in found.items() if v}

    return found

def structure_experience(lines: list[str]) -> dict:
    experience = {}
    current_company = None

    for line in lines:
        if not line:
            continue

        # Bullet point
        if line.startswith("•"):
            if current_company:
                experience[current_company]["details"].append(line.lstrip("• ").strip())
            continue

        # Role / duration line
        if DATE_RE.search(line):
            if current_company:
                experience[current_company]["title"] = line
            continue

        # Company name
        current_company = line
        experience[current_company] = {
            "title": None,
            "details": []
        }

    return experience


    

def parse_resume(text: str):
    doc = nlp(text)

    result = {
        "name": None,
        "email": None,
        "phone": None,
        "skills": {},
        "education": [],
        "experience": []
    }

    # Name (first PERSON entity)
    for ent in doc.ents:
        if ent.label_ == "PERSON":
            result["name"] = ent.text
            break

    # Email / phone
    email_match = re.search(EMAIL_RE, text)
    phone_match = re.search(PHONE_RE, text)

    if email_match:
        result["email"] = email_match.group()
    if phone_match:
        result["phone"] = phone_match.group()

    # Skills
    text_lower = text.lower()
    result["skills"] = extract_grouped_skills(text)

    # Education lines
    for line in text.splitlines():
        if any(word in line.lower() for word in ["b.tech", "bachelor", "master", "phd", "degree"]):
            result["education"].append(line.strip())



    # Experience extraction

    lines = text.splitlines()
    in_experience_section = False
    experience_lines = []

    for line in lines:
        line_lower = line.lower()

        if any(h in line_lower for h in ["experience", "work experience", "employment"]):
            in_experience_section = True
            continue

        if in_experience_section and any(h in line_lower for h in ["education", "skills", "projects", "certifications"]):
            in_experience_section = False

        if in_experience_section and len(line.strip()) > 5:
            experience_lines.append(line.strip())

    result["experience"] = structure_experience(experience_lines)

    return result
