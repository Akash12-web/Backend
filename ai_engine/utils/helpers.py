import math


def normalize(values):
    """
    Robust normalization (0 → 1)

    Improvements:
    - Handles None safely
    - Avoids bias when all values same
    - Keeps index mapping intact
    """

    if not values:
        return []

    clean_values = []
    index_map = []

    for i, v in enumerate(values):
        if isinstance(v, (int, float)):   # ✅ stricter check
            clean_values.append(v)
            index_map.append(i)

    if not clean_values:
        return [0.0] * len(values)

    min_v = min(clean_values)
    max_v = max(clean_values)

    result = [0.0] * len(values)

    # ✅ All same → neutral score
    if max_v == min_v:
        for idx in index_map:
            result[idx] = 0.5
        return result

    range_v = max_v - min_v

    for idx, val in zip(index_map, clean_values):
        result[idx] = (val - min_v) / range_v

    return result


# 🌍 Distance helper (fast, no heavy haversine needed here)
def _distance(a, b):
    return math.sqrt(
        (a["lat"] - b["lat"])**2 +
        (a["lng"] - b["lng"])**2
    )


# 🚀 SMART DAY SPLIT (CLUSTERED + ROUTE OPTIMIZED)
def split_by_days(places, days):
    """
    Smart itinerary split

    Improvements:
    - Nearby places grouped 🗺️
    - Balanced days ⚖️
    - No empty days 🚫
    - Route optimized per day 🚗
    """

    if not places or days <= 0:
        return []

    total = len(places)

    # 🔴 Case 1: fewer places than days
    if total <= days:
        return [[_format_place(p)] for p in places]

    ########################################################
    # 🔥 STEP 1: SORT (CLUSTER BY GEO LOCATION)
    ########################################################
    places = sorted(places, key=lambda x: (x["lat"], x["lng"]))

    ########################################################
    # 🔥 STEP 2: BALANCED SPLIT
    ########################################################
    base = total // days
    extra = total % days

    daily_plan = []
    index = 0

    for i in range(days):
        size = base + (1 if i < extra else 0)

        chunk = places[index:index + size]

        ####################################################
        # 🔥 STEP 3: ROUTE OPTIMIZATION (NEAREST NEIGHBOR)
        ####################################################
        optimized = []

        if chunk:
            current = chunk[0]
            remaining = chunk.copy()

            while remaining:
                next_place = min(
                    remaining,
                    key=lambda p: _distance(current, p)
                )
                optimized.append(_format_place(next_place))
                remaining.remove(next_place)
                current = next_place

        daily_plan.append(optimized)
        index += size

    return daily_plan


# 🔥 FORMAT HELPER (CONSISTENT OUTPUT)
def _format_place(p):
    return {
        "name": p.get("name"),
        "lat": p.get("lat"),
        "lng": p.get("lng"),
        "rating": p.get("rating", 0),
        "description": p.get("description", "")
    }