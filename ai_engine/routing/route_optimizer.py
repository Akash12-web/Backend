import math
from google import genai
from config.api_keys import GEMINI_API_KEY

########################################################
# 🚀 GEMINI CLIENT
########################################################

client = genai.Client(api_key=GEMINI_API_KEY)

# 🌍 Earth radius (km)
EARTH_RADIUS = 6371


########################################################
# 🔥 DISTANCE CALCULATION (HAVERSINE)
########################################################
def calculate_distance(a, b):
    """
    Calculate distance between two coordinates

    Args:
        a -> (lat, lng)
        b -> (lat, lng)
    """

    lat1, lon1 = a
    lat2, lon2 = b

    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)

    x = (
        math.sin(dlat / 2) ** 2
        + math.cos(math.radians(lat1))
        * math.cos(math.radians(lat2))
        * math.sin(dlon / 2) ** 2
    )

    return 2 * EARTH_RADIUS * math.atan2(
        math.sqrt(x),
        math.sqrt(1 - x)
    )


########################################################
# 🚀 ROUTE OPTIMIZATION
########################################################
def optimize_route(places, start=None):
    """
    Nearest Neighbor Route Optimization
    """

    if not places:
        return []

    ####################################################
    # ✅ FILTER VALID PLACES
    ####################################################
    valid_places = [
        p for p in places
        if p.get("lat") is not None
        and p.get("lng") is not None
    ]

    if not valid_places:
        return []

    ####################################################
    # 🚀 STARTING POINT
    ####################################################
    unvisited = valid_places.copy()
    route = []

    if start and "lat" in start and "lng" in start:
        current = start
    else:
        current = {
            "lat": unvisited[0]["lat"],
            "lng": unvisited[0]["lng"]
        }

    ####################################################
    # 🚀 NEAREST NEIGHBOR
    ####################################################
    while unvisited:

        next_place = min(
            unvisited,
            key=lambda p: calculate_distance(
                (current["lat"], current["lng"]),
                (p["lat"], p["lng"])
            )
        )

        route.append(next_place)
        unvisited.remove(next_place)
        current = next_place

    return route


########################################################
# 🚗 SELF DRIVING COST
########################################################
def calculate_car_cost(distance_km):
    """
    Fuel-based self-driving estimation
    """

    mileage = 10          # km/l
    petrol_price = 105    # ₹

    fuel_needed = distance_km / mileage
    cost = fuel_needed * petrol_price

    return round(cost)


########################################################
# 🚀 GEMINI TRANSPORT COST ESTIMATION
########################################################
def get_transport_costs_from_gemini(location, distance_km):
    """
    Fetch approximate Indian bus/train fare
    using Gemini
    """

    prompt = f"""
You are an Indian travel pricing expert.

Estimate realistic public transport prices for:

Location: {location}
Distance: {round(distance_km)} km

Return ONLY valid JSON.

Example:
{{
  "bus_cost": 350,
  "train_cost": 220
}}

Rules:
- No markdown
- No explanation
- Only JSON
"""

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )

        text = response.text.strip()

        ################################################
        # 🔥 CLEAN JSON
        ################################################
        text = text.replace("```json", "")
        text = text.replace("```", "")
        text = text.strip()

        import json

        data = json.loads(text)

        return {
            "bus_cost": int(data.get("bus_cost", distance_km * 2)),
            "train_cost": int(data.get("train_cost", distance_km * 1.5))
        }

    except Exception as e:
        print("❌ Gemini Transport Error:", str(e))

        ################################################
        # 🔥 FALLBACK
        ################################################
        return {
            "bus_cost": int(distance_km * 2),
            "train_cost": int(distance_km * 1.5)
        }


########################################################
# 🚀 MAIN TRAVEL CALCULATOR
########################################################
def calculate_travel_cost_and_time(
    user_loc,
    place,
    mode="car",
    location_name="India"
):
    """
    Calculate:
    - distance
    - ETA
    - cost
    """

    ####################################################
    # 🔴 VALIDATION
    ####################################################
    if not user_loc or not place:
        return {}

    if place.get("lat") is None or place.get("lng") is None:
        return {}

    ####################################################
    # 🚀 DISTANCE
    ####################################################
    distance = calculate_distance(
        (user_loc["lat"], user_loc["lng"]),
        (place["lat"], place["lng"])
    )

    ####################################################
    # 🚀 SPEED MAP
    ####################################################
    speed_map = {
        "car": 40,
        "bus": 30,
        "train": 60
    }

    speed = speed_map.get(mode, 40)

    eta_minutes = (distance / speed) * 60

    ####################################################
    # 🚀 COST CALCULATION
    ####################################################
    if mode == "car":

        # ✅ REAL fuel calculation
        cost = calculate_car_cost(distance)

    else:

        ################################################
        # 🔥 GEMINI COST ESTIMATION
        ################################################
        transport = get_transport_costs_from_gemini(
            location_name,
            distance
        )

        if mode == "bus":
            cost = transport["bus_cost"]

        elif mode == "train":
            cost = transport["train_cost"]

        else:
            cost = 0

    ####################################################
    # ✅ FINAL RESPONSE
    ####################################################
    return {
        "mode": mode,
        "distance_km": round(distance, 2),
        "eta_minutes": round(eta_minutes),
        "cost_rs": round(cost)
    }