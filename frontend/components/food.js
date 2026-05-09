async function loadFood(location) {

    const div = document.getElementById("food");

    // 🔄 Loading state
    div.innerHTML = "<p>🍽️ Loading restaurants...</p>";

    try {
        const res = await fetch(
            `http://127.0.0.1:8000/api/v1/restaurants?location=${encodeURIComponent(location)}`
        );

        const data = await res.json();

        // ❌ Backend error handling
        if (data.status !== "success") {
            throw new Error(data.message || "Failed to fetch restaurants");
        }

        const restaurants = data.restaurants || [];

        div.innerHTML = "";

        // ⚠️ Empty state
        if (restaurants.length === 0) {
            div.innerHTML = "<p>No restaurants found 🍽️</p>";
            return;
        }

        restaurants.forEach(r => {

            const el = document.createElement("div");
            el.className = "card";

            el.innerHTML = `
                <b>${r.name || "Unknown"}</b><br/>
                ⭐ ${r.rating || "N/A"}<br/>
                📍 ${r.address || "No address"}
            `;

            div.appendChild(el);
        });

    } catch (err) {
        console.error("❌ Food API Error:", err);

        div.innerHTML = `
            <p style="color:red;">
                Failed to load restaurants 😓
            </p>
        `;
    }
}