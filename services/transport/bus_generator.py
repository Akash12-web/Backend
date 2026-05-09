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
    destination
):

    bus = random.choice(BUS_NAMES)

    return [

        {
            "bus_name": bus,

            "source": source,

            "destination": destination,

            "price": random.randint(400, 2200),

            "duration": f"{random.randint(5,20)} hrs",

            "bus_type": random.choice([
                "AC Sleeper",
                "Volvo AC",
                "Semi Sleeper",
                "Non AC"
            ])
        }

    ]