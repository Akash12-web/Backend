import requests
from config.api_keys import GOOGLE_API_KEY


def get_hotels(location, budget=None, radius=5000):
    """
    Fetch hotels using Google Places Nearby Search
    """

    url = "https://maps.googleapis.com/maps/api/place/nearbysearch/json"

    params = {
        "location": f"{location['lat']},{location['lng']}",
        "radius": radius,
        "type": "lodging",
        "key": GOOGLE_API_KEY
    }

    res = requests.get(url, params=params)
    data = res.json()

    if data.get("status") != "OK":
        print("Hotel API Error:", data)
        return []

    hotels = []

    for h in data.get("results", []):
        hotel = {
            "name": h.get("name"),
            "rating": h.get("rating", 3.5),
            "lat": h["geometry"]["location"]["lat"],
            "lng": h["geometry"]["location"]["lng"],
            "address": h.get("vicinity"),
            "price_level": h.get("price_level", 2),
            "user_ratings_total": h.get("user_ratings_total", 0)
        }

        # 🔥 Budget filtering (IMPORTANT)
        if budget:
            if not is_within_budget(hotel["price_level"], budget):
                continue

        hotels.append(hotel)

    # 🔥 Sort (rating + popularity)
    hotels = sorted(
        hotels,
        key=lambda x: (x["rating"], x["user_ratings_total"]),
        reverse=True
    )

    return hotels[:10]


def is_within_budget(price_level, budget):
    """
    Google price_level: 0 (free) → 4 (very expensive)
    Map budget (₹) → price_level
    """

    if budget <= 1000:
        return price_level <= 1
    elif budget <= 3000:
        return price_level <= 2
    elif budget <= 7000:
        return price_level <= 3
    else:
        return True