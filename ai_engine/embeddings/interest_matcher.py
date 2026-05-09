from ai_engine.utils.similarity import cosine_similarity

def match_interests(user_emb, place_embs, places):
    scores = cosine_similarity(user_emb, place_embs)

    for i, place in enumerate(places):
        place["similarity"] = float(scores[i])

    return sorted(places, key=lambda x: x["similarity"], reverse=True)