import random


########################################################
# 🚀 ENTRY FEE SERVICE
########################################################

def get_entry_fee(
    place_name,
    place_type="tourist"
):

    try:

        ################################################
        # ✅ SAFETY CHECK
        ################################################
        if not isinstance(place_name, str):
            return "Free"

        name = place_name.lower().strip()

        ################################################
        # FREE PLACES
        ################################################
        free_keywords = [
            "beach",
            "park",
            "view point",
            "viewpoint",
            "temple",
            "church",
            "road",
            "lake",
            "garden",
            "ghat",
            "river",
            "dam"
        ]

        ################################################
        # PAID PLACES
        ################################################
        paid_keywords = {
            "museum": (20, 150),
            "zoo": (50, 200),
            "aquarium": (100, 300),
            "submarine": (40, 150),
            "palace": (100, 500),
            "wildlife": (100, 500),
            "sanctuary": (100, 500),
            "cave": (50, 200),
            "monument": (20, 100),
            "waterfall": (20, 80),
            "fort": (25, 100),
            "ticket": (50, 200)
        }

        ################################################
        # CHECK FREE PLACES
        ################################################
        for keyword in free_keywords:

            if keyword in name:
                return "Free"

        ################################################
        # CHECK PAID PLACES
        ################################################
        for keyword, price_range in paid_keywords.items():

            if keyword in name:

                fee = random.randint(
                    price_range[0],
                    price_range[1]
                )

                return f"₹{fee}"

        ################################################
        # DEFAULT
        ################################################
        return "Free"

    except Exception as e:

        print(
            "❌ Entry Fee Service Error:",
            e
        )

        return "Free"