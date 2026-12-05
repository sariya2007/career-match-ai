
import streamlit as st
from pathlib import Path

st.set_page_config(
    page_title="CareerMatch AI",
    page_icon="✦",
    layout="wide"
)

# Load external CSS
css = Path("style.css").read_text(encoding="utf-8")
st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)

# Session state
if "analyzed" not in st.session_state:
    st.session_state.analyzed = False

if "approved" not in st.session_state:
    st.session_state.approved = False

# Sample data for frontend preview
internships = [
    {
        "title": "Data Science Intern",
        "company": "Data Labs",
        "location": "Remote",
        "score": 90,
        "description": "Work with datasets and support predictive analytics projects.",
        "skills": ["Python", "Pandas", "NumPy"],
        "gaps": ["SQL", "Advanced Machine Learning"]
    },
    {
        "title": "AI / ML Intern",
        "company": "AI Solutions",
        "location": "Remote",
        "score": 85,
        "description": "Assist with machine learning and AI development projects.",
        "skills": ["Python", "Pandas"],
        "gaps": ["Machine Learning"]
    },
    {
        "title": "Data Analyst Intern",
        "company": "Tech Analytics",
        "location": "Remote",
        "score": 75,
        "description": "Analyze data and create useful business reports.",
        "skills": ["Python", "Pandas"],
        "gaps": ["SQL", "Excel"]
    },
    {
        "title": "Python Developer Intern",
        "company": "Software Hub",
        "location": "Karachi",
        "score": 60,
        "description": "Build backend applications using Python.",
        "skills": ["Python"],
        "gaps": ["FastAPI", "Git", "APIs"]
    }
]

# Sidebar
with st.sidebar:

    st.markdown("""
    <div class="brand">Career<span>Match</span> AI</div>
    <div class="sidebar-caption">CAREER INTELLIGENCE PLATFORM</div>
    """, unsafe_allow_html=True)

    st.divider()

    st.markdown("### Student Profile")

    education = st.text_input("Education", placeholder="Intermediate")
    skills_input = st.text_input("Skills", placeholder="Python, Pandas, SQL")
    interest = st.text_input("Career Interest", placeholder="AI / Data Science")

    preference = st.selectbox(
        "Work Preference",
        ["Remote", "Karachi", "Any"]
    )

    analyze = st.button("✦  Analyze My Profile", use_container_width=True)

    st.divider()

    st.caption("DEMO PREVIEW")
    st.caption("Live AI connection will be added after API setup.")

# Hero
st.markdown("""
<div class="hero">
    <div class="hero-orb"></div>
    <div class="hero-kicker">✦ YOUR PERSONAL CAREER INTELLIGENCE</div>
    <h1>Find opportunities.<br>Build your future.</h1>
    <p>
        Discover internships that match your education, skills and ambitions.
        Understand your strengths, identify skill gaps and explore your next
        career opportunity with CareerMatch AI.
    </p>
</div>
""", unsafe_allow_html=True)

# Workflow
st.markdown('<div class="section-heading">Agent Workflow</div>', unsafe_allow_html=True)
st.markdown('<div class="section-caption">How CareerMatch AI processes your profile.</div>', unsafe_allow_html=True)

st.markdown("""
<div class="workflow">
    <span class="workflow-step">01 · Input</span>
    <span class="workflow-arrow">→</span>
    <span class="workflow-step">02 · Analysis</span>
    <span class="workflow-arrow">→</span>
    <span class="workflow-step">03 · Search</span>
    <span class="workflow-arrow">→</span>
    <span class="workflow-step">04 · Matching</span>
    <span class="workflow-arrow">→</span>
    <span class="workflow-step">05 · Ranking</span>
    <span class="workflow-arrow">→</span>
    <span class="workflow-step">06 · Approval</span>
</div>
""", unsafe_allow_html=True)

# Handle input
if analyze:

    if not education.strip() or not skills_input.strip() or not interest.strip():
        st.warning("Complete your profile before continuing.")
    else:
        st.session_state.analyzed = True
        st.session_state.approved = False

        st.session_state.profile = {
            "education": education,
            "skills": [x.strip() for x in skills_input.split(",") if x.strip()],
            "interest": interest,
            "preference": preference
        }

# Main dashboard
if st.session_state.analyzed:

    profile = st.session_state.profile

    available = [
        x for x in internships
        if profile["preference"] == "Any"
        or x["location"] == profile["preference"]
    ]

    if not available:
        available = internships

    best = available[0]

    st.markdown('<div class="section-heading">Your Dashboard</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-caption">Your career overview and internship discovery results.</div>', unsafe_allow_html=True)

    c1, c2, c3, c4 = st.columns(4)

    stats = [
        ("OPPORTUNITIES", len(available)),
        ("TOP SAMPLE MATCH", f'{best["score"]}%'),
        ("YOUR SKILLS", len(profile["skills"])),
        ("PROFILE STATUS", "READY")
    ]

    for col, (label, value) in zip([c1, c2, c3, c4], stats):
        with col:
            st.markdown(f"""
            <div class="stat-card">
                <div class="stat-label">{label}</div>
                <div class="stat-value">{value}</div>
            </div>
            """, unsafe_allow_html=True)

    # Student profile
    st.markdown('<div class="section-heading">Student Overview</div>', unsafe_allow_html=True)

    p1, p2 = st.columns(2)

    with p1:
        st.markdown(f"""
        <div class="panel">
            <div class="panel-label">EDUCATION</div>
            <div class="panel-value">{profile["education"]}</div>
            <br>
            <div class="panel-label">CAREER INTEREST</div>
            <div class="panel-value">{profile["interest"]}</div>
            <br>
            <div class="panel-label">PREFERENCE</div>
            <div class="panel-value">{profile["preference"]}</div>
        </div>
        """, unsafe_allow_html=True)

    with p2:
        tags = "".join(f'<span class="skill">{x}</span>' for x in profile["skills"])

        st.markdown(f"""
        <div class="panel">
            <div class="panel-label">YOUR SKILLS</div>
            <br>
            {tags}
            <br><br>
            <p style="color:#9296ac;font-size:12px;">
                Skills entered in your student profile.
            </p>
        </div>
        """, unsafe_allow_html=True)

    # Recommendation
    st.markdown('<div class="section-heading">Recommended Opportunity</div>', unsafe_allow_html=True)

    r1, r2 = st.columns([2, 1])

    with r1:
        st.markdown(f"""
        <div class="recommendation">
            <span class="pill">✦ TOP SAMPLE RECOMMENDATION</span>
            <h2>{best["title"]}</h2>
            <p>{best["company"]} · {best["location"]}</p>
            <p>{best["description"]}</p>
        </div>
        """, unsafe_allow_html=True)

    with r2:
        st.markdown(f"""
        <div class="match-score">
            <strong>{best["score"]}%</strong>
            <small>ILLUSTRATIVE MATCH SCORE</small>
            <br>
            <p style="color:#9296ac;font-size:11px;">
                Example score for UI demonstration.
            </p>
        </div>
        """, unsafe_allow_html=True)

    # Skill comparison
    s1, s2 = st.columns(2)

    with s1:
        st.markdown('<div class="section-heading">Matching Skills</div>', unsafe_allow_html=True)
        tags = "".join(f'<span class="skill">{x}</span>' for x in best["skills"])
        st.markdown(f'<div class="panel">{tags}</div>', unsafe_allow_html=True)

    with s2:
        st.markdown('<div class="section-heading">Skills to Improve</div>', unsafe_allow_html=True)
        tags = "".join(f'<span class="skill">{x}</span>' for x in best["gaps"])
        st.markdown(f'<div class="panel">{tags}</div>', unsafe_allow_html=True)

    # Other internships
    st.markdown('<div class="section-heading">Explore Internships</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-caption">Other opportunities in the sample dataset.</div>', unsafe_allow_html=True)

    for item in available:

        x, y = st.columns([4, 1])

        with x:
            st.markdown(f"""
            <div class="internship-card">
                <h3>{item["title"]}</h3>
                <p>{item["company"]} · {item["location"]}</p>
            </div>
            """, unsafe_allow_html=True)

        with y:
            st.markdown(f"""
            <div class="internship-card" style="text-align:center;">
                <h3 style="color:#b99aff;font-size:22px;">
                    {item["score"]}%
                </h3>
                <p>MATCH</p>
            </div>
            """, unsafe_allow_html=True)

    # Human approval
    st.markdown('<div class="section-heading">Human Approval</div>', unsafe_allow_html=True)

    st.markdown("""
    <div class="approval-card">
        <h3>Review before proceeding</h3>
        <p>
            Your AI agent has prepared a recommendation.
            You control the final decision. Review the opportunity
            before choosing to proceed.
        </p>
    </div>
    """, unsafe_allow_html=True)

    a, b = st.columns(2)

    with a:
        if st.button("✓ Approve Recommendation", use_container_width=True):
            st.session_state.approved = True

    with b:
        if st.button("Review Again", use_container_width=True):
            st.session_state.approved = False
            st.info("Review the available opportunities before deciding.")

    if st.session_state.approved:
        st.markdown("""
        <div class="success-card">
            <h2>✓ Decision Confirmed</h2>
            <p>Your recommendation has been approved.</p>
            <p>Demo confirmation only. No internship application was submitted.</p>
        </div>
        """, unsafe_allow_html=True)

    st.caption("Demo mode: recommendations and match scores are illustrative, not live AI results.")

else:

    st.markdown("""
    <div class="panel" style="text-align:center;padding:55px 20px;">
        <div style="font-size:38px;color:#a987ff;">✦</div>
        <h2 style="color:white;">Welcome to your career dashboard.</h2>
        <p style="color:#9296ac;font-size:13px;">
            Enter your details in the sidebar and start exploring
            your career opportunities.
        </p>
    </div>
    """, unsafe_allow_html=True)

# Footer
st.markdown("""
<div class="footer">
    CAREERMATCH AI · STUDENT CAREER INTELLIGENCE · AI AGENT SYSTEM
</div>
""", unsafe_allow_html=True)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)