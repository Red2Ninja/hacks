const statusDiv = document.getElementById("status");

let currentFingerprint = null;   // ✅ GLOBAL STORAGE 🔥


/* ---------------- ANALYZE BUTTON ---------------- */
document.getElementById("checkBtn").addEventListener("click", async () => {

    statusDiv.innerText = "Analyzing video... 🤖";

    const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });

    // ✅ Small delay → prevents renderer race conditions
    await new Promise(r => setTimeout(r, 300));

    chrome.tabs.sendMessage(
        tab.id,
        { action: "GENERATE_FINGERPRINT" },

        async (response) => {

            // ✅ CRITICAL FIX 🔥🔥🔥
            if (chrome.runtime.lastError) {

                console.log("Messaging error:", chrome.runtime.lastError);

                statusDiv.innerText = "Reload page & try again 🔄";

                return;
            }

            if (!response) {
                statusDiv.innerText = "No video detected 🎥";
                return;
            }

            if (response.error) {
                statusDiv.innerText = response.error;
                return;
            }

            currentFingerprint = response.fingerprint;

            statusDiv.innerText = "Running trust analysis... 🧠";

            const result = await fetch("http://127.0.0.1:8000/analyze", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    fingerprint: currentFingerprint,

                    // TEMP MOCK SCORE
                    ai_score: 78
                })
            });

            const data = await result.json();

            updateUI(data);
        }
    );
});



/* ---------------- VOTING BUTTONS ---------------- */

document.getElementById("misleadBtn").onclick = () => sendVote("misleading");
document.getElementById("authBtn").onclick = () => sendVote("authentic");


async function sendVote(type) {

    if (!currentFingerprint) {
        statusDiv.innerText = "Analyze video first ";
        return;
    }

    statusDiv.innerText = "Submitting vote... 👥";

    const result = await fetch("http://127.0.0.1:8000/vote", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
            fingerprint: currentFingerprint,
            vote_type: type
        })
    });

    const data = await result.json();

    statusDiv.innerText = `
Vote Recorded ✅

 Misleading: ${data.votes.misleading}
 Authentic: ${data.votes.authentic}
`;
}

function updateTrustBar(score) {

    const fill = document.getElementById("trustFill");
    const level = document.getElementById("trustLevel");

    fill.style.width = `${score}%`;

    if (score < 40) {

        fill.style.background = "linear-gradient(90deg, #e53935, #ff6f60)";
        fill.style.boxShadow = "0 0 14px rgba(229,57,53,0.7)";

        level.style.color = "#ff6f60";
    }
    else if (score < 75) {

        fill.style.background = "linear-gradient(90deg, #fbc02d, #fff176)";
        fill.style.boxShadow = "0 0 14px rgba(251,192,45,0.7)";

        level.style.color = "#fff176";
    }
    else {

        fill.style.background = "linear-gradient(90deg, #43a047, #66bb6a)";
        fill.style.boxShadow = "0 0 14px rgba(67,160,71,0.7)";

        level.style.color = "#66bb6a";
    }
}




/* ---------------- UI HELPER ---------------- */

function updateUI(data) {

    const scoreEl = document.getElementById("scoreValue");
    const levelEl = document.getElementById("trustLevel");
    const misleadEl = document.getElementById("misleadCount");
    const authEl = document.getElementById("authCount");

    if (!scoreEl || !levelEl || !misleadEl || !authEl) {

        console.error("UI elements missing ❌");
        return;
    }

    scoreEl.innerText = data.trust_score;
    levelEl.innerText = data.trust_level;

    misleadEl.innerText = data.votes.misleading;
    authEl.innerText = data.votes.authentic;

    updateTrustBar(data.trust_score);
}
