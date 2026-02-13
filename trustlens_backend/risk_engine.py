def classify_score(score):

    if score < 40:
        return "HIGH RISK 🔴"

    elif score < 75:
        return "CAUTION 🟡"

    else:
        return "SAFE 🟢"


def fuse_scores(ai_score, community_impact):

    final_score = ai_score + community_impact

    # ✅ BOUNDED TRUST SCORE
    final_score = max(0, min(100, final_score))

    return final_score
