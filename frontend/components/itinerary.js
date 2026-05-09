///////////////////////////////////////////////////////
// 🌍 GLOBALS
///////////////////////////////////////////////////////

window.currentPlan = [];

window.currentDay = 0;

window.travelInfo = [];

let isLoading = false;

window.userLat = null;
window.userLng = null;

///////////////////////////////////////////////////////
// 📍 AUTO DETECT LOCATION
///////////////////////////////////////////////////////

window.addEventListener("load", () => {

    console.log("✅ itinerary.js loaded");

    autoDetectLocation();
});

function autoDetectLocation() {

    const statusDiv =
        document.getElementById(
            "location-status"
        );

    if (!navigator.geolocation) {

        console.warn(
            "❌ Geolocation not supported"
        );

        return;
    }

    navigator.geolocation.getCurrentPosition(

        (pos) => {

            window.userLat =
                pos.coords.latitude;

            window.userLng =
                pos.coords.longitude;

            console.log(
                "✅ Auto Location:",
                window.userLat,
                window.userLng
            );

            if (statusDiv) {

                statusDiv.innerHTML =
                    "✅ Location detected";
            }
        },

        (err) => {

            console.warn(
                "⚠️ Location permission denied",
                err
            );
        }
    );
}

///////////////////////////////////////////////////////
// 🚀 MAIN AI CALL
///////////////////////////////////////////////////////

async function startAI() {

    if (isLoading) return;

    isLoading = true;

    ////////////////////////////////////////////////////
    // 📍 INPUTS
    ////////////////////////////////////////////////////

    const location =
        document.getElementById(
            "location"
        ).value.trim();

    const travelMode =
        document.getElementById(
            "travelMode"
        ).value;

    ////////////////////////////////////////////////////
    // 💰 BUDGET
    ////////////////////////////////////////////////////

    let budget =
        parseInt(
            document.getElementById(
                "budget"
            ).value
        ) || 5000;

    ////////////////////////////////////////////////////
    // ✅ MINIMUM BUDGET
    ////////////////////////////////////////////////////

    if (budget < 5000) {

        budget = 5000;
    }

    ////////////////////////////////////////////////////
    // 🔴 VALIDATION
    ////////////////////////////////////////////////////

    if (!location) {

        alert("Enter location");

        isLoading = false;

        return;
    }

    ////////////////////////////////////////////////////
    // ⏳ LOADING UI
    ////////////////////////////////////////////////////

    document.getElementById(
        "days-container"
    ).innerHTML =
        "⏳ Generating AI plan...";

    document.getElementById(
        "travel-info"
    ).innerHTML = "";

    document.getElementById(
        "itinerary"
    ).innerHTML =
        "⏳ Creating itinerary...";

    ////////////////////////////////////////////////////
    // 🚀 PAYLOAD
    ////////////////////////////////////////////////////

    const payload = {

        location: location,

        interests: [
            "tourist places",
            "food"
        ],

        budget: budget,

        days: 7,

        ////////////////////////////////////////////////////
        // ✅ CORRECT KEY
        ////////////////////////////////////////////////////

        transport_mode: travelMode,

        user_lat: window.userLat,

        user_lng: window.userLng
    };

    console.log(
        "🚀 Sending:",
        payload
    );

    try {

        ////////////////////////////////////////////////////
        // 🚀 API CALL
        ////////////////////////////////////////////////////

        const res = await fetch(

            "http://127.0.0.1:8000/api/v1/try-ai",

            {
                method: "POST",

                headers: {
                    "Content-Type":
                        "application/json"
                },

                body:
                    JSON.stringify(payload)
            }
        );

        const data = await res.json();

        console.log(
            "✅ API DATA:",
            data
        );

        ////////////////////////////////////////////////////
        // 🔴 ERROR
        ////////////////////////////////////////////////////

        if (data.status !== "success") {

            throw new Error(
                data.message ||
                "AI Failed"
            );
        }

        ////////////////////////////////////////////////////
        // ✅ STORE GLOBALLY
        ////////////////////////////////////////////////////

        window.currentPlan =
            data.daily_plan || [];

        window.travelInfo =
            data.travel_info || [];

        ////////////////////////////////////////////////////
        // 🔴 EMPTY PLAN
        ////////////////////////////////////////////////////

        if (
            window.currentPlan.length === 0
        ) {

            throw new Error(
                "No itinerary generated"
            );
        }

        ////////////////////////////////////////////////////
        // 📅 DAY BUTTONS
        ////////////////////////////////////////////////////

        createDayButtons(
            window.currentPlan
        );

        ////////////////////////////////////////////////////
        // 🚗 TRANSPORT INFO
        ////////////////////////////////////////////////////

        renderTransportInfo(
            window.travelInfo
        );

        ////////////////////////////////////////////////////
        // 🗺 SHOW DAY 1
        ////////////////////////////////////////////////////

        showDay(
            0,
            travelMode
        );

        ////////////////////////////////////////////////////
        // 🤖 ITINERARY
        ////////////////////////////////////////////////////

        document.getElementById(
            "itinerary"
        ).innerHTML = `

            <pre>
${data.itinerary}
            </pre>
        `;

    } catch (err) {

        console.error(err);

        alert(
            "❌ Failed to generate plan"
        );

    } finally {

        isLoading = false;
    }
}

///////////////////////////////////////////////////////
// 📅 CREATE DAY BUTTONS
///////////////////////////////////////////////////////

function createDayButtons(plan) {

    const container =
        document.getElementById(
            "days-container"
        );

    container.innerHTML = "";

    plan.forEach((day, i) => {

        const btn =
            document.createElement(
                "button"
            );

        btn.innerText =
            `Day ${i + 1}`;

        btn.className =
            "day-btn";

        btn.onclick = () => {

            const mode =
                document.getElementById(
                    "travelMode"
                ).value;

            showDay(i, mode);
        };

        container.appendChild(btn);
    });
}

///////////////////////////////////////////////////////
// 📍 SHOW DAY
///////////////////////////////////////////////////////

function showDay(
    dayIndex,
    travelMode
) {

    window.currentDay = dayIndex;

    const places =
        window.currentPlan[dayIndex];

    console.log(
        "📍 Showing Day:",
        places
    );

    ////////////////////////////////////////////////////
    // 🚗 SHOW ROUTE
    ////////////////////////////////////////////////////

    if (
        typeof showDayRoute ===
        "function"
    ) {

        showDayRoute(
            places,
            travelMode
        );
    }

    ////////////////////////////////////////////////////
    // 📍 PLACE DETAILS
    ////////////////////////////////////////////////////

    renderPlaceDescriptions(
        places
    );
}

///////////////////////////////////////////////////////
// 📍 PLACE DESCRIPTIONS
///////////////////////////////////////////////////////

function renderPlaceDescriptions(
    places
) {

    const itinerary =
        document.getElementById(
            "itinerary"
        );

    let html = "";

    places.forEach((place, index) => {

        html += `

        <div class="place-card">

            <h3>
                ${index + 1}. ${place.name}
            </h3>

            <p>
                ${
                    place.description ||
                    "Beautiful tourist destination."
                }
            </p>

        </div>
        `;
    });

    itinerary.innerHTML += html;
}

///////////////////////////////////////////////////////
// 🚗 TRANSPORT INFO
///////////////////////////////////////////////////////

function renderTransportInfo(
    travelData
) {

    const container =
        document.getElementById(
            "travel-info"
        );

    if (!container) return;

    container.innerHTML = "";

    ////////////////////////////////////////////////////
    // 🔴 EMPTY
    ////////////////////////////////////////////////////

    if (
        !travelData ||
        travelData.length === 0
    ) {

        container.innerHTML =
            "⚠️ No transport info available";

        return;
    }

    ////////////////////////////////////////////////////
    // 🚀 LOOP
    ////////////////////////////////////////////////////

    travelData.forEach((item) => {

        const div =
            document.createElement(
                "div"
            );

        div.className =
            "transport-card";

        ////////////////////////////////////////////////////
        // 🚗 MODE
        ////////////////////////////////////////////////////

        let emoji = "🚗";

        if (
            item.mode === "train"
        ) {

            emoji = "🚆";
        }

        if (
            item.mode === "bus"
        ) {

            emoji = "🚌";
        }

        ////////////////////////////////////////////////////
        // 🚀 HTML
        ////////////////////////////////////////////////////

        div.innerHTML = `

            <h3>
                ${emoji} ${item.destination}
            </h3>

            <p>
                <b>Transport:</b>
                ${item.transport_name}
            </p>

            <p>
                <b>Mode:</b>
                ${item.mode}
            </p>

            <p>
                <b>Estimated Cost:</b>
                ₹${item.cost_rs}
            </p>

            <p>
                <b>ETA:</b>
                ${item.eta_minutes} mins
            </p>

            <hr>
        `;

        container.appendChild(div);
    });
}