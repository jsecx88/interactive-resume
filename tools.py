"""Plain functions that read and search the resume data."""

import json
import re
from pathlib import Path

RESUME_PATH = Path(__file__).parent / "data" / "resume.json"


def load_resume():
    """Read the resume file. It is read on every call, so edits show up at once."""
    with open(RESUME_PATH, encoding="utf-8") as file:
        return json.load(file)


def get_profile():
    resume = load_resume()
    return {
        "name": resume["name"],
        "headline": resume["headline"],
        "contact": resume["contact"],
        "summary": resume["summary"],
        "skills": resume["skills"],
    }


def get_experience():
    return load_resume()["experience"]


def get_education():
    return load_resume()["education"]


def search_projects(keyword=""):
    keyword = keyword.lower()
    matches = []
    for project in load_resume()["projects"]:
        text = " ".join([project["name"], project["description"], *project["tech"], *project["highlights"]])
        if keyword in text.lower():
            matches.append(project)
    return matches


def search_experience(keyword=""):
    keyword = keyword.lower()
    matches = []
    for job in load_resume()["experience"]:
        text = " ".join([job["role"], job["company"], *job["highlights"]])
        if keyword in text.lower():
            matches.append(job)
    return matches


def match_skills(job_description):
    """Split the resume's skills into those a job description names and those it does not."""
    text = job_description.lower()
    mentioned = []
    not_mentioned = []
    skills = [skill for group in load_resume()["skills"].values() for skill in group]
    for skill in skills:
        # "RHEL 8/9" should also match a plain "RHEL".
        name = re.sub(r"\s+[\d/–-]+$", "", skill.lower())
        # The lookarounds stop "git" from matching inside "digital".
        if re.search(rf"(?<!\w){re.escape(name)}(?!\w)", text):
            mentioned.append(skill)
        else:
            not_mentioned.append(skill)
    return {"mentioned": mentioned, "not_mentioned": not_mentioned}
