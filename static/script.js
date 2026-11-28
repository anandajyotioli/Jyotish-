"use strict";

const API_BASE = "";

const $ = (id) => document.getElementById(id);

let selectedPlace = null;
let chartData = null;
let searchTimer = null;

const planetNames = {
    Sun: "सूर्य",
    Moon: "चन्द्र",
    Mars: "मंगल",
    Mercury: "बुध",
    Jupiter: "बृहस्पति",
    Venus: "शुक्र",
    Saturn: "शनि",
    Rahu: "राहु",
    Ketu: "केतु"
};

const houseNames = {
    1: "पहिलो भाव",
    2: "दोस्रो भाव",
    3: "तेस्रो भाव",
    4: "चौथो भाव",
    5: "पाँचौँ भाव",
    6: "छैटौँ भाव",
    7: "सातौँ भाव",
    8: "आठौँ भाव",
    9: "नवौँ भाव",
    10: "दशौँ भाव",
    11: "एघारौँ भाव",
    12: "बाह्रौँ भाव"
};

function escapeHTML(value) {
    return String(value ?? "").replace(/[&<>"']/g, char => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#039;"
    })[char]);
}

function showStatus(message, type = "info") {
    const box = $("statusMessage");

    box.textContent = message;
    box.className = "status-message " + type;
}

function clearLocationResults() {
    $("locationResults").innerHTML = "";
}

function resetLocation() {
    selectedPlace = null;

    $("latitude").value = "";
    $("longitude").value = "";
    $("timezone").value = "";

    $("selectedLocation").textContent =
        "कृपया सूचीबाट आफ्नो जन्मस्थान छान्नुहोस्।";
}

function selectLocation(item) {
    selectedPlace = item;

    $("birthPlace").value = [
        item.name,
        item.admin1,
        item.country
    ].filter(Boolean).join(", ");

    $("latitude").value = item.lat;
    $("longitude").value = item.lon;
    $("timezone").value = item.timezone || "";

    $("selectedLocation").textContent =
        `चयन गरिएको स्थान: ${$("birthPlace").value} | ` +
        `समय क्षेत्र: ${item.timezone || "उपलब्ध छैन"}`;

    clearLocationResults();
}

async function searchLocation(query) {
    if (query.trim().length < 2) {
        clearLocationResults();
        return;
    }

    const box = $("locationResults");

    box.innerHTML = "<div class='location-item'>स्थान खोज्दै...</div>";

    try {
        const response = await fetch(
            `${API_BASE}/api/geocode?q=${encodeURIComponent(query)}`
        );

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || data.error || "स्थान खोज्न सकिएन।");
        }

        box.innerHTML = "";

        const results = data.results || [];

        if (results.length === 0) {
            box.innerHTML =
                "<div class='location-item'>स्थान भेटिएन। अर्को नाम प्रयास गर्नुहोस्।</div>";
            return;
        }

        results.forEach(item => {
            const button = document.createElement("button");

            button.type = "button";
            button.className = "location-item";

            button.textContent = [
                item.name,
                item.admin1,
                item.country
            ].filter(Boolean).join(", ");

            button.addEventListener("click", () => {
                selectLocation(item);
            });

            box.appendChild(button);
        });

    } catch (error) {
        box.innerHTML =
            `<div class="location-item">स्थान खोज्न समस्या: ${
                escapeHTML(error.message)
            }</div>`;
    }
}

$("birthPlace").addEventListener("input", () => {
    resetLocation();

    clearTimeout(searchTimer);

    const query = $("birthPlace").value;

    searchTimer = setTimeout(() => {
        searchLocation(query);
    }, 500);
});

$("birthPlace").addEventListener("keydown", event => {
    if (event.key === "Escape") {
        clearLocationResults();
    }
});

document.addEventListener("click", event => {
    if (
        !event.target.closest(".location-group")
    ) {
        clearLocationResults();
    }
});

// --------------------------------------------------
// FORM SUBMISSION
// --------------------------------------------------

$("birthForm").addEventListener("submit", async event => {
    event.preventDefault();

    const date = $("birthDate").value;
    const time = $("birthTime").value;
    const lat = $("latitude").value;
    const lon = $("longitude").value;
    const timezone = $("timezone").value;

    if (!date || !time) {
        showStatus("जन्ममिति र जन्मसमय भर्नुहोस्।", "error");
        return;
    }

    if (!selectedPlace || lat === "" || lon === "") {
        showStatus(
            "जन्मस्थान लेखेपछि आएको सूचीबाट स्थान छान्नुहोस्।",
            "error"
        );
        return;
    }

    const button = $("calculateButton");

    button.disabled = true;
    button.textContent = "कुण्डली गणना हुँदैछ...";

    $("resultSection").hidden = true;

    showStatus("जन्मकुण्डली गणना भइरहेको छ। कृपया पर्खनुहोस्।");

    const payload = {
        date,
        time,
        place: $("birthPlace").value,
        lat: Number(lat),
        lon: Number(lon),
        timezone
    };

    try {
        const response = await fetch(`${API_BASE}/api/chart`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(payload)
        });

        const data = await response.json();

        if (!response.ok || !data.success) {
            throw new Error(
                data.detail || data.error || "कुण्डली गणना असफल भयो।"
            );
        }

        chartData = data;

        displayChart(data);

        $("resultSection").hidden = false;

        showStatus(
            "जन्मकुण्डली सफलतापूर्वक गणना भयो।",
            "success"
        );

        $("resultSection").scrollIntoView({
            behavior: "smooth",
            block: "start"
        });

    } catch (error) {
        console.error("Chart error:", error);

        showStatus(
            "कुण्डली गणना गर्न सकिएन: " + error.message,
            "error"
        );

    } finally {
        button.disabled = false;
        button.textContent = "जन्मकुण्डली गणना गर्नुहोस्";
    }
});

// --------------------------------------------------
// DISPLAY MAIN CHART
// --------------------------------------------------

function displayChart(data) {
    $("birthSummary").textContent =
        `${data.birth.date} ${data.birth.time} | ` +
        `${data.birth.place} | ${data.birth.timezone}`;

    $("ascendantResult").textContent =
        `${data.ascendant.sign} (${data.ascendant.degree_text})`;

    $("moonSignResult").textContent =
        data.moon_sign;

    $("nakshatraResult").textContent =
        data.moon_nakshatra.name;

    $("padaResult").textContent =
        data.moon_nakshatra.pada + " चरण";

    displayPlanets(data.planets);
    displayHouses(data.houses);
    displayPanchang(data.panchang);
    displayAspects(data.aspects);
    displayCalculationInfo(data.calculation, data.ayanamsa);
    setupVargaSelector(data.vargas);
}

// --------------------------------------------------
// PLANET TABLE
// --------------------------------------------------

function displayPlanets(planets) {
    const body = $("planetTable");

    body.innerHTML = "";

    Object.entries(planets).forEach(([key, planet]) => {
        const state = [];

        if (planet.retrograde) state.push("वक्री");
        if (planet.combust) state.push("अस्त");

        if (planet.dignity) state.push(planet.dignity);

        const row = document.createElement("tr");

        row.innerHTML = `
            <td>${escapeHTML(planetNames[key] || key)}</td>
            <td>${escapeHTML(planet.sign)}</td>
            <td>${escapeHTML(planet.degree_text)}</td>
            <td>${escapeHTML(planet.nakshatra)}</td>
            <td>${escapeHTML(planet.pada)}</td>
            <td>${escapeHTML(planet.house)}</td>
            <td>${escapeHTML(state.join(" / ") || "सामान्य")}</td>
        `;

        body.appendChild(row);
    });
}

// --------------------------------------------------
// HOUSE TABLE
// --------------------------------------------------

function displayHouses(houses) {
    const body = $("houseTable");

    body.innerHTML = "";

    houses.forEach(house => {
        const row = document.createElement("tr");

        row.innerHTML = `
            <td>${houseNames[house.house] || house.house}</td>
            <td>${escapeHTML(house.sign)}</td>
            <td>${Number(house.degree).toFixed(4)}°</td>
        `;

        body.appendChild(row);
    });
}

// --------------------------------------------------
// PANCHANG
// --------------------------------------------------

function displayPanchang(panchang) {
    const box = $("panchangResult");

    const items = [
        ["तिथि", panchang.tithi],
        ["पक्ष", panchang.paksha],
        ["नक्षत्र", panchang.nakshatra],
        ["नक्षत्र चरण", panchang.nakshatra_pada],
        ["योग", panchang.yoga],
        ["करण", panchang.karana]
    ];

    box.innerHTML = items.map(item => `
        <div class="panchang-item">
            <span>${escapeHTML(item[0])}</span>
            <strong>${escapeHTML(item[1])}</strong>
        </div>
    `).join("");
}

// --------------------------------------------------
// ASPECTS
// --------------------------------------------------

function displayAspects(aspects) {
    const box = $("aspectResult");

    box.innerHTML = "";

    Object.entries(aspects).forEach(([planet, targets]) => {
        const div = document.createElement("div");

        const targetText = targets.map(target =>
            `${target.aspect} औँ दृष्टि → ${target.sign}`
        ).join(" | ");

        div.className = "aspect-item";

        div.innerHTML = `
            <strong>${escapeHTML(planetNames[planet] || planet)}</strong>
            <p>${escapeHTML(targetText)}</p>
        `;

        box.appendChild(div);
    });
}

// --------------------------------------------------
// CALCULATION INFORMATION
// --------------------------------------------------

function displayCalculationInfo(info, ayanamsa) {
    $("calculationInfo").innerHTML = `
        <p><strong>गणना प्रणाली:</strong>
        ${escapeHTML(info.engine)}</p>

        <p><strong>अयनांश:</strong>
        ${escapeHTML(info.ayanamsa)}</p>

        <p><strong>अयनांश मान:</strong>
        ${Number(ayanamsa).toFixed(6)}°</p>

        <p>${escapeHTML(info.varga_note)}</p>
    `;
}

// --------------------------------------------------
// VARGA CHARTS
// --------------------------------------------------

function setupVargaSelector(vargas) {
    const select = $("vargaSelect");

    select.innerHTML = "";

    for (let i = 1; i <= 60; i++) {
        const option = document.createElement("option");

        option.value = String(i);
        option.textContent = `D${i} - वर्ग कुण्डली`;

        select.appendChild(option);
    }

    select.value = "1";

    select.onchange = () => {
        displayVarga(vargas, Number(select.value));
    };

    displayVarga(vargas, 1);
    displayAllVargas(vargas);
}

function displayVarga(vargas, number) {
    const key = "D" + number;
    const chart = vargas[key];

    const box = $("vargaResult");

    if (!chart) {
        box.textContent = "यो कुण्डली उपलब्ध छैन।";
        return;
    }

    box.innerHTML = `
        <h4>${key} वर्ग कुण्डली</h4>
        <div class="table-wrap">
            <table>
                <thead>
                    <tr>
                        <th>ग्रह</th>
                        <th>राशि</th>
                    </tr>
                </thead>
                <tbody>
                    ${Object.entries(chart).map(([name, item]) => `
                        <tr>
                            <td>${escapeHTML(planetNames[name] || name)}</td>
                            <td>${escapeHTML(item.sign)}</td>
                        </tr>
                    `).join("")}
                </tbody>
            </table>
        </div>
    `;
}

function displayAllVargas(vargas) {
    const box = $("allVargasResult");

    box.innerHTML = "";

    for (let i = 1; i <= 60; i++) {
        const key = "D" + i;

        const details = document.createElement("details");

        details.innerHTML = `
            <summary>${key} वर्ग कुण्डली</summary>
            <div class="table-wrap">
                <table>
                    <thead>
                        <tr>
                            <th>ग्रह</th>
                            <th>राशि</th>
                        </tr>
                    </thead>
                    <tbody>
                        ${Object.entries(vargas[key] || {}).map(([name, item]) => `
                            <tr>
                                <td>${escapeHTML(planetNames[name] || name)}</td>
                                <td>${escapeHTML(item.sign)}</td>
                            </tr>
                        `).join("")}
                    </tbody>
                </table>
            </div>
        `;

        box.appendChild(details);
    }
                                }
