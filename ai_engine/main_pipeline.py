from ai_engine.places.google_places_service import fetch_places
from ai_engine.embeddings.embedding_model import get_embeddings
from ai_engine.embeddings.interest_matcher import match_interests
from ai_engine.sentiment.sentiment_analyzer import analyze_sentiment
from ai_engine.ranking.ranking_engine import rank_places
from ai_engine.routing.route_optimizer import optimize_route
from ai_engine.context.context_reranker import rerank_with_context
from ai_engine.llm.itinerary_generator import generate_itinerary
from ai_engine.utils.helpers import split_by_days

########################################################
# ⭐ NEW IMPORTS
########################################################
from services.transport.transport_service import (
    generate_transport_data
)

from ai_engine.places.place_description_service import (
    get_place_description
)
from ai_engine.pricing.entry_fee_service import (
    get_entry_fee
)

from services.travel_cost_service import (
    get_food_recommendation,
    get_hotel_recommendation,
    get_local_transport
)
########################################################
# 🚀 REMOVE DUPLICATES
########################################################
def remove_duplicates(places):

    seen = set()
    unique = []

    for p in places:

        if not isinstance(p, dict):
            continue

        name = (p.get("name") or "").lower().strip()

        clean_name = (
            name.replace("restaurant", "")
            .replace("hotel", "")
            .replace("lodge", "")
            .replace("resort", "")
            .replace("-", "")
            .strip()
        )

        lat = p.get("lat")
        lng = p.get("lng")

        key = f"{clean_name}_{round(lat or 0,3)}_{round(lng or 0,3)}"

        if key not in seen:
            seen.add(key)
            unique.append(p)

    return unique


########################################################
# 🚀 FILTER LOW QUALITY PLACES
########################################################
def filter_places(places):

    filtered = []

    for p in places:

        if not isinstance(p, dict):
            continue

        name = (p.get("name") or "").lower()

        rating = float(p.get("rating", 0) or 0)

        reviews = int(
            p.get("user_ratings_total", 0) or 0
        )

        junk_keywords = [
            "oyo",
            "pg",
            "hostel",
            "dormitory",
            "mess"
        ]

        if any(x in name for x in junk_keywords):
            continue

        if rating and rating < 3.5:
            continue

        if reviews and reviews < 20:
            continue

        filtered.append(p)

    return filtered


########################################################
# 🚀 CATEGORY BALANCER
########################################################
def balance_categories(places):

    tourist = []
    food = []
    hotels = []

    for p in places:

        place_type = str(
            p.get("type", "")
        ).lower()

        ####################################################
        # 🍽 FOOD
        ####################################################
        if (
            "restaurant" in place_type
            or "food" in place_type
            or "cafe" in place_type
        ):
            food.append(p)

        ####################################################
        # 🏨 HOTELS
        ####################################################
        elif (
            "hotel" in place_type
            or "resort" in place_type
        ):
            hotels.append(p)

        ####################################################
        # 📍 TOURIST
        ####################################################
        else:
            tourist.append(p)

    ########################################################
    # 🔥 BALANCED MIX
    ########################################################
    return (
        tourist[:20]
        + food[:10]
        + hotels[:5]
    )


########################################################
# 🚀 SAFE DAY SPLITTER
########################################################
def safe_split_days(places, days):

    if not places:
        return []

    days = max(1, days)

    if len(places) < days:
        days = len(places)

    try:

        return split_by_days(
            places,
            days
        )

    except Exception as e:

        print("❌ split_by_days failed:", str(e))

        chunk_size = max(
            1,
            len(places) // days
        )

        result = []

        for i in range(
            0,
            len(places),
            chunk_size
        ):

            result.append(
                places[i:i + chunk_size]
            )

        return result


########################################################
# 🚀 ADD PLACE DESCRIPTIONS + ENTRY FEES
########################################################
def enrich_place_descriptions(places):

    enriched = []

    for place in places:

        try:

            ################################################
            # ✅ PLACE NAME
            ################################################
            place_name = place.get("name", "")

            ################################################
            # ✅ DESCRIPTION
            ################################################
            description = get_place_description(
                place_name
            )

            ################################################
            # ✅ ENTRY FEE
            ################################################
            entry_fee = get_entry_fee(
                place_name
            )

            ################################################
            # ✅ UPDATE PLACE
            ################################################
            place["description"] = description

            place["entry_fee"] = entry_fee

        except Exception as e:

            print(
                "❌ Description Error:",
                e
            )

            place["description"] = (
                "Popular tourist destination."
            )

            place["entry_fee"] = "Free"

        enriched.append(place)

    ####################################################
    # ✅ DEBUG PRINT
    ####################################################
    print(
        "✅ Entry fees added:"
    )

    print(
        enriched[:2]
    )

    return enriched


########################################################
# 🚀 BUILD TRANSPORT DATA
########################################################
def build_transport_data(

    places,
    source_location,
    transport_mode
):

    travel_info = []

    ####################################################
    # 🔥 LIMIT FOR PERFORMANCE
    ####################################################
    for place in places[:10]:

        try:

            ################################################
            # 🚆 GENERATE TRANSPORT
            ################################################
            transport_data = (
                generate_transport_data(

                    source_location=source_location,

                    destination=place.get(
                        "name",
                        "Unknown"
                    ),

                    transport_mode=transport_mode
                )
            )

            ################################################
            # 📍 APPEND
            ################################################
            travel_info.append({

                "destination": place.get(
                    "name",
                    "Unknown"
                ),

                "transport": transport_data
            })

        except Exception as e:

            print(
                "❌ Transport Error:",
                str(e)
            )

    return travel_info


########################################################
# 🚀 MAIN PIPELINE
########################################################
def run_pipeline(user_input):

    try:

        ####################################################
        # 🚀 EXTRACT INPUTS
        ####################################################
        location = str(
            user_input.get("location", "")
        ).strip()

        interests = user_input.get(
            "interests",
            ""
        )

        ####################################################
        # 💰 BUDGET
        ####################################################
        budget = int(
            user_input.get("budget", 5000)
        )

        ####################################################
        # 🔥 MINIMUM BUDGET
        ####################################################
        if budget < 5000:
            budget = 5000

        days = int(
            user_input.get("days", 3)
        )

        transport_mode = str(
            user_input.get(
                "transport_mode",
                "car"
            )
        ).lower()

        ####################################################
        # 🔴 VALIDATION
        ####################################################
        if not location:

            return {

                "status": "error",

                "itinerary":
                    "Invalid location provided",

                "places": [],

                "daily_plan": [],

                "travel_info": [],

                "total_days": 0
            }

        ####################################################
        # 🚀 NORMALIZE INTERESTS
        ####################################################
        if isinstance(interests, list):

            interests_text = ", ".join(
                interests
            )

        else:

            interests_text = str(
                interests
            )

        ####################################################
        # 🚀 FETCH PLACES
        ####################################################
        places = fetch_places(
            location
        )

        print(
            f"📍 Raw places fetched: "
            f"{len(places)}"
        )

        ####################################################
        # 🔴 NO PLACES
        ####################################################
        if not places:

            return {

                "status": "error",

                "itinerary":
                    "No places found",

                "places": [],

                "daily_plan": [],

                "travel_info": [],

                "total_days": 0
            }

        ####################################################
        # 🧹 CLEAN DATA
        ####################################################
        places = remove_duplicates(
            places
        )

        places = filter_places(
            places
        )

        places = balance_categories(
            places
        )

        ####################################################
        # ⭐ PLACE DESCRIPTIONS
        ####################################################
        places = enrich_place_descriptions(
            places
        )
        
       
        for place in places:

            try:

                place["entry_fee"] = (
                    get_entry_fee(place)
                    )

            except Exception as e:

                print(
                "❌ Entry Fee Error:",
                e
                )

        place["entry_fee"] = "Free"

        print(
            f"🧹 Cleaned places: "
            f"{len(places)}"
        )

        ####################################################
        # 🧠 SMART DAY ADJUSTMENT
        ####################################################
        MIN_PLACES_PER_DAY = 3

        total_places = len(
            places
        )

        ####################################################
        # 🔥 PREVENT EMPTY DAYS
        ####################################################
        if total_places < days * MIN_PLACES_PER_DAY:

            days = max(

                1,

                total_places //
                MIN_PLACES_PER_DAY
            )

        days = max(1, days)

        print(
            f"🧠 Adjusted Days: {days}"
        )

        ####################################################
        # 🚀 LIMIT PLACES
        ####################################################
        max_places = days * 5

        places = places[:max_places]

        ####################################################
        # 🧠 EMBEDDINGS
        ####################################################
        try:

            place_texts = [

                (
                    (p.get("description") or "")
                    + " "
                    + (p.get("name") or "")
                )

                for p in places
            ]

            ################################################
            # PLACE EMBEDDINGS
            ################################################
            place_embeddings = (
                get_embeddings(
                    place_texts
                )
            )

            ################################################
            # USER EMBEDDING
            ################################################
            user_embedding = (
                get_embeddings(
                    [interests_text]
                )[0]
            )

        except Exception as e:

            print(
                "❌ Embedding Error:",
                str(e)
            )

            place_embeddings = []

            user_embedding = []

        ####################################################
        # 🎯 MATCH + RANK
        ####################################################
        try:

            matched = match_interests(

                user_embedding,

                place_embeddings,

                places
            )

            sentiment = (
                analyze_sentiment(
                    matched
                )
            )

            ranked = rank_places(
                sentiment
            )

        except Exception as e:

            print(
                "❌ Ranking Error:",
                str(e)
            )

            ranked = places

        ####################################################
        # 🗺 ROUTE OPTIMIZATION
        ####################################################
        try:

            start = None

            ################################################
            # 📍 USER GPS
            ################################################
            if (

                user_input.get("user_lat")
                is not None

                and

                user_input.get("user_lng")
                is not None
            ):

                start = {

                    "lat":
                        user_input[
                            "user_lat"
                        ],

                    "lng":
                        user_input[
                            "user_lng"
                        ]
                }

            routed = optimize_route(

                ranked,

                start=start
            )

        except Exception as e:

            print(
                "❌ Routing Error:",
                str(e)
            )

            routed = ranked

        ####################################################
        # 🧠 CONTEXT RERANK
        ####################################################
        try:

            final_places = (
                rerank_with_context(
                    routed
                )
            )
            for place in final_places:

                if "entry_fee" not in place:

                    place["entry_fee"] = get_entry_fee(
                        place.get("name", "")
                            )

        except Exception as e:

            print(
                "❌ Context Error:",
                str(e)
            )

            final_places = routed

####################################################
# 📅 SPLIT BY DAYS
####################################################
        split_places = safe_split_days(

        final_places,

        days
        )

####################################################
# 🚀 FINAL DAILY PLAN
####################################################
        daily_plan = []

####################################################
# 📅 BUILD DAY-WISE DATA
####################################################
        for day_places in split_places:

    ################################################
    # 🏨 HOTEL
    ################################################
            hotel = get_hotel_recommendation(
        location,
        budget
    )

    ################################################
    # 🍽 FOOD
    ################################################
            food = get_food_recommendation(
        location
    )

    ################################################
    # 🚕 LOCAL TRANSPORT
    ################################################
            local_transport = get_local_transport(
        transport_mode
    )

    ################################################
    # ✅ ENTRY FEES
    ################################################
            for place in day_places:

                if "entry_fee" not in place:

                    place["entry_fee"] = (
                    get_entry_fee(
                    place.get("name", "")
                )
            )

    ################################################
    # ✅ APPEND DAY
    ################################################
            daily_plan.append({

        "places": day_places,

        "hotel": hotel,

        "food": food,

        "local_transport":
            local_transport
    })

####################################################
# ✅ DEBUG
####################################################
        print("✅ DAILY PLAN CREATED")

        print(daily_plan[:1])

        ####################################################
        # 🚆 TRANSPORT INFO
        ####################################################
        travel_info = build_transport_data(

            final_places,

            location,

            transport_mode
        )

        ####################################################
        # 🤖 GEMINI ITINERARY
        ####################################################
        try:

            itinerary = generate_itinerary(

                daily_plan,

                user_input
            )

        except Exception as e:

            print(
                "❌ LLM Error:",
                str(e)
            )

            ################################################
            # 🔥 FALLBACK
            ################################################
            itinerary = (

                f"{days}-Day Travel Plan "
                f"for {location}"
            )

        ####################################################
        # ✅ FINAL RESPONSE
        ####################################################
        return {

            "status": "success",

            "itinerary": itinerary,

            "places": final_places,

            "daily_plan": daily_plan,

            ################################################
            # ⭐ NEW
            ################################################
            "travel_info": travel_info,

            "budget": budget,

            "transport_mode":
                transport_mode,

            "total_places":
                len(final_places),

            "total_days":
                len(daily_plan)
        }

    ########################################################
    # 🔴 GLOBAL PIPELINE ERROR
    ########################################################
    except Exception as e:

        print(
            "❌ Main Pipeline Error:",
            str(e)
        )

        return {

            "status": "error",

            "itinerary":
                "Pipeline failed",

            "places": [],

            "daily_plan": [],

            "travel_info": [],

            "total_days": 0
        }