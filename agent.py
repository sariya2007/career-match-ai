import os
import json
from typing import TypedDict, List, Dict, Any

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, END


# ==========================================
# LOAD ENVIRONMENT
# ==========================================

load_dotenv()

API_KEY = os.getenv("GROQ_API_KEY")

if not API_KEY:
    raise RuntimeError(
        "GROQ_API_KEY is missing. "
        "Please add GROQ_API_KEY to your .env file."
    )


# ==========================================
# GROQ MODEL
# ==========================================

llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0.2,
    api_key=API_KEY
)


# ==========================================
# LANGGRAPH STATE
# ==========================================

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


# ==========================================
# NODE 1
# PROFILE ANALYSIS
# ==========================================

def analyze_profile(state: CareerState):

    education = state.get("education", "")
    skills = state.get("skills", [])
    interest = state.get("interest", "")
    preference = state.get("preference", "")

    prompt = f"""
You are a student career guidance assistant.

Analyze this student profile:

Education:
{education}

Skills:
{", ".join(skills)}

Career Interest:
{interest}

Work Preference:
{preference}

Write a short and clear career profile summary.

Mention:
1. Student's current strengths
2. Career direction
3. Suitable type of internship

Do not invent qualifications or experience.
"""

    response = llm.invoke(prompt)

    return {
        "profile_summary": response.content
    }


# ==========================================
# NODE 2
# INTERNSHIP SEARCH
# ==========================================

def search_internships(state: CareerState):

    preference = state.get(
        "preference",
        "Any"
    )

    with open(
        "internships.json",
        "r",
        encoding="utf-8"
    ) as file:

        all_internships = json.load(file)


    preference = preference.lower().strip()


    if preference == "any":

        available = all_internships

    else:

        available = [
            job
            for job in all_internships
            if job.get("location", "").lower()
            == preference
        ]


    return {
        "internships": available
    }


# ==========================================
# NODE 3
# SKILL MATCHING
# ==========================================

def match_skills(state: CareerState):

    student_skills = {
        skill.strip().lower()
        for skill in state.get("skills", [])
    }


    interest = state.get(
        "interest",
        ""
    ).strip().lower()


    results = []


    for job in state.get(
        "internships",
        []
    ):

        required_skills = job.get(
            "skills",
            []
        )


        matched = [
            skill
            for skill in required_skills
            if skill.lower() in student_skills
        ]


        missing = [
            skill
            for skill in required_skills
            if skill.lower() not in student_skills
        ]


        if required_skills:

            score = round(
                (
                    len(matched)
                    /
                    len(required_skills)
                )
                * 100
            )

        else:

            score = 0


        # Interest bonus

        job_interest = job.get(
            "interest",
            ""
        ).strip().lower()


        if (
            interest
            and
            job_interest == interest
        ):

            score = min(
                score + 10,
                100
            )


        results.append({

            **job,

            "match_score": score,

            "matched_skills": matched,

            "missing_skills": missing

        })


    # Highest score first

    results.sort(
        key=lambda item:
        item["match_score"],
        reverse=True
    )


    if results:

        best = results[0]

    else:

        best = {}


    return {

        "matches": results,

        "best_match": best,

        "skill_gaps":
            best.get(
                "missing_skills",
                []
            )

    }


# ==========================================
# NODE 4
# FINAL RECOMMENDATION
# ==========================================

def make_recommendation(state: CareerState):

    best = state.get(
        "best_match",
        {}
    )


    if not best:

        message = (
            "No matching internships were found. "
            "Try another location preference "
            "or update your skills."
        )

    else:

        message = (

            f"Your strongest sample match is "
            f"{best.get('title', 'Internship')} "
            f"at "
            f"{best.get('company', 'Company')}. "

            f"Your calculated match score is "
            f"{best.get('match_score', 0)}%. "

            f"Review the required skills "
            f"before deciding."

        )


    return {

        "final_response":
            message

    }


# ==========================================
# LANGGRAPH WORKFLOW
# ==========================================

workflow = StateGraph(CareerState)


workflow.add_node(
    "profile_analysis",
    analyze_profile
)


workflow.add_node(
    "internship_search",
    search_internships
)


workflow.add_node(
    "skill_matching",
    match_skills
)


workflow.add_node(
    "recommendation",
    make_recommendation
)


# Start

workflow.set_entry_point(
    "profile_analysis"
)


# Flow

workflow.add_edge(
    "profile_analysis",
    "internship_search"
)


workflow.add_edge(
    "internship_search",
    "skill_matching"
)


workflow.add_edge(
    "skill_matching",
    "recommendation"
)


workflow.add_edge(
    "recommendation",
    END
)


# Compile

agent = workflow.compile()