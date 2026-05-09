async function loadHotels(location) {

    const div = document.getElementById("hotels");

    // 🔄 Loading state
    div.innerHTML = "<p>🏨 Loading hotels...</p>";

    try {
        const res = await fetch(
            `http://127.0.0.1:8000/api/v1/hotels?location=${encodeURIComponent(location)}`
        );

        const data = await res.json();

        // ❌ Backend error handling
        if (data.status !== "success") {
            throw new Error(data.message || "Failed to fetch hotels");
        }

        const hotels = data.hotels || [];

        div.innerHTML = "";

        // ⚠️ Empty state
        if (hotels.length === 0) {
            div.innerHTML = "<p>No hotels found 🏨</p>";
            return;
        }

        hotels.forEach(h => {

            const el = document.createElement("div");
            el.className = "card";

            el.innerHTML = `
                <b>${h.name || "Unknown Hotel"}</b><br/>
                ⭐ ${h.rating || "N/A"}<br/>
                📍 ${h.address || "No address"}
            `;

            div.appendChild(el);
        });

    } catch (err) {
        console.error("❌ Hotel API Error:", err);

        div.innerHTML = `
            <p style="color:red;">
                Failed to load hotels 😓
            </p>
        `;
    }
}