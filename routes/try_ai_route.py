from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import List
from ai_engine.main_pipeline import run_pipeline
from state import CURRENT_PLAN

router = APIRouter()


# ✅ Request Model (PRODUCTION LEVEL)
class Request(BaseModel):
    location: str = Field(..., example="Hyderabad")
    interests: List[str] = Field(..., example=["food", "tourist places"])
    budget: float = Field(..., example=5000)
    days: int = Field(..., gt=0, le=10, example=2)  # 🔥 validation added


@router.post("/try-ai")
def try_ai(req: Request):
    try:
        data = req.dict()

        # 🔥 Convert interests list → string (important for embeddings)
        data["interests"] = ", ".join(req.interests)

        # 🔥 Safety fallback
        data["days"] = req.days if req.days else 1

        print("Incoming Request:", data)

        # 🚀 Run AI pipeline
        result = run_pipeline(data)

        # 🔴 Handle empty API response
        if not result or not result.get("places"):
            raise HTTPException(
                status_code=404,
                detail="No places found. Check location or API keys."
            )

        # 🔥 Store globally for WebSocket + AI Replanning
        CURRENT_PLAN["places"] = result.get("places", [])
        CURRENT_PLAN["daily_plan"] = result.get("daily_plan", [])
        CURRENT_PLAN["itinerary"] = result.get("itinerary", "")
        CURRENT_PLAN["days"] = req.days
        CURRENT_PLAN["location"] = req.location

        print("Stored CURRENT_PLAN:", CURRENT_PLAN)

        # ✅ Response for frontend (MAP + UI READY)
        return {
            "status": "success",
            "itinerary": result.get("itinerary", ""),
            "places": result.get("places", []),
            "daily_plan": result.get("daily_plan", []),
            "total_days": req.days
        }

    except Exception as e:
        print("❌ ERROR in /try-ai:", str(e))

        raise HTTPException(
            status_code=500,
            detail="Internal Server Error in AI pipeline"
        )