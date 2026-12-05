from uuid import uuid4
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from agent import agent


# Project folder
BASE_DIR = Path(__file__).resolve().parent


# FastAPI app
app = FastAPI(
    title="CareerMatch AI",
    description="AI Student Career and Internship Matching Agent",
    version="1.0.0"
)


# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"]
)


# Serve frontend files
app.mount(
    "/static",
    StaticFiles(directory=BASE_DIR),
    name="static"
)


# -----------------------------
# Request Models
# -----------------------------

class StudentProfile(BaseModel):
    education: str
    skills: list[str] = Field(min_length=1)
    interest: str
    preference: str


class ApprovalRequest(BaseModel):
    recommendation_id: str


# Store recommendations temporarily
recommendations = {}


# -----------------------------
# Frontend
# -----------------------------

@app.get("/")
def frontend():
    return FileResponse(
        str(BASE_DIR / "index.html")
    )


# -----------------------------
# API Home
# -----------------------------

@app.get("/api")
def api_home():
    return {
        "message": "CareerMatch AI API is running",
        "status": "success"
    }


# -----------------------------
# Health Check
# -----------------------------

@app.get("/health")
def health():
    return {
        "status": "healthy"
    }


# -----------------------------
# Recommendation Endpoint
# -----------------------------

@app.post("/recommend")
def recommend(profile: StudentProfile):

    initial_state = {
        "education": profile.education,
        "skills": profile.skills,
        "interest": profile.interest,
        "preference": profile.preference,

        "profile_summary": "",
        "internships": [],
        "matches": [],
        "best_match": {},
        "skill_gaps": [],
        "final_response": ""
    }

    try:

        result = agent.invoke(initial_state)

        recommendation_id = str(uuid4())

        recommendations[recommendation_id] = {
            "approved": False,
            "best_match": result.get(
                "best_match",
                {}
            )
        }

        return {
            "recommendation_id": recommendation_id,

            "profile_summary": result.get(
                "profile_summary",
                ""
            ),

            "matches": result.get(
                "matches",
                []
            ),

            "best_match": result.get(
                "best_match",
                {}
            ),

            "skill_gaps": result.get(
                "skill_gaps",
                []
            ),

            "final_response": result.get(
                "final_response",
                ""
            ),

            "approved": False
        }

    except Exception as error:

        raise HTTPException(
            status_code=502,
            detail=f"AI recommendation failed: {str(error)}"
        )


# -----------------------------
# Human Approval
# -----------------------------

@app.post("/approve")
def approve(request: ApprovalRequest):

    recommendation_id = request.recommendation_id

    if recommendation_id not in recommendations:

        raise HTTPException(
            status_code=404,
            detail="Recommendation not found. Generate it again."
        )

    recommendations[recommendation_id]["approved"] = True

    return {
        "status": "success",
        "approved": True,
        "message": (
            "Student approved the recommendation. "
            "No application was submitted."
        )
    }