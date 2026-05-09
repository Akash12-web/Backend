# backend/api/v1/routes/hotel_routes.py

from fastapi import APIRouter, Query
from services.recommendation.hotel_service import get_hotels as get_hotels_service

router = APIRouter()


@router.get("/hotels")
def fetch_hotels(
    location: str = Query(...),
    budget: int = Query(3000)
):
    """
    Fetch hotels based on location + budget
    """
    try:
        # ✅ Call service layer
        data = get_hotels_service(location, budget)

        # ✅ Clean response (VERY IMPORTANT)
        cleaned = []
        for place in data:
            try:
                cleaned.append({
                    "name": place.get("name"),
                    "rating": place.get("rating"),
                    "price_level": place.get("price_level"),
                    "address": place.get("vicinity") or place.get("address"),
                    "lat": place.get("geometry", {}).get("location", {}).get("lat"),
                    "lng": place.get("geometry", {}).get("location", {}).get("lng")
                })
            except Exception:
                continue  # skip invalid entries

        return {
            "status": "success",
            "count": len(cleaned),
            "hotels": cleaned
        }

    except Exception as e:
        print("❌ Hotel API Error:", str(e))

        return {
            "status": "error",
            "message": "Failed to fetch hotels",
            "details": str(e)
        }