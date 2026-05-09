# ai_engine/context/context_reranker.py

def rerank_with_context(places):
    """
    Boost popular places safely
    """

    for p in places:
        popularity = p.get("user_ratings_total", 0)

        # ✅ safe context score
        p["score"] = p.get("score", 0) + (popularity / 10000)

    return sorted(places, key=lambda x: x.get("score", 0), reverse=True)