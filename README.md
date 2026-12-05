# CareerMatch AI

CareerMatch AI is a student career and internship matching demo built with **Python, FastAPI, LangGraph, Groq, and a simple HTML/CSS/JavaScript frontend**.

## Features

- Collects a student's education, skills, career interest, and work-location preference.
- Uses a Groq language model to create a short student profile summary.
- Loads internship examples from `internships.json`.
- Calculates a skill-match percentage and identifies missing skills.
- Ranks matching internships and shows the strongest sample match.
- Includes a human-in-the-loop approval step. The selected internship is recorded as approved, but **no real application is submitted**.

## Project structure

```text
career-match-ai/
├── agent.py           # LangGraph workflow and matching logic
├── api.py             # FastAPI endpoints and frontend routes
├── app.py             # Optional Streamlit sample-data preview
├── index.html         # Main web interface
├── style.css          # Frontend styling
├── script.js          # Frontend API calls and interactions
├── internships.json   # Sample internship dataset
├── requirements.txt   # Python dependencies
├── .env.example       # Environment-variable template
└── .gitignore
```

## Requirements

- Python 3.10 or newer
- A Groq API key
- Internet connection for the Groq API and Google Fonts

## Setup on Windows (PowerShell)

1. Clone the repository and open its folder in VS Code.

```powershell
git clone https://github.com/sariya2007/career-match-ai.git
cd career-match-ai
```

2. Create and activate a virtual environment.

```powershell
python -m venv venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\venv\Scripts\Activate.ps1
```

3. Install dependencies.

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

4. Create a local `.env` file by copying the example.

```powershell
Copy-Item .env.example .env
```

Open `.env` and replace the placeholder with your own Groq API key:

```env
GROQ_API_KEY=your_groq_api_key_here
```

**Keep the real API key private. Do not upload `.env` to GitHub or share the key in screenshots.**

5. Start the FastAPI application from the project folder.

```powershell
uvicorn api:app --reload
```

6. Open the application:

- Web interface: http://127.0.0.1:8000/
- API health check: http://127.0.0.1:8000/health
- Interactive API documentation: http://127.0.0.1:8000/docs

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Serves the web interface |
| GET | `/api` | API status |
| GET | `/health` | Health check |
| POST | `/recommend` | Analyzes a student profile and returns ranked matches |
| POST | `/approve` | Records approval for the selected match |

The approval request includes the recommendation ID and selected internship index. The backend checks that the selected index belongs to that recommendation.

## Data and limitations

- `internships.json` contains **sample records**, not live vacancies from job websites.
- Match percentages are calculated from exact skill-name matches; they are not a guarantee of job suitability.
- The language model generates the profile summary. The internship ranking is calculated by Python code.
- Approval is stored in server memory and is cleared when the server restarts. It is a demonstration of human approval, not a job application.
- The optional Streamlit file (`app.py`) is a separate visual preview using illustrative sample data. The main AI workflow is the FastAPI app started with Uvicorn.

## Security note

The Groq key is read from the local `.env` file. The API serves only the frontend CSS and JavaScript files through its static routes; it does not expose the entire project directory.

## License

Add a license before redistributing this project.
