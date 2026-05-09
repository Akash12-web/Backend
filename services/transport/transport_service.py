from services.transport.train_generator import (
    generate_train_options
)

from services.transport.bus_generator import (
    generate_bus_options
)


def generate_transport_data(
    source_location,
    destination,
    transport_mode="car"
):

    transport_mode = transport_mode.lower()

    if transport_mode == "train":

        return {
            "mode": "train",
            "options": generate_train_options(
                source_location,
                destination
            )
        }

    elif transport_mode == "bus":

        return {
            "mode": "bus",
            "options": generate_bus_options(
                source_location,
                destination
            )
        }

    else:

        return {
            "mode": "car",
            "options": [
                {
                    "name": "Self Drive",
                    "price": "₹2000 - ₹5000",
                    "duration": "5-8 hrs"
                }
            ]
        }


########################################################
# BACKWARD COMPATIBILITY
########################################################

def get_transport_details(
    source_location,
    destination,
    transport_mode="car"
):

    return generate_transport_data(
        source_location,
        destination,
        transport_mode
    )