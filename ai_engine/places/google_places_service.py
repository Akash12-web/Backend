# ai_engine/places/google_places_service.py

import requests
import time
from config.api_keys import GOOGLE_API_KEY

BASE_URL = "https://maps.googleapis.com/maps/api/place/textsearch/json"

# 🔥 PERFORMANCE CONFIG
MAX_RESULTS_PER_CATEGORY = 20   # limit results (IMPORTANT for speed)
REQUEST_TIMEOUT = 5


def fetch_places(location):
    categories = ["tourist attractions", "restaurants", "hotels"]
    all_places = []

    for category in categories:
        print(f"🔎 Fetching: {category} in {location}")

        params = {
            "query": f"{category} in {location}",
            "key": GOOGLE_API_KEY
        }

        results_count = 0
        page = 1

        while True:
            try:
                response = requests.get(BASE_URL, params=params, timeout=REQUEST_TIMEOUT)
                data = response.json()

                status = data.get("status")
                print(f"GOOGLE API RESPONSE ({category} - page {page}):", status)

                # ✅ HANDLE ERRORS PROPERLY
                if status == "INVALID_REQUEST":
                    print("❌ INVALID_REQUEST → Skipping this page")
                    break

                if status not in ["OK", "ZERO_RESULTS"]:
                    print("❌ ERROR:", status)
                    break

                results = data.get("results", [])

                for p in results:
                    try:
                        place = {
                            "name": p.get("name"),
                            "type": category,
                            "rating": p.get("rating", 3.5),

                            # ✅ DIRECT LAT/LNG (NO NEED GEOCODE LATER)
                            "lat": p["geometry"]["location"]["lat"],
                            "lng": p["geometry"]["location"]["lng"],

                            "description": p.get("formatted_address", ""),

                            # ✅ Extra metadata
                            "reviews": "Good place",
                            "score": p.get("rating", 3.5),
                            "user_ratings_total": p.get("user_ratings_total", 0),
                        }

                        all_places.append(place)
                        results_count += 1

                        # 🔥 STOP EARLY (SPEED BOOST)
                        if results_count >= MAX_RESULTS_PER_CATEGORY:
                            break

                    except Exception as e:
                        print("⚠️ Skipping:", str(e))

                # 🔥 STOP IF LIMIT REACHED
                if results_count >= MAX_RESULTS_PER_CATEGORY:
                    break

                # 🔥 HANDLE NEXT PAGE TOKEN PROPERLY
                next_page_token = data.get("next_page_token")

                if not next_page_token:
                    break

                # ✅ IMPORTANT FIX (THIS WAS YOUR BUG)
                time.sleep(2)  # token activation delay

                params = {
                    "pagetoken": next_page_token,
                    "key": GOOGLE_API_KEY
                }

                page += 1

            except Exception as e:
                print("❌ Request Error:", str(e))
                break

    # ✅ REMOVE DUPLICATES
    unique = {}
    for p in all_places:
        key = f"{p['name']}_{p['lat']}_{p['lng']}"
        unique[key] = p

    final_places = list(unique.values())

    print(f"✅ Total places fetched: {len(final_places)}")

    return final_places