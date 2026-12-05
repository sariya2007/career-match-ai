const API_URL = "";

let currentRecommendationId = null;
let selectedInternship = null;


// -----------------------------
// Elements
// -----------------------------

const form = document.getElementById("profileForm");

const internshipList =
    document.getElementById("internshipList");

const approveBtn =
    document.getElementById("approveBtn");

const message =
    document.getElementById("message");

const approvalMessage =
    document.getElementById("approvalMessage");


// -----------------------------
// Escape HTML
// -----------------------------

function escapeHTML(value) {

    if (value === null || value === undefined) {
        return "";
    }

    return String(value)
        .replaceAll("&", "&amp;")
        .replaceAll("<", "&lt;")
        .replaceAll(">", "&gt;")
        .replaceAll('"', "&quot;")
        .replaceAll("'", "&#039;");
}


// -----------------------------
// Show message
// -----------------------------

function showMessage(text, isError = false) {

    message.textContent = text;

    message.className =
        isError
            ? "message error"
            : "message success";
}


// -----------------------------
// Render internships
// -----------------------------

function renderInternships(matches) {

    if (!matches || matches.length === 0) {

        internshipList.innerHTML = `
            <div class="empty-state">
                <div>!</div>
                <h4>No internships found</h4>
                <p>
                    Try changing your location
                    preference or skills.
                </p>
            </div>
        `;

        return;
    }


    internshipList.innerHTML =
        matches.map((job, index) => {

            const skills =
                job.skills
                    .map(
                        skill =>
                            `<span>${escapeHTML(skill)}</span>`
                    )
                    .join("");


            const matched =
                (job.matched_skills || [])
                    .map(
                        skill =>
                            `<span class="matched">
                                ${escapeHTML(skill)}
                            </span>`
                    )
                    .join("");


            return `
                <div
                    class="internship-card"
                    data-index="${index}"
                >

                    <div class="internship-top">

                        <div>

                            <span class="company">
                                ${escapeHTML(job.company)}
                            </span>

                            <h4>
                                ${escapeHTML(job.title)}
                            </h4>

                        </div>

                        <div class="score">
                            ${job.match_score}%
                        </div>

                    </div>


                    <p class="description">
                        ${escapeHTML(job.description)}
                    </p>


                    <div class="job-info">

                        <span>
                            Location:
                            ${escapeHTML(job.location)}
                        </span>

                    </div>


                    <div class="job-skills">
                        ${skills}
                    </div>


                    ${
                        matched
                            ? `
                                <div class="matched-skills">
                                    <small>
                                        Your matched skills
                                    </small>
                                    ${matched}
                                </div>
                            `
                            : ""
                    }


                    <button
                        class="select-job"
                        onclick="selectInternship(${index})"
                    >
                        Select Opportunity
                    </button>

                </div>
            `;

        }).join("");
}


// -----------------------------
// Select internship
// -----------------------------

window.selectInternship = function(index) {

    const cards =
        document.querySelectorAll(
            ".internship-card"
        );

    cards.forEach(card => {
        card.classList.remove("selected");
    });


    const selectedCard = cards[index];

    if (selectedCard) {
        selectedCard.classList.add("selected");
    }


    selectedInternship =
        window.latestMatches[index];


    approveBtn.disabled = false;

    approvalMessage.textContent =
        `Selected: ${selectedInternship.title} at ${selectedInternship.company}`;
};


// -----------------------------
// Show AI insights
// -----------------------------

function showInsights(result) {

    const matches =
        result.matches || [];

    const best =
        result.best_match || {};

    const gaps =
        result.skill_gaps || [];


    // Stats

    document.getElementById(
        "opportunityCount"
    ).textContent = matches.length;


    document.getElementById(
        "bestScore"
    ).textContent =
        best.match_score !== undefined
            ? `${best.match_score}%`
            : "—";


    document.getElementById(
        "gapCount"
    ).textContent = gaps.length;


    // Profile summary

    document.getElementById(
        "profileSummary"
    ).innerHTML = `

        <div class="summary-icon">
            ✦
        </div>

        <h4>
            AI Profile Analysis
        </h4>

        <p>
            ${escapeHTML(
                result.profile_summary ||
                "No profile summary available."
            )}
        </p>

    `;


    // Matched skills

    const matched =
        best.matched_skills || [];


    document.getElementById(
        "matchedSkills"
    ).innerHTML = matched.length

        ? matched
            .map(
                skill =>
                    `<span class="skill matched">
                        ${escapeHTML(skill)}
                    </span>`
            )
            .join("")

        : `<span class="muted">
                No matched skills yet
           </span>`;


    // Skill gaps

    document.getElementById(
        "skillGaps"
    ).innerHTML = gaps.length

        ? gaps
            .map(
                skill =>
                    `<span class="skill gap">
                        ${escapeHTML(skill)}
                    </span>`
            )
            .join("")

        : `<span class="muted">
                No major skill gaps
           </span>`;
}


// -----------------------------
// Submit profile
// -----------------------------

form.addEventListener(
    "submit",
    async function(event) {

        event.preventDefault();


        const education =
            document
                .getElementById("education")
                .value
                .trim();


        const skills =
            document
                .getElementById("skills")
                .value
                .split(",")
                .map(skill => skill.trim())
                .filter(Boolean);


        const interest =
            document
                .getElementById("interest")
                .value;


        const preference =
            document
                .getElementById("preference")
                .value;


        if (!education ||
            skills.length === 0 ||
            !interest ||
            !preference) {

            showMessage(
                "Please complete all profile fields.",
                true
            );

            return;
        }


        const analyzeBtn =
            document.getElementById(
                "analyzeBtn"
            );


        analyzeBtn.disabled = true;

        analyzeBtn.textContent =
            "AI Agent Analyzing...";


        showMessage(
            "Analyzing your profile..."
        );


        approvalBtnReset();


        try {

            const response =
                await fetch(
                    `${API_URL}/recommend`,
                    {
                        method: "POST",

                        headers: {
                            "Content-Type":
                                "application/json"
                        },

                        body: JSON.stringify({
                            education,
                            skills,
                            interest,
                            preference
                        })
                    }
                );


            const result =
                await response.json();


            if (!response.ok) {

                throw new Error(
                    result.detail ||
                    "Recommendation failed."
                );
            }


            currentRecommendationId =
                result.recommendation_id;


            window.latestMatches =
                result.matches || [];


            renderInternships(
                result.matches || []
            );


            showInsights(result);


            showMessage(
                "Career analysis completed successfully."
            );


        } catch (error) {

            console.error(error);


            showMessage(
                error.message ||
                "Something went wrong.",
                true
            );

        } finally {

            analyzeBtn.disabled = false;

            analyzeBtn.textContent =
                "Analyze My Career";
        }

    }
);


// -----------------------------
// Reset approval
// -----------------------------

function approvalBtnReset() {

    selectedInternship = null;

    approveBtn.disabled = true;

    approvalMessage.textContent = "";

}


// -----------------------------
// Approve recommendation
// -----------------------------

approveBtn.addEventListener(
    "click",
    async function() {

        if (!currentRecommendationId) {

            approvalMessage.textContent =
                "Please generate a recommendation first.";

            return;
        }


        if (!selectedInternship) {

            approvalMessage.textContent =
                "Please select an internship first.";

            return;
        }


        approveBtn.disabled = true;

        approveBtn.textContent =
            "Approving...";


        try {

            const response =
                await fetch(
                    `${API_URL}/approve`,
                    {
                        method: "POST",

                        headers: {
                            "Content-Type":
                                "application/json"
                        },

                        body: JSON.stringify({
                            recommendation_id:
                                currentRecommendationId
                        })
                    }
                );


            const result =
                await response.json();


            if (!response.ok) {

                throw new Error(
                    result.detail ||
                    "Approval failed."
                );
            }


            approvalMessage.innerHTML = `
                <strong>Recommendation Approved</strong><br>
                ${escapeHTML(result.message)}
            `;


            approveBtn.textContent =
                "Approved";


        } catch (error) {

            approvalMessage.textContent =
                error.message ||
                "Approval failed.";


            approveBtn.disabled = false;

            approveBtn.textContent =
                "Approve Recommendation";
        }

    }
);