# ai_engine/ranking/ranking_engine.py

def rank_places(places):
    """
    Rank based on rating + similarity safely
    """

    for p in places:
        rating = p.get("rating", 3.5)
        similarity = p.get("similarity", 0.5)

        # ✅ safe score
        p["score"] = (rating * 0.6) + (similarity * 0.4)

    return sorted(places, key=lambda x: x.get("score", 0), reverse=True)