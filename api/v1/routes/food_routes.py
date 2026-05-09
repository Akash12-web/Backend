# backend/api/v1/routes/food_routes.py

from fastapi import APIRouter, Query
from services.recommendation.food_service import fetch_restaurants as fetch_restaurants_service

router = APIRouter()


@router.get("/restaurants")
def get_restaurants(
    location: str = Query(...),
    cuisine: str = Query("any")
):
    """
    Fetch restaurants based on location + cuisine
    """
    try:
        # ✅ Call service function (NOT itself)
        data = fetch_restaurants_service(location, cuisine)

        # ✅ Clean response (VERY IMPORTANT → avoids recursion/json issues)
        cleaned = []
        for place in data:
            try:
                cleaned.append({
                    "name": place.get("name"),
                    "rating": place.get("rating"),
                    "address": place.get("vicinity") or place.get("address"),
                    "lat": place.get("geometry", {}).get("location", {}).get("lat"),
                    "lng": place.get("geometry", {}).get("location", {}).get("lng")
                })
            except Exception:
                continue  # skip bad data safely

        return {
            "status": "success",
            "count": len(cleaned),
            "restaurants": cleaned
        }

    except Exception as e:
        print("❌ Restaurant API Error:", str(e))

        return {
            "status": "error",
            "message": "Failed to fetch restaurants",
            "details": str(e)
        }