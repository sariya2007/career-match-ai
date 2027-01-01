# CareerMatch AI

<p align="center"><strong>Find sample internship matches based on your skills, interests and preferences.</strong></p>
<p align="center">![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white) ![FastAPI](https://img.shields.io/badge/API-FastAPI-009688?logo=fastapi&logoColor=white) ![LangGraph](https://img.shields.io/badge/Workflow-LangGraph-1C3C3C) ![Groq](https://img.shields.io/badge/LLM-Groq-F55036)</p>

## Overview
CareerMatch AI is a student career and internship matching demo. It collects education, skills, interests and work preferences, creates an AI-assisted profile summary, and ranks sample internship records by skill overlap.

## Features
- Student profile input and summary
- Skill-match scoring and missing-skill suggestions
- Ranked recommendations from a local sample dataset
- Human approval step for a selected recommendation
- FastAPI web interface and API routes

## Important limitations
The internship data is sample data, not live vacancies. Match scores use exact skill-name matches and are not a guarantee of suitability. Approval is a demo action; it does not submit a real job application.

## Setup
```powershell
git clone https://github.com/sariya2007/career-match-ai.git
cd career-match-ai
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```
Add your Groq API key to local `.env` as `GROQ_API_KEY`, then run:
```bash
uvicorn api:app --reload
```
Open http://127.0.0.1:8000.

## Security
Never commit `.env` or expose API keys in frontend files, screenshots or public repositories.

## Repository
[Open CareerMatch AI](https://github.com/sariya2007/career-match-ai)
