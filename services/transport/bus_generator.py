import random


BUS_NAMES = [

    "Orange Travels",
    "VRL Travels",
    "KPN Travels",
    "Morning Star Travels",
    "SRS Travels",
    "APSRTC Super Luxury",
    "TSRTC Garuda",
    "IntrCity SmartBus"
]


def generate_bus_options(
    source,
    destination,
    distance_km,
    duration
):

    bus = random.choice(BUS_NAMES)

    price = max(
        300,
        int(distance_km * 1.8)
    )

    return [

        {

            "bus_name": bus,

            "source": source,

            "destination": destination,

            "distance": f"{distance_km} km",

            "duration": duration,

            "price": f"₹{price}",

            "bus_type": random.choice([

                "AC Sleeper",
                "Volvo AC",
                "Semi Sleeper",
                "Non AC"
            ])
        }

    ]