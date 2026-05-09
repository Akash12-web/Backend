# ai_engine/sentiment/sentiment_analyzer.py

from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

analyzer = SentimentIntensityAnalyzer()


def analyze_sentiment(places):
    """
    Enhanced sentiment analysis:
    - Safe handling (no crashes)
    - Combines reviews + rating + popularity
    - Produces normalized sentiment score
    """

    for p in places:
        try:
            # ✅ SAFE TEXT EXTRACTION
            review_text = str(p.get("reviews", "")) or p.get("description", "") or p.get("name", "")

            # ✅ VADER SENTIMENT
            score = analyzer.polarity_scores(review_text)
            compound = score.get("compound", 0)

            # ✅ ADD CONTEXT SIGNALS
            rating = p.get("rating", 3.5)          # 1–5 scale
            popularity = p.get("user_ratings_total", 0)

            # Normalize rating (0–1)
            rating_norm = rating / 5.0

            # Normalize popularity (log scale to avoid huge values)
            popularity_norm = min(1.0, (popularity / 10000))

            # ✅ FINAL SENTIMENT SCORE (HYBRID)
            final_score = (
                (compound * 0.5) +        # text sentiment
                (rating_norm * 0.3) +     # rating influence
                (popularity_norm * 0.2)   # crowd signal
            )

            # Clamp between 0–1
            final_score = max(0, min(1, final_score))

            # ✅ STORE VALUES
            p["sentiment"] = final_score
            p["sentiment_raw"] = compound

        except Exception as e:
            print("⚠️ Sentiment Error:", str(e))

            # ✅ SAFE FALLBACK
            p["sentiment"] = 0.5
            p["sentiment_raw"] = 0

    return places