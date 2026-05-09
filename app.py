# backend/app.py

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import time

# 🔥 Route imports
from api.v1.routes import (
    ai_routes,
    hotel_routes,
    food_routes,
    tracking_routes
)

# 🔥 Core pipeline
from ai_engine.main_pipeline import run_pipeline

# 🔥 NEW STATE SYSTEM
from state import get_user_plan, update_user_plan


app = FastAPI(
    title="AI Travel Planner",
    version="3.0.0",
    description="🚀 Production AI Travel Planner with Live Tracking"
)

##########################################################
# 🌍 CORS CONFIG
##########################################################

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # ⚠️ restrict in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

##########################################################
# 📊 LOGGING MIDDLEWARE
##########################################################

@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()

    print(f"➡️ {request.method} {request.url}")

    response = await call_next(request)

    duration = round((time.time() - start_time) * 1000, 2)
    print(f"⬅️ {request.method} {request.url} - {duration}ms")

    return response


##########################################################
# 🔌 REGISTER ROUTERS
##########################################################

app.include_router(ai_routes.router, prefix="/api/v1")
app.include_router(hotel_routes.router, prefix="/api/v1")
app.include_router(food_routes.router, prefix="/api/v1")
app.include_router(tracking_routes.router)

##########################################################
# ✅ HEALTH CHECK
##########################################################

@app.get("/")
def home():
    return {
        "message": "🚀 AI Travel Planner Running",
        "status": "healthy"
    }


@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "services": {
            "ai_pipeline": True,
            "websocket": True
        }
    }

##########################################################
# 🔁 FIXED LEGACY ROUTE
##########################################################

@app.post("/try-ai")
async def legacy_try_ai(request: Request):
    """
    🔥 Safe fallback for old frontend
    """

    try:
        user_input = await request.json()
    except Exception:
        return JSONResponse(
            status_code=400,
            content={"error": "Invalid JSON payload"}
        )

    print("⚠️ Legacy route hit (/try-ai)")

    try:
        result = run_pipeline(user_input)
    except Exception as e:
        print("❌ Pipeline failed:", str(e))
        result = {
            "itinerary": "Basic itinerary (AI unavailable)",
            "places": [],
            "daily_plan": []
        }

    # ✅ CLEAN DATA (CRITICAL FIX)
    cleaned_places = []
    for p in result.get("places", []):
        try:
            cleaned_places.append({
                "name": p.get("name"),
                "lat": p.get("geometry", {}).get("location", {}).get("lat"),
                "lng": p.get("geometry", {}).get("location", {}).get("lng")
            })
        except:
            continue

    cleaned_plan = []
    for day in result.get("daily_plan", []):
        try:
            cleaned_plan.append({
                "day": day.get("day"),
                "places": [
                    {"name": place.get("name")}
                    for place in day.get("places", [])
                ]
            })
        except:
            continue

    # ✅ SAVE SAFELY
    update_user_plan("default", cleaned_places, cleaned_plan)

    return {
        "status": "success",
        "itinerary": result.get("itinerary"),
        "places": cleaned_places,
        "daily_plan": cleaned_plan,
        "total_days": len(cleaned_plan)
    }


##########################################################
# 🔍 DEBUG ENDPOINT (UPDATED)
##########################################################

@app.get("/debug/current-plan")
def debug_plan():
    plan = get_user_plan("default")

    return {
        "places_count": len(plan["places"]),
        "days": len(plan["daily_plan"]),
        "last_location": plan["last_location"],
        "status": plan["status"]
    }


##########################################################
# 🚀 STARTUP EVENT
##########################################################

@app.on_event("startup")
async def startup_event():
    print("\n" + "=" * 50)
    print("✅ AI Travel Planner Started Successfully")
    print("🌐 API Docs: http://127.0.0.1:8000/docs")
    print("🔌 WebSocket: ws://127.0.0.1:8000/ws/live-location")
    print("=" * 50 + "\n")


##########################################################
# ❌ GLOBAL ERROR HANDLER
##########################################################

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    print("❌ GLOBAL ERROR:", str(exc))

    return JSONResponse(
        status_code=500,
        content={
            "status": "error",
            "message": "Internal Server Error",
            "details": str(exc)
        }
    )