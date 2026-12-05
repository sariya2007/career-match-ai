from pathlib import Path
from uuid import uuid4

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from agent import agent

BASE_DIR = Path(__file__).resolve().parent

app = FastAPI(
    title="CareerMatch AI",
    description="AI Student Career and Internship Matching Agent",
    version="1.1.0",
)

# The frontend is served by this same API, so broad CORS access is unnecessary.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:8000", "http://localhost:8000"],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


class StudentProfile(BaseModel):
    education: str = Field(min_length=1, max_length=150)
    skills: list[str] = Field(min_length=1, max_length=30)
    interest: str = Field(min_length=1, max_length=100)
    preference: str = Field(min_length=1, max_length=50)


class ApprovalRequest(BaseModel):
    recommendation_id: str
    selected_index: int = Field(ge=0)


# In-memory storage is suitable for this classroom demo only.
recommendations: dict[str, dict] = {}


@app.get("/")
def frontend():
    return FileResponse(BASE_DIR / "index.html")


@app.get("/static/style.css")
def frontend_css():
    return FileResponse(BASE_DIR / "style.css", media_type="text/css")


@app.get("/static/script.js")
def frontend_js():
    return FileResponse(BASE_DIR / "script.js", media_type="application/javascript")


@app.get("/api")
def api_home():
    return {"message": "CareerMatch AI API is running", "status": "success"}


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/recommend")
def recommend(profile: StudentProfile):
    initial_state = {
        "education": profile.education.strip(),
        "skills": [skill.strip() for skill in profile.skills if skill.strip()],
        "interest": profile.interest.strip(),
        "preference": profile.preference.strip(),
        "profile_summary": "",
        "internships": [],
        "matches": [],
        "best_match": {},
        "skill_gaps": [],
        "final_response": "",
    }

    if not initial_state["skills"]:
        raise HTTPException(status_code=422, detail="Enter at least one skill.")

    try:
        result = agent.invoke(initial_state)
    except Exception as error:
        raise HTTPException(
            status_code=502,
            detail="AI recommendation failed. Check the server configuration and API key.",
        ) from error

    matches = result.get("matches", [])
    recommendation_id = str(uuid4())

    recommendations[recommendation_id] = {
        "approved": False,
        "matches": matches,
        "selected_index": None,
    }

    return {
        "recommendation_id": recommendation_id,
        "profile_summary": result.get("profile_summary", ""),
        "matches": matches,
        "best_match": result.get("best_match", {}),
        "skill_gaps": result.get("skill_gaps", []),
        "final_response": result.get("final_response", ""),
        "approved": False,
    }


@app.post("/approve")
def approve(request: ApprovalRequest):
    record = recommendations.get(request.recommendation_id)

    if record is None:
        raise HTTPException(
            status_code=404,
            detail="Recommendation not found. Generate it again.",
        )

    if request.selected_index >= len(record["matches"]):
        raise HTTPException(
            status_code=400,
            detail="Selected internship is not part of this recommendation.",
        )

    selected = record["matches"][request.selected_index]
    record["approved"] = True
    record["selected_index"] = request.selected_index

    return {
        "status": "success",
        "approved": True,
        "selected_internship": {
            "title": selected.get("title", ""),
            "company": selected.get("company", ""),
        },
        "message": "Your selected recommendation was approved. No application was submitted.",
    }
