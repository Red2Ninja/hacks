console.log("TrustLens content script loaded ✅");

/* ---------------- VIDEO DETECTION ---------------- */

function detectVideo() {
    const video = document.querySelector("video");
    return !!video;
}

/* ---------------- FRAME CAPTURE + FINGERPRINT ---------------- */

async function captureFrames() {

    const video = document.querySelector("video");

    if (!video) {
        return { error: "No video found ❌" };
    }

    if (!video.videoWidth || !video.videoHeight) {
        return { error: "Video not ready yet ⏳" };
    }

    const canvas = document.createElement("canvas");
    const ctx = canvas.getContext("2d");

    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;

    const timestamps = [1, 3, 5];   // MVP sampling strategy
    const hashes = [];

    for (let t of timestamps) {

        try {

            video.currentTime = t;

            await new Promise(resolve => {
                video.onseeked = resolve;
            });

            ctx.drawImage(video, 0, 0);

            const frameData = canvas.toDataURL("image/jpeg");

            const hash = await generateHash(frameData);

            hashes.push(hash);

        } catch (err) {
            console.log("Frame capture error:", err);
        }
    }

    if (hashes.length === 0) {
        return { error: "Fingerprint generation failed ❌" };
    }

    const fingerprint = hashes.join("-");

    console.log("Fingerprint Generated ✅", fingerprint);

    return { fingerprint };
}

/* ---------------- MESSAGE LISTENER ---------------- */

chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {

    /* VIDEO CHECK */
    if (request.action === "CHECK_VIDEO") {

        sendResponse({ videoFound: detectVideo() });
    }

    /* FINGERPRINT GENERATION */
    if (request.action === "GENERATE_FINGERPRINT") {

        captureFrames().then(result => {
            sendResponse(result);
        });

        return true;  // REQUIRED for async response
    }
});
