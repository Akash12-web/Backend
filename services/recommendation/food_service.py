import requests
from config.api_keys import GOOGLE_API_KEY


def fetch_restaurants(location, radius=3000, cuisine=None):
    """
    Fetch restaurants using Google Places API
    """

    url = "https://maps.googleapis.com/maps/api/place/nearbysearch/json"

    query = "restaurant"
    if cuisine:
        query += f" {cuisine}"

    params = {
        "location": f"{location['lat']},{location['lng']}",
        "radius": radius,
        "keyword": query,
        "type": "restaurant",
        "key": GOOGLE_API_KEY
    }

    res = requests.get(url, params=params)
    data = res.json()

    if data.get("status") != "OK":
        print("Food API Error:", data)
        return []

    restaurants = []

    for r in data.get("results", []):
        restaurants.append({
            "name": r.get("name"),
            "rating": r.get("rating", 3.5),
            "lat": r["geometry"]["location"]["lat"],
            "lng": r["geometry"]["location"]["lng"],
            "address": r.get("vicinity"),
            "price_level": r.get("price_level", 2),
            "user_ratings_total": r.get("user_ratings_total", 0),
            "open_now": r.get("opening_hours", {}).get("open_now", None)
        })

    # 🔥 Smart Ranking
    restaurants = sorted(
        restaurants,
        key=lambda x: (x["rating"], x["user_ratings_total"]),
        reverse=True
    )

    return restaurants[:10]