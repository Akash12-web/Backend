import requests
import random

from config.api_keys import GOOGLE_API_KEY


########################################################
# 🍽 FETCH RESTAURANTS
########################################################
def fetch_restaurants(

    location,

    radius=3000,

    cuisine=None,

    budget=5000,

    days=3
):
    """
    Fetch restaurants dynamically using
    Google Places API
    """

    ####################################################
    # API URL
    ####################################################
    url = (
        "https://maps.googleapis.com/maps/api/"
        "place/nearbysearch/json"
    )

    ####################################################
    # SEARCH QUERY
    ####################################################
    query = "restaurant"

    if cuisine:

        query += f" {cuisine}"

    ####################################################
    # REQUEST PARAMS
    ####################################################
    params = {

        "location":
            f"{location['lat']},"
            f"{location['lng']}",

        "radius":
            radius,

        "keyword":
            query,

        "type":
            "restaurant",

        "key":
            GOOGLE_API_KEY
    }

    ####################################################
    # API CALL
    ####################################################
    try:

        res = requests.get(

            url,

            params=params,

            timeout=10
        )

        data = res.json()

    except Exception as e:

        print(
            "❌ Restaurant API Error:",
            str(e)
        )

        return []

    ####################################################
    # API VALIDATION
    ####################################################
    if data.get("status") != "OK":

        print(
            "❌ Food API Error:",
            data
        )

        return []

    ####################################################
    # 💰 FOOD BUDGET
    ####################################################
    per_day_budget = int(
        budget * 0.20 / days
    )

    ####################################################
    # BUDGET TYPE
    ####################################################
    premium_mode = (
        budget >= 15000
    )

    ####################################################
    # RESULT LIST
    ####################################################
    restaurants = []

    ####################################################
    # PARSE RESULTS
    ####################################################
    for r in data.get("results", []):

        ################################################
        # GOOGLE PRICE LEVEL
        ################################################
        price_level = r.get(
            "price_level",
            2
        )

        ################################################
        # ESTIMATED PRICE
        ################################################
        if price_level == 0:

            estimated_price = random.randint(
                100,
                200
            )

        elif price_level == 1:

            estimated_price = random.randint(
                150,
                400
            )

        elif price_level == 2:

            estimated_price = random.randint(
                300,
                800
            )

        elif price_level == 3:

            estimated_price = random.randint(
                700,
                1800
            )

        else:

            estimated_price = random.randint(
                1500,
                4000
            )

        ################################################
        # FILTER LOGIC
        ################################################
        if not premium_mode:

            ################################################
            # SKIP EXPENSIVE RESTAURANTS
            ################################################
            if estimated_price > per_day_budget:

                continue

        ################################################
        # BUILD OBJECT
        ################################################
        restaurants.append({

            "name":
                r.get("name"),

            "rating":
                r.get("rating", 3.5),

            "lat":
                r["geometry"][
                    "location"
                ]["lat"],

            "lng":
                r["geometry"][
                    "location"
                ]["lng"],

            "address":
                r.get("vicinity"),

            "price_level":
                price_level,

            "estimated_price":
                estimated_price,

            "user_ratings_total":
                r.get(
                    "user_ratings_total",
                    0
                ),

            "open_now":
                r.get(
                    "opening_hours",
                    {}
                ).get(
                    "open_now",
                    None
                )
        })

    ####################################################
    # FALLBACK
    ####################################################
    if not restaurants:

        for r in data.get("results", [])[:5]:

            restaurants.append({

                "name":
                    r.get("name"),

                "rating":
                    r.get("rating", 3.5),

                "lat":
                    r["geometry"][
                        "location"
                    ]["lat"],

                "lng":
                    r["geometry"][
                        "location"
                    ]["lng"],

                "address":
                    r.get("vicinity"),

                "price_level":
                    r.get(
                        "price_level",
                        2
                    ),

                "estimated_price":
                    random.randint(
                        200,
                        700
                    ),

                "user_ratings_total":
                    r.get(
                        "user_ratings_total",
                        0
                    )
            })

    ####################################################
    # ⭐ SMART RANKING
    ####################################################
    restaurants = sorted(

        restaurants,

        key=lambda x: (

            x["rating"],

            x["user_ratings_total"],

            -x["estimated_price"]
        ),

        reverse=True
    )

    ####################################################
    # RETURN TOP RESULTS
    ####################################################
    return restaurants[:10]