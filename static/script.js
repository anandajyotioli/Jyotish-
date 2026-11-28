const form = document.getElementById("birthForm");
const placeInput = document.getElementById("birthPlace");
const suggestions = document.getElementById("placeSuggestions");

const latitudeInput = document.getElementById("latitude");
const longitudeInput = document.getElementById("longitude");
const timezoneInput = document.getElementById("timezone");

const message = document.getElementById("message");
const calculateBtn = document.getElementById("calculateBtn");

let searchTimer;
let selectedPlace = false;

// Search birth place
placeInput.addEventListener("input", () => {
    clearTimeout(searchTimer);

    selectedPlace = false;
    latitudeInput.value = "";
    longitudeInput.value = "";

    document.getElementById("selectedPlace").textContent =
        "जन्मस्थान छानिएको छैन।";

    const query = placeInput.value.trim();

    if (query.length < 3) {
        suggestions.innerHTML = "";
        return;
    }

    searchTimer = setTimeout(async () => {
        suggestions.textContent = "स्थान खोजिँदैछ...";

        try {
            const response = await fetch(
                `/api/geocode?q=${encodeURIComponent(query)}`
            );

            const data = await response.json();

            suggestions.innerHTML = "";

            if (!response.ok) {
                suggestions.textContent =
                    data.error || "स्थान खोज्न सकिएन।";
                return;
            }

            if (!data.results || data.results.length === 0) {
                suggestions.textContent = "स्थान भेटिएन।";
                return;
            }

            data.results.forEach(place => {
                const button = document.createElement("button");

                button.type = "button";
                button.className = "place-option";
                button.textContent = place.name;

                button.addEventListener("click", () => {
                    placeInput.value = place.name;

                    latitudeInput.value = place.lat;
                    longitudeInput.value = place.lon;

                    selectedPlace = true;

                    document.getElementById("selectedPlace").textContent =
                        `स्थान चयन भयो: ${place.name}`;

                    suggestions.innerHTML = "";

                    // Timezone is entered separately.
                    // A future update can automatically detect historical
                    // timezone from the selected location and birth date.
                });

                suggestions.appendChild(button);
            });

        } catch (error) {
            suggestions.textContent =
                "सर्भरसँग सम्पर्क हुन सकेन।";
        }
    }, 700);
});


// Calculate Kundali
form.addEventListener("submit", async (event) => {
    event.preventDefault();

    const birthDate = document.getElementById("birthDate").value;
    const birthTime = document.getElementById("birthTime").value;

    if (!selectedPlace || !latitudeInput.value || !longitudeInput.value) {
        message.textContent =
            "कृपया खोजी सूचीबाट आफ्नो जन्मस्थान छान्नुहोस्।";
        return;
    }

    if (!birthDate || !birthTime) {
        message.textContent = "जन्म मिति र समय राख्नुहोस्।";
        return;
    }

    const [year, month, day] = birthDate.split("-");
    const [hour, minute] = birthTime.split(":");

    const payload = {
        year: Number(year),
        month: Number(month),
        day: Number(day),
        hour: Number(hour),
        minute: Number(minute),
        latitude: Number(latitudeInput.value),
        longitude: Number(longitudeInput.value),
        utc_offset: Number(timezoneInput.value)
    };

    calculateBtn.disabled = true;
    calculateBtn.textContent = "गणना हुँदैछ...";
    message.textContent = "";

    try {
        const response = await fetch("/api/chart", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(payload)
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "गणना गर्न सकिएन।");
        }

        showResults(data);

        message.textContent = "कुण्डली सफलतापूर्वक तयार भयो।";

    } catch (error) {
        message.textContent = error.message;
    } finally {
        calculateBtn.disabled = false;
        calculateBtn.textContent = "कुण्डली गणना गर्नुहोस्";
    }
});


// Display calculation results
function showResults(data) {
    document.getElementById("result").hidden = false;

    document.getElementById("summary").innerHTML = `
        <p><strong>लग्न:</strong> ${data.lagna_rashi}</p>
        <p><strong>चन्द्र राशि:</strong> ${data.moon_rashi}</p>
        <p><strong>बार:</strong> ${data.vaar}</p>
        <p><strong>तिथि:</strong> ${data.tithi}</p>
        <p><strong>नक्षत्र:</strong> ${data.nakshatra}</p>
        <p><strong>योग:</strong> ${data.yoga}</p>
        <p><strong>अयनांश:</strong> ${Number(data.ayanamsa).toFixed(4)}°</p>
    `;

    const planetTable = document.getElementById("planetTable");
    planetTable.innerHTML = "";

    data.planets.forEach(planet => {
        const row = document.createElement("tr");

        [
            planet.name,
            planet.rashi,
            planet.deg,
            planet.nakshatra
        ].forEach(value => {
            const cell = document.createElement("td");
            cell.textContent = value;
            row.appendChild(cell);
        });

        planetTable.appendChild(row);
    });

    renderChart("d1Chart", data.d1_houses, data.d1_rashis);
    renderChart("d9Chart", data.d9_houses, data.d9_rashis);

    document.getElementById("result").scrollIntoView({
        behavior: "smooth"
    });
}


// Display 12 houses
function renderChart(elementId, houses, rashis) {
    const container = document.getElementById(elementId);
    container.innerHTML = "";

    for (let i = 1; i <= 12; i++) {
        const box = document.createElement("div");
        box.className = "house";

        const heading = document.createElement("strong");
        heading.textContent = `भाव ${i}`;

        const rashi = document.createElement("p");
        rashi.textContent =
            `राशि: ${getRashiName(rashis[i])}`;

        const planets = document.createElement("p");
        planets.textContent =
            (houses[i] || []).join(" · ") || "खाली";

        box.appendChild(heading);
        box.appendChild(rashi);
        box.appendChild(planets);

        container.appendChild(box);
    }
}

function getRashiName(index) {
    const names = [
        "",
        "मेष", "वृष", "मिथुन", "कर्कट",
        "सिंह", "कन्या", "तुला", "वृश्चिक",
        "धनु", "मकर", "कुम्भ", "मीन"
    ];

    return names[index] || "—";
              }
