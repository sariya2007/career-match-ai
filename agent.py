import json
import os
from pathlib import Path
from typing import Any, Dict, List, TypedDict

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langgraph.graph import END, StateGraph

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

API_KEY = os.getenv("GROQ_API_KEY")
if not API_KEY:
    raise RuntimeError(
        "GROQ_API_KEY is missing. Create a .env file and add your key."
    )

llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0.2,
    api_key=API_KEY,
)


class CareerState(TypedDict, total=False):
    education: str
    skills: List[str]
    interest: str
    preference: str
    profile_summary: str
    internships: List[Dict[str, Any]]
    matches: List[Dict[str, Any]]
    best_match: Dict[str, Any]
    skill_gaps: List[str]
    final_response: str


def analyze_profile(state: CareerState):
    prompt = f"""
You are a student career guidance assistant.
Analyze this student profile:
Education: {state.get("education", "")}
Skills: {", ".join(state.get("skills", []))}
Career interest: {state.get("interest", "")}
Work preference: {state.get("preference", "")}

Write a short, clear career profile summary. Mention strengths,
career direction, and suitable internship types. Do not invent
qualifications, experience, or skills.
"""
    response = llm.invoke(prompt)
    return {"profile_summary": str(response.content)}


def search_internships(state: CareerState):
    data_path = BASE_DIR / "internships.json"
    with data_path.open("r", encoding="utf-8") as file:
        all_internships = json.load(file)

    preference = state.get("preference", "Any").strip().lower()
    if preference in ("any", "any location"):
        available = all_internships
    else:
        available = [
            job for job in all_internships
            if job.get("location", "").strip().lower() == preference
        ]

    return {"internships": available}


def match_skills(state: CareerState):
    student_skills = {
        skill.strip().casefold()
        for skill in state.get("skills", [])
        if skill.strip()
    }
    interest = state.get("interest", "").strip().casefold()
    results = []

    for job in state.get("internships", []):
        required = job.get("skills", [])
        matched = [
            skill for skill in required
            if skill.strip().casefold() in student_skills
        ]
        missing = [
            skill for skill in required
            if skill.strip().casefold() not in student_skills
        ]
        score = round(len(matched) / len(required) * 100) if required else 0

        job_interest = job.get("interest", "").strip().casefold()
        if interest and job_interest and job_interest == interest:
            score = min(score + 10, 100)

        results.append({
            **job,
            "match_score": score,
            "matched_skills": matched,
            "missing_skills": missing,
        })

    results.sort(key=lambda item: item["match_score"], reverse=True)
    best = results[0] if results else {}
    return {
        "matches": results,
        "best_match": best,
        "skill_gaps": best.get("missing_skills", []),
    }


def make_recommendation(state: CareerState):
    best = state.get("best_match", {})
    if not best:
        message = (
            "No sample internships matched this location. "
            "Try Any Location or update your preference."
        )
    else:
        message = (
            f"Your strongest sample match is {best.get('title', 'Internship')} "
            f"at {best.get('company', 'Company')}. The calculated skill match "
            f"score is {best.get('match_score', 0)}%. Review the requirements "
            "before deciding."
        )
    return {"final_response": message}


workflow = StateGraph(CareerState)
workflow.add_node("profile_analysis", analyze_profile)
workflow.add_node("internship_search", search_internships)
workflow.add_node("skill_matching", match_skills)
workflow.add_node("recommendation", make_recommendation)
workflow.set_entry_point("profile_analysis")
workflow.add_edge("profile_analysis", "internship_search")
workflow.add_edge("internship_search", "skill_matching")
workflow.add_edge("skill_matching", "recommendation")
workflow.add_edge("recommendation", END)

agent = workflow.compile()
