let map;

let directionsService;
let directionsRenderer;

let userMarker;

let allMarkers = [];

///////////////////////////////////////////////////////
// 🌍 INIT MAP
///////////////////////////////////////////////////////

function initMap() {

    console.log("🗺 Google Map Loaded");

    ////////////////////////////////////////////////////
    // 🌍 DEFAULT MAP
    ////////////////////////////////////////////////////

    map = new google.maps.Map(

        document.getElementById("map"),

        {
            zoom: 12,

            center: {
                lat: 17.3850,
                lng: 78.4867
            }
        }
    );

    ////////////////////////////////////////////////////
    // 🚗 DIRECTIONS
    ////////////////////////////////////////////////////

    directionsService =
        new google.maps.DirectionsService();

    directionsRenderer =
        new google.maps.DirectionsRenderer({

            map: map,

            suppressMarkers: true,

            polylineOptions: {

                strokeColor: "#2563eb",

                strokeWeight: 5
            }
        });

    ////////////////////////////////////////////////////
    // 📍 LIVE USER LOCATION
    ////////////////////////////////////////////////////

    if (navigator.geolocation) {

        navigator.geolocation.watchPosition(

            (pos) => {

                const userLoc = {

                    lat: pos.coords.latitude,

                    lng: pos.coords.longitude
                };

                ////////////////////////////////////////////////////
                // 🌍 GLOBAL UPDATE
                ////////////////////////////////////////////////////

                userLat = userLoc.lat;
                userLng = userLoc.lng;

                ////////////////////////////////////////////////////
                // 📍 CREATE USER MARKER
                ////////////////////////////////////////////////////

                if (!userMarker) {

                    userMarker =
                        new google.maps.Marker({

                            position: userLoc,

                            map: map,

                            title: "Your Location",

                            icon: {

                                url:
                                    "http://maps.google.com/mapfiles/ms/icons/blue-dot.png"
                            }
                        });

                } else {

                    userMarker.setPosition(userLoc);
                }

                ////////////////////////////////////////////////////
                // CENTER ONLY FIRST TIME
                ////////////////////////////////////////////////////

                if (!window.mapCentered) {

                    map.setCenter(userLoc);

                    window.mapCentered = true;
                }

                console.log(
                    "📍 User Location Updated:",
                    userLoc
                );

            },

            (err) => {

                console.error(
                    "❌ Geolocation Error:",
                    err
                );
            },

            {
                enableHighAccuracy: true
            }
        );
    }
}

///////////////////////////////////////////////////////
// 🧹 CLEAR MARKERS
///////////////////////////////////////////////////////

function clearMarkers() {

    allMarkers.forEach(marker => {

        marker.setMap(null);
    });

    allMarkers = [];
}

///////////////////////////////////////////////////////
// 📍 ADD PLACE MARKERS
///////////////////////////////////////////////////////

function addPlaceMarkers(places) {

    clearMarkers();

    places.forEach((place, index) => {

        const marker =
            new google.maps.Marker({

                position: {

                    lat: place.lat,
                    lng: place.lng
                },

                map: map,

                title: place.name,

                label: `${index + 1}`
            });

        ////////////////////////////////////////////////////
        // ℹ️ INFO WINDOW
        ////////////////////////////////////////////////////

        const info =
            new google.maps.InfoWindow({

                content: `
                    <div style="max-width:220px">
                        <h3>${place.name}</h3>

                        <p>
                            ${
                                place.description ||
                                "Tourist Destination"
                            }
                        </p>
                    </div>
                `
            });

        marker.addListener("click", () => {

            info.open(map, marker);
        });

        allMarkers.push(marker);
    });
}

///////////////////////////////////////////////////////
// 🚗 SHOW DAY ROUTE
///////////////////////////////////////////////////////

function showDayRoute(
    places,
    travelMode = "car"
) {

    console.log(
        "🗺 showDayRoute called",
        places
    );

    ////////////////////////////////////////////////////
    // 🔴 VALIDATION
    ////////////////////////////////////////////////////

    if (!places || places.length === 0) {

        console.error("❌ No places");

        return;
    }

    ////////////////////////////////////////////////////
    // 📍 ADD MARKERS
    ////////////////////////////////////////////////////

    addPlaceMarkers(places);

    ////////////////////////////////////////////////////
    // 🔥 GOOGLE MODE
    ////////////////////////////////////////////////////

    let googleMode =
        google.maps.TravelMode.DRIVING;

    if (travelMode === "bus") {

        googleMode =
            google.maps.TravelMode.TRANSIT;
    }

    if (travelMode === "train") {

        googleMode =
            google.maps.TravelMode.TRANSIT;
    }

    ////////////////////////////////////////////////////
    // 📍 ORIGIN
    ////////////////////////////////////////////////////

    let origin;

    ////////////////////////////////////////////////////
    // ✅ USER LOCATION AVAILABLE
    ////////////////////////////////////////////////////

    if (userLat && userLng) {

        origin = {

            lat: userLat,
            lng: userLng
        };

    } else {

        ////////////////////////////////////////////////////
        // FALLBACK
        ////////////////////////////////////////////////////

        origin = {

            lat: places[0].lat,
            lng: places[0].lng
        };
    }

    ////////////////////////////////////////////////////
    // 📍 DESTINATION
    ////////////////////////////////////////////////////

    const destination = {

        lat:
            places[
                places.length - 1
            ].lat,

        lng:
            places[
                places.length - 1
            ].lng
    };

    ////////////////////////////////////////////////////
    // 📍 WAYPOINTS
    ////////////////////////////////////////////////////

    const waypoints =
        places.slice(0, -1).map(p => ({

            location: {

                lat: p.lat,
                lng: p.lng
            },

            stopover: true
        }));

    ////////////////////////////////////////////////////
    // 🚀 ROUTE REQUEST
    ////////////////////////////////////////////////////

    directionsService.route(

        {
            origin: origin,

            destination: destination,

            waypoints: waypoints,

            optimizeWaypoints: true,

            travelMode: googleMode
        },

        (result, status) => {

            console.log(
                "📍 Route Status:",
                status
            );

            ////////////////////////////////////////////////////
            // ✅ SUCCESS
            ////////////////////////////////////////////////////

            if (status === "OK") {

                directionsRenderer
                    .setDirections(result);

                ////////////////////////////////////////////////////
                // 🌍 AUTO FIT
                ////////////////////////////////////////////////////

                const bounds =
                    new google.maps.LatLngBounds();

                ////////////////////////////////////////////////////
                // USER
                ////////////////////////////////////////////////////

                if (userLat && userLng) {

                    bounds.extend({

                        lat: userLat,
                        lng: userLng
                    });
                }

                ////////////////////////////////////////////////////
                // ALL PLACES
                ////////////////////////////////////////////////////

                places.forEach(p => {

                    bounds.extend({

                        lat: p.lat,
                        lng: p.lng
                    });
                });

                map.fitBounds(bounds);

                console.log(
                    "✅ Route displayed"
                );

            } else {

                console.error(
                    "❌ Directions failed:",
                    status
                );
            }
        }
    );
}