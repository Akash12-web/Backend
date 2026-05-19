import requests
import random

from config.api_keys import GOOGLE_API_KEY


########################################################
# 🏨 FETCH HOTELS
########################################################
def get_hotels(

    location,

    budget=5000,

    days=3,

    radius=5000
):
    """
    Fetch hotels dynamically using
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
    # REQUEST PARAMS
    ####################################################
    params = {

        "location":
            f"{location['lat']},"
            f"{location['lng']}",

        "radius":
            radius,

        "type":
            "lodging",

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
            "❌ Hotel API Error:",
            str(e)
        )

        return []

    ####################################################
    # VALIDATION
    ####################################################
    if data.get("status") != "OK":

        print(
            "❌ Hotel API Error:",
            data
        )

        return []

    ####################################################
    # 💰 HOTEL BUDGET
    ####################################################
    per_night_budget = int(
        budget * 0.35 / days
    )

    ####################################################
    # PREMIUM MODE
    ####################################################
    premium_mode = (
        budget >= 15000
    )

    ####################################################
    # HOTEL LIST
    ####################################################
    hotels = []

    ####################################################
    # PARSE RESULTS
    ####################################################
    for h in data.get("results", []):

        ################################################
        # GOOGLE PRICE LEVEL
        ################################################
        price_level = h.get(
            "price_level",
            2
        )

        ################################################
        # ESTIMATED PRICE
        ################################################
        estimated_price = estimate_hotel_price(
            price_level
        )

        ################################################
        # LOW BUDGET FILTER
        ################################################
        if not premium_mode:

            if estimated_price > per_night_budget:

                continue

        ################################################
        # BUILD OBJECT
        ################################################
        hotel = {

            "name":
                h.get("name"),

            "rating":
                h.get("rating", 3.5),

            "lat":
                h["geometry"][
                    "location"
                ]["lat"],

            "lng":
                h["geometry"][
                    "location"
                ]["lng"],

            "address":
                h.get("vicinity"),

            "price_level":
                price_level,

            "estimated_price":
                estimated_price,

            "user_ratings_total":
                h.get(
                    "user_ratings_total",
                    0
                )
        }

        hotels.append(hotel)

    ####################################################
    # FALLBACK
    ####################################################
    if not hotels:

        for h in data.get("results", [])[:5]:

            hotels.append({

                "name":
                    h.get("name"),

                "rating":
                    h.get("rating", 3.5),

                "lat":
                    h["geometry"][
                        "location"
                    ]["lat"],

                "lng":
                    h["geometry"][
                        "location"
                    ]["lng"],

                "address":
                    h.get("vicinity"),

                "price_level":
                    h.get(
                        "price_level",
                        2
                    ),

                "estimated_price":
                    random.randint(
                        1200,
                        3000
                    ),

                "user_ratings_total":
                    h.get(
                        "user_ratings_total",
                        0
                    )
            })

    ####################################################
    # ⭐ SMART RANKING
    ####################################################
    hotels = sorted(

        hotels,

        key=lambda x: (

            x["rating"],

            x["user_ratings_total"],

            -x["estimated_price"]
        ),

        reverse=True
    )

    ####################################################
    # RETURN
    ####################################################
    return hotels[:10]


########################################################
# 💰 ESTIMATE HOTEL PRICE
########################################################
def estimate_hotel_price(

    price_level
):
    """
    Google price_level:
    0 → Free / Unknown
    1 → Cheap
    2 → Moderate
    3 → Expensive
    4 → Luxury
    """

    ####################################################
    # PRICE LEVEL 0
    ####################################################
    if price_level == 0:

        return random.randint(
            800,
            1500
        )

    ####################################################
    # PRICE LEVEL 1
    ####################################################
    elif price_level == 1:

        return random.randint(
            1200,
            2500
        )

    ####################################################
    # PRICE LEVEL 2
    ####################################################
    elif price_level == 2:

        return random.randint(
            2500,
            5000
        )

    ####################################################
    # PRICE LEVEL 3
    ####################################################
    elif price_level == 3:

        return random.randint(
            5000,
            9000
        )

    ####################################################
    # PRICE LEVEL 4
    ####################################################
    return random.randint(
        9000,
        18000
    )