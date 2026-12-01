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

const dashaNames = {
    Ketu: "केतु",
    Venus: "शुक्र",
    Sun: "सूर्य",
    Moon: "चन्द्र",
    Mars: "मंगल",
    Rahu: "राहु",
    Jupiter: "बृहस्पति",
    Saturn: "शनि",
    Mercury: "बुध"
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
    if (!event.target.closest(".location-group")) {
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
            "जन्मकुण्डली सफल भयो। अब विम्शोत्तरी दशा गणना हुँदैछ...",
            "info"
        );

        // Calculate Vimshottari Dasha
        await loadAndDisplayDasha(payload);
        await loadAndDisplayAshtakavarga(payload);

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

// ==================================================
// VIMSHOTTARI DASHA
// ==================================================

function createDashaSection() {
    let section = $("dashaSection");

    if (section) return section;

    section = document.createElement("section");
    section.id = "dashaSection";
    section.className = "result-card";

    section.innerHTML = `
        <h3>🪐 विम्शोत्तरी दशा</h3>

        <div id="dashaLoading" class="status-message info">
            दशा गणना हुँदैछ...
        </div>

        <div id="dashaContent" hidden>
            <div id="dashaBirthSummary"></div>

            <h4 style="margin-top:18px;color:#54258a;">
                जन्म समयमा चलिरहेको दशा
            </h4>

            <div id="currentDashaResult"></div>

            <h4 style="margin-top:20px;color:#54258a;">
                जन्म महादशाको बाँकी अवधि
            </h4>

            <div id="dashaBalanceResult"></div>

            <h4 style="margin-top:20px;color:#54258a;">
                महादशा तालिका
            </h4>

            <div id="mahadashaResult"></div>

            <p style="font-size:12px;color:#766d82;margin-top:15px;">
                गणना आधार: 120 वर्षको विम्शोत्तरी चक्र,
                365.2425 दिनको वर्ष र लाहिरी अयनांश।
                यो ज्योतिषीय गणना हो।
            </p>
        </div>
    `;

    $("resultSection").appendChild(section);

    return section;
}

function formatDashaDate(value) {
    if (!value) return "—";

    return String(value)
        .replace("T", " ")
        .replace(/\+00:00$/, " UTC")
        .slice(0, 19);
}

function dashaLordName(lord) {
    return dashaNames[lord] || lord || "—";
}

function dashaPeriodTable(periods, level) {
    if (!Array.isArray(periods) || periods.length === 0) {
        return "<p>अवधि उपलब्ध छैन।</p>";
    }

    return `
        <div class="table-wrap">
            <table>
                <thead>
                    <tr>
                        <th>ग्रह</th>
                        <th>सुरु</th>
                        <th>समाप्त</th>
                        <th>दिन</th>
                    </tr>
                </thead>
                <tbody>
                    ${periods.map(period => `
                        <tr>
                            <td>${escapeHTML(dashaLordName(period.lord))}</td>
                            <td>${escapeHTML(formatDashaDate(period.start))}</td>
                            <td>${escapeHTML(formatDashaDate(period.end))}</td>
                            <td>${Number(period.duration_days || 0).toFixed(2)}</td>
                        </tr>
                        ${level === "antardasha" && Array.isArray(period.pratyantardasha)
                            ? `
                                <tr>
                                    <td colspan="4" style="white-space:normal;text-align:left;">
                                        <details>
                                            <summary>
                                                ${escapeHTML(dashaLordName(period.lord))}
                                                को प्रत्यन्तरदशा हेर्नुहोस्
                                            </summary>
                                            ${dashaPeriodTable(
                                                period.pratyantardasha,
                                                "pratyantardasha"
                                            )}
                                        </details>
                                    </td>
                                </tr>
                            `
                            : ""
                        }
                    `).join("")}
                </tbody>
            </table>
        </div>
    `;
}

function displayDasha(data) {
    if (!data || data.error) {
        throw new Error(data?.error || "दशाको नतिजा उपलब्ध भएन।");
    }

    const loading = $("dashaLoading");
    const content = $("dashaContent");

    loading.hidden = true;
    content.hidden = false;

    $("dashaBirthSummary").innerHTML = `
        <div class="panchang-grid">
            <div class="panchang-item">
                <span>जन्म नक्षत्र</span>
                <strong>${escapeHTML(data.nakshatra)}</strong>
            </div>
            <div class="panchang-item">
                <span>नक्षत्र स्वामी</span>
                <strong>${escapeHTML(dashaLordName(data.birth_dasha_lord))}</strong>
            </div>
            <div class="panchang-item">
                <span>नक्षत्र नम्बर</span>
                <strong>${escapeHTML(data.nakshatra_number)}</strong>
            </div>
        </div>
    `;

    const current = data.current_at_birth || {};

    $("currentDashaResult").innerHTML = `
        <div class="panchang-grid">
            <div class="panchang-item">
                <span>महादशा</span>
                <strong>${escapeHTML(dashaLordName(current.mahadasha?.lord))}</strong>
                <small>${escapeHTML(formatDashaDate(current.mahadasha?.start))}</small>
                <small>देखि ${escapeHTML(formatDashaDate(current.mahadasha?.end))}</small>
            </div>

            <div class="panchang-item">
                <span>अन्तर्दशा</span>
                <strong>${escapeHTML(dashaLordName(current.antardasha?.lord))}</strong>
                <small>${escapeHTML(formatDashaDate(current.antardasha?.start))}</small>
                <small>देखि ${escapeHTML(formatDashaDate(current.antardasha?.end))}</small>
            </div>

            <div class="panchang-item">
                <span>प्रत्यन्तर्दशा</span>
                <strong>${escapeHTML(dashaLordName(current.pratyantardasha?.lord))}</strong>
                <small>${escapeHTML(formatDashaDate(current.pratyantardasha?.start))}</small>
                <small>देखि ${escapeHTML(formatDashaDate(current.pratyantardasha?.end))}</small>
            </div>
        </div>
    `;

    $("dashaBalanceResult").innerHTML = `
        <div class="panchang-grid">
            <div class="panchang-item">
                <span>बाँकी वर्ष</span>
                <strong>${Number(data.mahadasha_balance_at_birth_years).toFixed(4)}</strong>
            </div>
            <div class="panchang-item">
                <span>बाँकी दिन</span>
                <strong>${Number(data.mahadasha_balance_at_birth_days).toFixed(2)}</strong>
            </div>
            <div class="panchang-item">
                <span>बितिसकेको वर्ष</span>
                <strong>${Number(data.mahadasha_elapsed_at_birth_years).toFixed(4)}</strong>
            </div>
        </div>
    `;

    const mahadashas = data.mahadashas || [];

    $("mahadashaResult").innerHTML = mahadashas.map(md => `
        <details>
            <summary>
                ${escapeHTML(dashaLordName(md.lord))}
                महादशा |
                ${escapeHTML(formatDashaDate(md.start))}
                देखि
                ${escapeHTML(formatDashaDate(md.end))}
            </summary>

            <p style="font-size:12px;margin:10px 0;">
                अवधि: ${Number(md.duration_days || 0).toFixed(2)} दिन
            </p>

            ${dashaPeriodTable(md.antardasha || [], "antardasha")}
        </details>
    `).join("");

    if (!mahadashas.length) {
        $("mahadashaResult").textContent =
            "महादशा विवरण उपलब्ध भएन।";
    }
}

async function loadAndDisplayDasha(payload) {
    const section = createDashaSection();

    $("dashaLoading").hidden = false;
    $("dashaLoading").textContent =
        "विम्शोत्तरी दशा गणना हुँदैछ...";

    $("dashaContent").hidden = true;

    try {
        const response = await fetch(`${API_BASE}/api/dasha`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(payload)
        });

        const result = await response.json();

        if (!response.ok || !result.success) {
            throw new Error(
                result.detail ||
                result.error ||
                result.dasha?.error ||
                "दशा गणना असफल भयो।"
            );
        }

        displayDasha(result.dasha);

    } catch (error) {
        console.error("Dasha error:", error);

        $("dashaLoading").hidden = false;
        $("dashaLoading").className = "status-message error";
        $("dashaLoading").textContent =
            "दशा गणना गर्न समस्या भयो: " + error.message;

        $("dashaContent").hidden = true;
    }
          }
// ==================================================
// ASHTAKAVARGA (BAV + SAV + SHODHANA)
// ==================================================

const signNamesNepali = [
    "मेष", "वृष", "मिथुन", "कर्कट",
    "सिंह", "कन्या", "तुला", "वृश्चिक",
    "धनु", "मकर", "कुम्भ", "मीन"
];

const ashtakavargaPlanetOrder = [
    "Sun", "Moon", "Mars", "Mercury",
    "Jupiter", "Venus", "Saturn"
];

function createAshtakavargaSection() {

    let section = $("ashtakavargaSection");

    if (section) return section;

    section = document.createElement("section");
    section.id = "ashtakavargaSection";
    section.className = "result-card";

    section.innerHTML = `
        <h3>🔱 अष्टकवर्ग विश्लेषण</h3>

        <div id="ashtakavargaLoading"
             class="status-message info">
            अष्टकवर्ग गणना हुँदैछ...
        </div>

        <div id="ashtakavargaContent" hidden>

            <h4>१. मूल सर्वाष्टकवर्ग (SAV)</h4>
            <div id="savSummary"></div>
            <div id="savTable"></div>

            <h4 style="margin-top:22px;">
                मूल सर्वाष्टकवर्ग विश्लेषण
            </h4>
            <div id="savAnalysis"></div>

            <h4 style="margin-top:25px;">
                २. भिन्नाष्टकवर्ग (BAV)
            </h4>
            <p>सात ग्रहको छुट्टाछुट्टै बिन्दु विवरण।</p>
            <div id="bavResult"></div>

            <h4 style="margin-top:28px;">
                ३. त्रिकोण शोधन
            </h4>
            <p>प्रत्येक ग्रहको BAV मा त्रिकोण शोधनपछिको परिणाम।</p>
            <div id="trikonaSummary"></div>
            <div id="trikonaBavResult"></div>
            <div id="trikonaSavResult"></div>

            <h4 style="margin-top:28px;">
                ४. एकाधिपत्य शोधन
            </h4>
            <p>त्रिकोण शोधनपछि एकाधिपत्य शोधन गरिएको परिणाम।</p>
            <div id="ekadhipatyaBavResult"></div>
            <div id="ekadhipatyaSavResult"></div>

            <div id="ashtakavargaNotes"
                 style="margin-top:20px;"></div>

        </div>
    `;

    $("resultSection").appendChild(section);

    return section;
}


// --------------------------------------------------
// REUSABLE SAV TABLE
// --------------------------------------------------

function renderSavTable(sav, containerId, title) {

    const box = $(containerId);

    if (!sav || !Array.isArray(sav.bindus)) {
        box.innerHTML = "<p>विवरण उपलब्ध छैन।</p>";
        return;
    }

    box.innerHTML = `
        <h5 style="margin:12px 0;">
            ${escapeHTML(title)}
        </h5>

        <div class="panchang-grid">
            <div class="panchang-item">
                <span>कुल बिन्दु</span>
                <strong>${Number(sav.total)}</strong>
            </div>
        </div>

        <div class="table-wrap">
            <table>
                <thead>
                    <tr>
                        <th>राशि</th>
                        <th>बिन्दु</th>
                    </tr>
                </thead>

                <tbody>
                    ${sav.bindus.map((value, index) => `
                        <tr>
                            <td>${signNamesNepali[index]}</td>
                            <td><strong>${Number(value)}</strong></td>
                        </tr>
                    `).join("")}
                </tbody>
            </table>
        </div>
    `;
}


// --------------------------------------------------
// BAV TABLES - SHOW ALL PLANETS
// --------------------------------------------------

function renderBavTables(bav, containerId, title) {

    const box = $(containerId);
    box.innerHTML = "";

    if (!bav) {
        box.innerHTML = "<p>विवरण उपलब्ध छैन।</p>";
        return;
    }

    const heading = document.createElement("h5");
    heading.textContent = title;
    heading.style.margin = "15px 0";

    box.appendChild(heading);

    ashtakavargaPlanetOrder.forEach(planet => {

        const item = bav[planet];

        if (!item || !Array.isArray(item.bindus)) {
            return;
        }

        const total = item.bindus.reduce(
            (sum, value) => sum + Number(value),
            0
        );

        const section = document.createElement("div");
        section.style.marginBottom = "22px";

        section.innerHTML = `
            <h5 style="margin:12px 0;">
                ${escapeHTML(planetNames[planet] || planet)}
                — कुल ${Number(item.total)} बिन्दु
            </h5>

            <div class="table-wrap">
                <table>
                    <thead>
                        <tr>
                            <th>राशि</th>
                            <th>बिन्दु</th>
                        </tr>
                    </thead>

                    <tbody>
                        ${item.bindus.map((value, index) => `
                            <tr>
                                <td>${signNamesNepali[index]}</td>
                                <td>${Number(value)}</td>
                            </tr>
                        `).join("")}
                    </tbody>
                </table>
            </div>

            <p style="font-size:12px;margin-top:6px;">
                तालिकाको जोड: ${total}
                ${total === Number(item.total)
                    ? "✓ कुल बिन्दुसँग मिल्यो"
                    : "⚠ कुल बिन्दुसँग मिलेन"}
            </p>
        `;

        box.appendChild(section);
    });
}


// --------------------------------------------------
// ORIGINAL SAV ANALYSIS
// --------------------------------------------------

function renderSavAnalysis(sav, analysis) {

    const box = $("savAnalysis");

    if (!sav || !Array.isArray(sav.bindus)) {
        box.innerHTML = "";
        return;
    }

    box.innerHTML = `
        <div class="panchang-grid">

            ${sav.bindus.map((value, index) => {

                const item = analysis?.[String(index)] || {};

                return `
                    <div class="panchang-item">
                        <span>${signNamesNepali[index]}</span>

                        <strong>
                            ${Number(value)} बिन्दु
                        </strong>

                        <small>
                            ${escapeHTML(item.level || "")}
                        </small>

                        <small>
                            ${escapeHTML(item.meaning || "")}
                        </small>
                    </div>
                `;

            }).join("")}

        </div>
    `;
}


// --------------------------------------------------
// DISPLAY ASHTAKAVARGA
// --------------------------------------------------

function displayAshtakavarga(result) {

    if (!result || result.error) {
        throw new Error(
            result?.error || "अष्टकवर्ग विवरण उपलब्ध भएन।"
        );
    }

    const bav = result.bhinnashtakavarga;
    const sav = result.sarvashtakavarga;

    if (!bav || !sav || !Array.isArray(sav.bindus)) {
        throw new Error("अष्टकवर्गको नतिजा अपूर्ण छ।");
    }

    $("ashtakavargaLoading").hidden = true;
    $("ashtakavargaContent").hidden = false;

    // 1. ORIGINAL SAV

    $("savSummary").innerHTML = `
        <div class="panchang-grid">

            <div class="panchang-item">
                <span>कुल सर्वाष्टकवर्ग बिन्दु</span>
                <strong>${Number(sav.total)}</strong>
            </div>

            <div class="panchang-item">
                <span>राशिको संख्या</span>
                <strong>१२</strong>
            </div>

            <div class="panchang-item">
                <span>योगदान गर्ने ग्रह</span>
                <strong>७</strong>
            </div>

        </div>
    `;

    renderSavTable(
        sav,
        "savTable",
        "मूल सर्वाष्टकवर्ग"
    );

    renderSavAnalysis(
        sav,
        result.analysis
    );

    // 2. ORIGINAL BAV

    renderBavTables(
        bav,
        "bavResult",
        "ग्रहगत मूल भिन्नाष्टकवर्ग"
    );

    // 3. TRIKONA SHODHANA

    const trikona = result.trikona_shodhana;

    if (trikona) {

        $("trikonaSummary").innerHTML = `
            <div class="panchang-item">
                <span>त्रिकोण शोधन</span>
                <strong>गणना उपलब्ध</strong>
            </div>
        `;

        renderBavTables(
            trikona.bhinnashtakavarga,
            "trikonaBavResult",
            "त्रिकोण शोधनपछिको BAV"
        );

        renderSavTable(
            trikona.sarvashtakavarga,
            "trikonaSavResult",
            "त्रिकोण शोधनपछिको SAV"
        );

    } else {

        $("trikonaSummary").textContent =
            "त्रिकोण शोधनको विवरण उपलब्ध छैन।";

    }

    // 4. EKADHIPATYA SHODHANA

    const ekadhipatya = result.ekadhipatya_shodhana;

    if (ekadhipatya) {

        renderBavTables(
            ekadhipatya.bhinnashtakavarga,
            "ekadhipatyaBavResult",
            "एकाधिपत्य शोधनपछिको BAV"
        );

        renderSavTable(
            ekadhipatya.sarvashtakavarga,
            "ekadhipatyaSavResult",
            "एकाधिपत्य शोधनपछिको SAV"
        );

    } else {

        $("ekadhipatyaBavResult").textContent =
            "एकाधिपत्य शोधनको विवरण उपलब्ध छैन।";

        $("ekadhipatyaSavResult").innerHTML = "";

    }

    // 5. NOTES

    const notes = result.notes || [];

    $("ashtakavargaNotes").innerHTML = `
        <h5>गणना सम्बन्धी जानकारी</h5>

        <ul style="padding-left:20px;">
            ${notes.map(note => `
                <li>${escapeHTML(note)}</li>
            `).join("")}
        </ul>
    `;
}


// --------------------------------------------------
// LOAD ASHTAKAVARGA FROM SERVER
// --------------------------------------------------

async function loadAndDisplayAshtakavarga(payload) {

    createAshtakavargaSection();

    $("ashtakavargaLoading").hidden = false;

    $("ashtakavargaLoading").className =
        "status-message info";

    $("ashtakavargaLoading").textContent =
        "अष्टकवर्ग गणना हुँदैछ...";

    $("ashtakavargaContent").hidden = true;

    try {

        const response = await fetch(
            `${API_BASE}/api/strength`,
            {
                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify(payload)
            }
        );

        const result = await response.json();

        if (!response.ok || !result.success) {

            throw new Error(
                result.detail ||
                result.error ||
                "अष्टकवर्ग गणना असफल भयो।"
            );

        }

        displayAshtakavarga(result.ashtakavarga);

    } catch (error) {

        console.error("Ashtakavarga error:", error);

        $("ashtakavargaLoading").hidden = false;

        $("ashtakavargaLoading").className =
            "status-message error";

        $("ashtakavargaLoading").textContent =
            "अष्टकवर्ग गणना गर्न समस्या भयो: " +
            error.message;

        $("ashtakavargaContent").hidden = true;

    }
}
/* ==========================================
   NEPALI JYOTISH
   SEPARATE LANGUAGE SYSTEM
   Calendar + Kundali
========================================== */

(function () {
    "use strict";

    const translations = {

        ne: {
            calendar: "नेपाली पात्रो",
            kundali: "जन्मकुण्डली",
            panchanga: "पञ्चाङ्ग",
            rashifal: "राशिफल",
            dasha: "दशा तथा गोचर",
            matching: "विवाह मिलान",
            calendarLanguage: "पात्रोको भाषा",
            kundaliLanguage: "ज्योतिष तथा कुण्डलीको भाषा"
        },

        hi: {
            calendar: "नेपाली पंचांग",
            kundali: "जन्मकुंडली",
            panchanga: "पंचांग",
            rashifal: "राशिफल",
            dasha: "दशा तथा गोचर",
            matching: "विवाह मिलान",
            calendarLanguage: "पंचांग की भाषा",
            kundaliLanguage: "ज्योतिष तथा कुंडली की भाषा"
        },

        en: {
            calendar: "Nepali Calendar",
            kundali: "Birth Chart",
            panchanga: "Panchanga",
            rashifal: "Horoscope",
            dasha: "Dasha & Transit",
            matching: "Marriage Matching",
            calendarLanguage: "Calendar Language",
            kundaliLanguage: "Astrology & Kundali Language"
        },

        sa: {
            calendar: "नेपाली पञ्चाङ्गम्",
            kundali: "जन्मकुण्डली",
            panchanga: "पञ्चाङ्गम्",
            rashifal: "राशिफलम्",
            dasha: "दशा तथा गोचरः",
            matching: "विवाहमेलनम्",
            calendarLanguage: "पञ्चाङ्गस्य भाषा",
            kundaliLanguage: "ज्योतिषस्य कुण्डल्याश्च भाषा"
        }
    };


    /* LANGUAGE SELECTORS */

    const calendarSelector =
        document.getElementById("calendarLanguage");

    const kundaliSelector =
        document.getElementById("kundaliLanguage");


    /* SAVE SELECTED LANGUAGES */

    function saveLanguage(type, language) {

        if (!translations[language]) {
            return;
        }

        localStorage.setItem(
            "nepaliJyotish_" + type + "_language",
            language
        );

        document.documentElement.setAttribute(
            type === "calendar" ?
            "data-calendar-language" :
            "data-kundali-language",
            language
        );

        document.dispatchEvent(
            new CustomEvent("jyotishLanguageChanged", {
                detail: {
                    type: type,
                    language: language
                }
            })
        );
    }


    /* APPLY MENU LANGUAGE */

    function applyKundaliLanguage(language) {

        const words = translations[language];

        if (!words) return;

        const menu = document.querySelectorAll(
            ".main-navigation a"
        );

        const menuKeys = [
            "calendar",
            "kundali",
            "panchanga",
            "rashifal",
            "dasha",
            "matching"
        ];

        menu.forEach(function (item, index) {

            if (menuKeys[index]) {
                item.textContent =
                    words[menuKeys[index]];
            }

        });

        const kundaliLabel = document.querySelector(
            'label[for="kundaliLanguage"]'
        );

        if (kundaliLabel) {
            kundaliLabel.textContent =
                words.kundaliLanguage;
        }
    }


    /* APPLY CALENDAR LANGUAGE */

    function applyCalendarLanguage(language) {

        const words = translations[language];

        if (!words) return;

        const calendarLabel = document.querySelector(
            'label[for="calendarLanguage"]'
        );

        if (calendarLabel) {
            calendarLabel.textContent =
                words.calendarLanguage;
        }
    }


    /* INITIALIZE LANGUAGE SETTINGS */

    function initializeLanguages() {

        const savedCalendar =
            localStorage.getItem(
                "nepaliJyotish_calendar_language"
            ) || "ne";

        const savedKundali =
            localStorage.getItem(
                "nepaliJyotish_kundali_language"
            ) || "ne";


        if (calendarSelector) {

            calendarSelector.value = savedCalendar;

            applyCalendarLanguage(savedCalendar);

            saveLanguage("calendar", savedCalendar);

            calendarSelector.addEventListener(
                "change",
                function () {

                    const language = this.value;

                    applyCalendarLanguage(language);

                    saveLanguage("calendar", language);
                }
            );
        }


        if (kundaliSelector) {

            kundaliSelector.value = savedKundali;

            applyKundaliLanguage(savedKundali);

            saveLanguage("kundali", savedKundali);

            kundaliSelector.addEventListener(
                "change",
                function () {

                    const language = this.value;

                    applyKundaliLanguage(language);

                    saveLanguage("kundali", language);
                }
            );
        }
    }


    if (document.readyState === "loading") {

        document.addEventListener(
            "DOMContentLoaded",
            initializeLanguages
        );

    } else {

        initializeLanguages();

    }

})();
/* ==========================================
   NEPALI JYOTISH
   CALENDAR MULTI-LANGUAGE SYSTEM
========================================== */

(function () {
    "use strict";

    const calendarTranslations = {

        ne: {
            title: "नेपाली पात्रो",
            today: "आजको नेपाली मिति",
            previous: "‹ अघिल्लो",
            next: "अर्को ›",
            convertTitle: "अंग्रेजी मितिबाट नेपाली मिति",
            dateLabel: "अंग्रेजी मिति छान्नुहोस्",
            convertButton: "नेपाली मिति निकाल्नुहोस्",
            weekdays: ["आइत", "सोम", "मङ्गल", "बुध", "बिही", "शुक्र", "शनि"]
        },

        hi: {
            title: "नेपाली पंचांग",
            today: "आज की नेपाली तिथि",
            previous: "‹ पिछला",
            next: "अगला ›",
            convertTitle: "अंग्रेजी तिथि से नेपाली तिथि",
            dateLabel: "अंग्रेजी तिथि चुनें",
            convertButton: "नेपाली तिथि निकालें",
            weekdays: ["रवि", "सोम", "मंगल", "बुध", "गुरु", "शुक्र", "शनि"]
        },

        en: {
            title: "Nepali Calendar",
            today: "Today's Nepali Date",
            previous: "‹ Previous",
            next: "Next ›",
            convertTitle: "Convert English Date to Nepali Date",
            dateLabel: "Select English Date",
            convertButton: "Convert to Nepali Date",
            weekdays: ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]
        },

        sa: {
            title: "नेपाली पञ्चाङ्गम्",
            today: "अद्यतन नेपाली तिथिः",
            previous: "‹ पूर्वमासः",
            next: "अग्रिममासः ›",
            convertTitle: "आङ्ग्लतिथेः नेपालीतिथौ परिवर्तनम्",
            dateLabel: "आङ्ग्लतिथिं चिनुत",
            convertButton: "नेपालीतिथिं ज्ञातुम्",
            weekdays: ["रवि", "सोम", "मङ्गल", "बुध", "गुरु", "शुक्र", "शनि"]
        }
    };


    const monthNames = {

        ne: [
            "बैशाख", "जेठ", "असार", "साउन",
            "भदौ", "असोज", "कार्तिक", "मंसिर",
            "पुष", "माघ", "फागुन", "चैत"
        ],

        hi: [
            "बैशाख", "जेठ", "आषाढ़", "श्रावण",
            "भाद्र", "आश्विन", "कार्तिक", "मार्गशीर्ष",
            "पौष", "माघ", "फाल्गुन", "चैत्र"
        ],

        en: [
            "Baisakh", "Jestha", "Ashadh", "Shrawan",
            "Bhadra", "Ashwin", "Kartik", "Mangsir",
            "Poush", "Magh", "Falgun", "Chaitra"
        ],

        sa: [
            "वैशाखः", "ज्येष्ठः", "आषाढः", "श्रावणः",
            "भाद्रपदः", "आश्विनः", "कार्तिकः", "मार्गशीर्षः",
            "पौषः", "माघः", "फाल्गुनः", "चैत्रः"
        ]
    };


    const nepaliDigits = "०१२३४५६७८९";
    const englishDigits = "0123456789";

    let currentCalendarLanguage = "ne";


    function convertDigits(text, language) {

        if (language === "ne" || language === "sa") {
            return text.replace(/[0-9]/g, digit =>
                nepaliDigits[Number(digit)]
            );
        }

        return text.replace(/[०-९]/g, digit =>
            englishDigits[nepaliDigits.indexOf(digit)]
        );
    }


    function translateMonths(text, language) {

        const sourceNames = [
            "Baisakh", "Jestha", "Ashadh", "Shrawan",
            "Bhadra", "Ashwin", "Kartik", "Mangsir",
            "Poush", "Magh", "Falgun", "Chaitra"
        ];

        const nepaliNames = [
            "बैशाख", "जेठ", "असार", "साउन",
            "भदौ", "असोज", "कार्तिक", "मंसिर",
            "पुष", "माघ", "फागुन", "चैत"
        ];

        sourceNames.forEach(function (name, index) {

            const alternatives = [
                name,
                name.toLowerCase(),
                nepaliNames[index]
            ];

            alternatives.forEach(function (source) {

                text = text.replace(
                    new RegExp(source, "gi"),
                    monthNames[language][index]
                );

            });

        });

        return text;
    }


    function translateCalendar() {

        const words = calendarTranslations[
            currentCalendarLanguage
        ];

        if (!words) return;


        const setText = function (selector, value) {

            const element = document.querySelector(selector);

            if (element) {
                element.textContent = value;
            }

        };


        setText("#nepaliCalendar > h2", words.title);

        setText(
            ".calendar-today > p:first-child",
            words.today
        );

        setText(
            "#previousBSMonth",
            words.previous
        );

        setText(
            "#nextBSMonth",
            words.next
        );

        setText(
            ".ad-converter h3",
            words.convertTitle
        );

        setText(
            'label[for="adDateInput"]',
            words.dateLabel
        );

        setText(
            "#convertADDate",
            words.convertButton
        );


        const weekdayCells = document.querySelectorAll(
            ".bs-calendar-table thead th"
        );

        weekdayCells.forEach(function (cell, index) {

            if (words.weekdays[index]) {
                cell.textContent = words.weekdays[index];
            }

        });


        const dateElements = document.querySelectorAll(
            "#calendarTodayBS, #calendarTodayAD, " +
            "#calendarMonthTitle, #bsCalendarBody, " +
            "#convertedBSDate, #calendarStatus"
        );

        dateElements.forEach(function (element) {

            element.textContent = translateMonths(
                element.textContent,
                currentCalendarLanguage
            );

            element.textContent = convertDigits(
                element.textContent,
                currentCalendarLanguage
            );

        });

    }


    function changeCalendarLanguage(language) {

        if (!calendarTranslations[language]) return;

        currentCalendarLanguage = language;

        localStorage.setItem(
            "nepaliJyotish_calendar_language",
            language
        );

        translateCalendar();

    }


    document.addEventListener(
        "jyotishLanguageChanged",
        function (event) {

            if (event.detail.type === "calendar") {
                changeCalendarLanguage(
                    event.detail.language
                );
            }

        }
    );


    document.addEventListener(
        "DOMContentLoaded",
        function () {

            const savedLanguage =
                localStorage.getItem(
                    "nepaliJyotish_calendar_language"
                ) || "ne";

            currentCalendarLanguage = savedLanguage;

            const calendar = document.getElementById(
                "nepaliCalendar"
            );

            if (calendar) {

                const observer = new MutationObserver(
                    function () {
                        translateCalendar();
                    }
                );

                observer.observe(calendar, {
                    childList: true,
                    subtree: true,
                    characterData: true
                });

            }

            translateCalendar();

        }
    );

})();
