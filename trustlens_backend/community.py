def update_votes(video_record, vote_type):

    if vote_type not in video_record["votes"]:
        return video_record

    video_record["votes"][vote_type] += 1

    return video_record


def compute_community_score(votes):

    impact = (votes["authentic"] - votes["misleading"]) * 2

    return impact
