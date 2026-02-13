from fastapi import FastAPI
from pydantic import BaseModel

from registry import get_registry_record
from community import update_votes, compute_community_score
from risk_engine import classify_score, fuse_scores
from registry import ensure_registry_record


# ✅ CREATE APP FIRST 🔥
app = FastAPI()


# ---------------- REQUEST MODELS ----------------

class VoteRequest(BaseModel):
    fingerprint: str
    vote_type: str


class AnalysisRequest(BaseModel):
    fingerprint: str
    ai_score: int


# ---------------- ANALYZE ENDPOINT ----------------


@app.post("/analyze")
def analyze_video(request: AnalysisRequest):

    # ✅ Ensure record exists
    video = ensure_registry_record(
        request.fingerprint,
        request.ai_score
    )

    community_impact = compute_community_score(video["votes"])

    final_score = fuse_scores(request.ai_score, community_impact)

    trust_level = classify_score(final_score)

    # ✅ Update registry live
    video["trust_score"] = final_score
    video["trust_level"] = trust_level

    return {
        "trust_score": final_score,
        "trust_level": trust_level,
        "votes": video["votes"]
    }

# ---------------- VOTE ENDPOINT ----------------

@app.post("/vote")
def submit_vote(request: VoteRequest):

    video = get_registry_record(request.fingerprint)

    if not video:
        return {"error": "Video not analyzed yet ❌"}

    update_votes(video, request.vote_type)

    return {
        "status": "Vote recorded ✅",
        "votes": video["votes"]
    }
