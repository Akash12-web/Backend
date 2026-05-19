from services.transport.train_generator import (
    generate_train_options
)

from services.transport.bus_generator import (
    generate_bus_options
)

from services.maps.distance_matrix import (
    get_distance_and_duration
)


########################################################
# 🚀 DYNAMIC TRANSPORT SERVICE
########################################################

def generate_transport_data(

    source=None,
    source_location=None,

    destination=None,

    transport_mode="car",
    mode=None,

    places=None
):

    try:

        ################################################
        # ✅ HANDLE OLD + NEW PARAMS
        ################################################

        if source_location:
            source = source_location

        if mode:
            transport_mode = mode

        transport_mode = str(
            transport_mode
        ).lower()

        ################################################
        # ✅ VALIDATION
        ################################################

        if not source or not destination:

            return {
                "mode": transport_mode,
                "options": [],
                "message": "Missing source/destination"
            }

        ################################################
        # 🚀 DISTANCE MATRIX API
        ################################################

        distance_data = get_distance_and_duration(
            source,
            destination
        )

        ################################################
        # ✅ FALLBACK
        ################################################

        if not distance_data:

            distance_data = {

                "distance_text": "Unknown",

                "distance_km": 0,

                "duration": "Unknown"
            }

        distance_km = distance_data.get(
            "distance_km",
            0
        )

        duration = distance_data.get(
            "duration",
            "Unknown"
        )

        ################################################
        # 🚆 TRAIN
        ################################################

        if transport_mode == "train":

            options = generate_train_options(
                source,
                destination,
                distance_km,
                duration
            )

        ################################################
        # 🚌 BUS
        ################################################

        elif transport_mode == "bus":

            options = generate_bus_options(
                source,
                destination,
                distance_km,
                duration
            )

        ################################################
        # 🚗 CAR
        ################################################

        else:

            fuel_cost = round(distance_km * 7)

            options = [

                {

                    "car_type": "Self Drive",

                    "source": source,

                    "destination": destination,

                    "distance": distance_data[
                        "distance_text"
                    ],

                    "duration": duration,

                    "estimated_fuel_cost":
                        f"₹{fuel_cost}"
                }
            ]

        ################################################
        # ✅ FINAL RESPONSE
        ################################################

        return {

            "mode": transport_mode,

            "source": source,

            "destination": destination,

            "distance": distance_data[
                "distance_text"
            ],

            "duration": duration,

            "options": options
        }

    except Exception as e:

        print(
            "❌ Transport Error:",
            str(e)
        )

        return {

            "mode": transport_mode,

            "options": [],

            "error": str(e)
        }


########################################################
# 🚀 BACKWARD COMPATIBILITY
########################################################

def get_transport_details(
    source,
    destination,
    transport_mode="car"
):

    return generate_transport_data(

        source=source,

        destination=destination,

        transport_mode=transport_mode
    )