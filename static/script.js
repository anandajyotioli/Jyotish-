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
/* ==================================================
   NEPALI JYOTISH
   KUNDALI MULTILINGUAL ENGINE
   NE / HI / EN / SA
================================================== */

(function () {
    "use strict";

    const selector = document.getElementById("kundaliLanguage");

    if (!selector) return;

    const dictionaries = {

        ne: {
            "नेपाली ज्योतिष": "नेपाली ज्योतिष",
            "वैदिक ज्योतिष तथा जन्मकुण्डली": "वैदिक ज्योतिष तथा जन्मकुण्डली",
            "नेपाली पात्रो": "नेपाली पात्रो",
            "ज्योतिष / जन्मकुण्डली": "ज्योतिष / जन्मकुण्डली",
            "भाषा": "भाषा",
            "जन्मकुण्डली निर्माण": "जन्मकुण्डली निर्माण",
            "जन्म विवरण राखेर वैदिक ज्योतिषीय गणना गर्नुहोस्।": "जन्म विवरण राखेर वैदिक ज्योतिषीय गणना गर्नुहोस्।",
            "जन्म विवरण": "जन्म विवरण",
            "सही जन्म मिति, समय र स्थान राख्नुहोस्।": "सही जन्म मिति, समय र स्थान राख्नुहोस्।",
            "जन्म मिति": "जन्म मिति",
            "जन्म समय": "जन्म समय",
            "जन्मस्थान खोज्नुहोस्": "जन्मस्थान खोज्नुहोस्",
            "प्रदेश": "प्रदेश",
            "जिल्ला": "जिल्ला",
            "स्थानीय तह": "स्थानीय तह",
            "प्रदेश छान्नुहोस्": "प्रदेश छान्नुहोस्",
            "पहिले प्रदेश छान्नुहोस्": "पहिले प्रदेश छान्नुहोस्",
            "पहिले जिल्ला छान्नुहोस्": "पहिले जिल्ला छान्नुहोस्",
            "जन्मकुण्डली गणना गर्नुहोस्": "जन्मकुण्डली गणना गर्नुहोस्",
            "तपाईंको जन्मकुण्डली": "तपाईंको जन्मकुण्डली",
            "लग्न": "लग्न",
            "चन्द्र राशि": "चन्द्र राशि",
            "नक्षत्र": "नक्षत्र",
            "नक्षत्र पाद": "नक्षत्र पाद",
            "ग्रहस्थिति": "ग्रहस्थिति",
            "ग्रह": "ग्रह",
            "राशि": "राशि",
            "अंश": "अंश",
            "भाव": "भाव",
            "स्थिति": "स्थिति",
            "१२ भाव विश्लेषण": "१२ भाव विश्लेषण",
            "जन्म पञ्चाङ्ग": "जन्म पञ्चाङ्ग",
            "तिथि": "तिथि",
            "पक्ष": "पक्ष",
            "नक्षत्र चरण": "नक्षत्र चरण",
            "योग": "योग",
            "करण": "करण",
            "वर्ग कुण्डली D1–D60": "वर्ग कुण्डली D1–D60",
            "वर्ग कुण्डली छान्नुहोस्": "वर्ग कुण्डली छान्नुहोस्",
            "ग्रह दृष्टि": "ग्रह दृष्टि",
            "गणना जानकारी": "गणना जानकारी",
            "गणना प्रणाली:": "गणना प्रणाली:",
            "अयनांश:": "अयनांश:",
            "अयनांश मान:": "अयनांश मान:",
            "विम्शोत्तरी दशा": "विम्शोत्तरी दशा",
            "अष्टकवर्ग विश्लेषण": "अष्टकवर्ग विश्लेषण",
            "जन्म नक्षत्र": "जन्म नक्षत्र",
            "नक्षत्र स्वामी": "नक्षत्र स्वामी",
            "नक्षत्र नम्बर": "नक्षत्र नम्बर",
            "महादशा": "महादशा",
            "अन्तर्दशा": "अन्तर्दशा",
            "प्रत्यन्तर्दशा": "प्रत्यन्तर्दशा",
            "सुरु": "सुरु",
            "समाप्त": "समाप्त",
            "दिन": "दिन",
            "कुल बिन्दु": "कुल बिन्दु",
            "कुल सर्वाष्टकवर्ग बिन्दु": "कुल सर्वाष्टकवर्ग बिन्दु",
            "राशिको संख्या": "राशिको संख्या",
            "योगदान गर्ने ग्रह": "योगदान गर्ने ग्रह",
            "गणना सम्बन्धी जानकारी": "गणना सम्बन्धी जानकारी",
            "वक्री": "वक्री",
            "अस्त": "अस्त",
            "सामान्य": "सामान्य",
            "चरण": "चरण",
            "उपलब्ध छैन": "उपलब्ध छैन",
            "यो कुण्डली उपलब्ध छैन।": "यो कुण्डली उपलब्ध छैन।",
            "विवरण उपलब्ध छैन।": "विवरण उपलब्ध छैन।",
            "महादशा विवरण उपलब्ध भएन।": "महादशा विवरण उपलब्ध भएन।",
            "कुण्डली गणना हुँदैछ...": "कुण्डली गणना हुँदैछ...",
            "जन्मकुण्डली गणना भइरहेको छ। कृपया पर्खनुहोस्।": "जन्मकुण्डली गणना भइरहेको छ। कृपया पर्खनुहोस्।",
            "जन्ममिति र जन्मसमय भर्नुहोस्।": "जन्ममिति र जन्मसमय भर्नुहोस्।",
            "जन्मस्थान लेखेपछि आएको सूचीबाट स्थान छान्नुहोस्।": "जन्मस्थान लेखेपछि आएको सूचीबाट स्थान छान्नुहोस्।",
            "जन्मकुण्डली सफल भयो। अब विम्शोत्तरी दशा गणना हुँदैछ...": "जन्मकुण्डली सफल भयो। अब विम्शोत्तरी दशा गणना हुँदैछ..."
        },

        en: {
            "नेपाली ज्योतिष": "Nepali Jyotish",
            "वैदिक ज्योतिष तथा जन्मकुण्डली": "Vedic Astrology & Birth Chart",
            "नेपाली पात्रो": "Nepali Calendar",
            "ज्योतिष / जन्मकुण्डली": "Astrology / Birth Chart",
            "भाषा": "Language",
            "जन्मकुण्डली निर्माण": "Birth Chart Generation",
            "जन्म विवरण राखेर वैदिक ज्योतिषीय गणना गर्नुहोस्।": "Enter your birth details for Vedic astrology calculations.",
            "जन्म विवरण": "Birth Details",
            "सही जन्म मिति, समय र स्थान राख्नुहोस्।": "Enter your accurate date, time and place of birth.",
            "जन्म मिति": "Date of Birth",
            "जन्म समय": "Time of Birth",
            "जन्मस्थान खोज्नुहोस्": "Search Birth Place",
            "प्रदेश": "Province",
            "जिल्ला": "District",
            "स्थानीय तह": "Local Level",
            "प्रदेश छान्नुहोस्": "Select Province",
            "पहिले प्रदेश छान्नुहोस्": "Select Province First",
            "पहिले जिल्ला छान्नुहोस्": "Select District First",
            "जन्मकुण्डली गणना गर्नुहोस्": "Calculate Birth Chart",
            "तपाईंको जन्मकुण्डली": "Your Birth Chart",
            "लग्न": "Ascendant",
            "चन्द्र राशि": "Moon Sign",
            "नक्षत्र": "Nakshatra",
            "नक्षत्र पाद": "Nakshatra Pada",
            "ग्रहस्थिति": "Planetary Positions",
            "ग्रह": "Planet",
            "राशि": "Sign",
            "अंश": "Degree",
            "भाव": "House",
            "स्थिति": "Status",
            "१२ भाव विश्लेषण": "12 Houses Analysis",
            "जन्म पञ्चाङ्ग": "Birth Panchanga",
            "तिथि": "Tithi",
            "पक्ष": "Paksha",
            "नक्षत्र चरण": "Nakshatra Pada",
            "योग": "Yoga",
            "करण": "Karana",
            "वर्ग कुण्डली D1–D60": "Divisional Charts D1–D60",
            "वर्ग कुण्डली छान्नुहोस्": "Select Divisional Chart",
            "ग्रह दृष्टि": "Planetary Aspects",
            "गणना जानकारी": "Calculation Information",
            "गणना प्रणाली:": "Calculation System:",
            "अयनांश:": "Ayanamsa:",
            "अयनांश मान:": "Ayanamsa Value:",
            "विम्शोत्तरी दशा": "Vimshottari Dasha",
            "अष्टकवर्ग विश्लेषण": "Ashtakavarga Analysis",
            "जन्म नक्षत्र": "Birth Nakshatra",
            "नक्षत्र स्वामी": "Nakshatra Lord",
            "नक्षत्र नम्बर": "Nakshatra Number",
            "महादशा": "Mahadasha",
            "अन्तर्दशा": "Antardasha",
            "प्रत्यन्तर्दशा": "Pratyantardasha",
            "सुरु": "Start",
            "समाप्त": "End",
            "दिन": "Days",
            "कुल बिन्दु": "Total Points",
            "कुल सर्वाष्टकवर्ग बिन्दु": "Total Sarvashtakavarga Points",
            "राशिको संख्या": "Number of Signs",
            "योगदान गर्ने ग्रह": "Contributing Planets",
            "गणना सम्बन्धी जानकारी": "Calculation Notes",
            "वक्री": "Retrograde",
            "अस्त": "Combust",
            "सामान्य": "Normal",
            "चरण": "Pada",
            "उपलब्ध छैन": "Not Available",
            "यो कुण्डली उपलब्ध छैन।": "This chart is not available.",
            "विवरण उपलब्ध छैन।": "Details are not available.",
            "महादशा विवरण उपलब्ध भएन।": "Mahadasha details are not available.",
            "कुण्डली गणना हुँदैछ...": "Calculating birth chart...",
            "जन्मकुण्डली गणना भइरहेको छ। कृपया पर्खनुहोस्।": "Your birth chart is being calculated. Please wait.",
            "जन्ममिति र जन्मसमय भर्नुहोस्।": "Please enter your date and time of birth.",
            "जन्मस्थान लेखेपछि आएको सूचीबाट स्थान छान्नुहोस्।": "Please select a location from the search results.",
            "जन्मकुण्डली सफल भयो। अब विम्शोत्तरी दशा गणना हुँदैछ...": "Birth chart calculated. Now calculating Vimshottari Dasha..."
        },

        hi: {
            "नेपाली ज्योतिष": "नेपाली ज्योतिष",
            "वैदिक ज्योतिष तथा जन्मकुण्डली": "वैदिक ज्योतिष तथा जन्मकुंडली",
            "नेपाली पात्रो": "नेपाली पंचांग",
            "ज्योतिष / जन्मकुण्डली": "ज्योतिष / जन्मकुंडली",
            "भाषा": "भाषा",
            "जन्मकुण्डली निर्माण": "जन्मकुंडली निर्माण",
            "जन्म विवरण राखेर वैदिक ज्योतिषीय गणना गर्नुहोस्।": "जन्म विवरण भरकर वैदिक ज्योतिषीय गणना करें।",
            "जन्म विवरण": "जन्म विवरण",
            "सही जन्म मिति, समय र स्थान राख्नुहोस्।": "सही जन्म तिथि, समय और स्थान दर्ज करें।",
            "जन्म मिति": "जन्म तिथि",
            "जन्म समय": "जन्म समय",
            "जन्मस्थान खोज्नुहोस्": "जन्म स्थान खोजें",
            "प्रदेश": "प्रदेश",
            "जिल्ला": "जिला",
            "स्थानीय तह": "स्थानीय निकाय",
            "प्रदेश छान्नुहोस्": "प्रदेश चुनें",
            "पहिले प्रदेश छान्नुहोस्": "पहले प्रदेश चुनें",
            "पहिले जिल्ला छान्नुहोस्": "पहले जिला चुनें",
            "जन्मकुण्डली गणना गर्नुहोस्": "जन्मकुंडली की गणना करें",
            "तपाईंको जन्मकुण्डली": "आपकी जन्मकुंडली",
            "लग्न": "लग्न",
            "चन्द्र राशि": "चंद्र राशि",
            "नक्षत्र": "नक्षत्र",
            "नक्षत्र पाद": "नक्षत्र चरण",
            "ग्रहस्थिति": "ग्रह स्थिति",
            "ग्रह": "ग्रह",
            "राशि": "राशि",
            "अंश": "अंश",
            "भाव": "भाव",
            "स्थिति": "स्थिति",
            "१२ भाव विश्लेषण": "12 भाव विश्लेषण",
            "जन्म पञ्चाङ्ग": "जन्म पंचांग",
            "तिथि": "तिथि",
            "पक्ष": "पक्ष",
            "नक्षत्र चरण": "नक्षत्र चरण",
            "योग": "योग",
            "करण": "करण",
            "वर्ग कुण्डली D1–D60": "वर्ग कुंडली D1–D60",
            "वर्ग कुण्डली छान्नुहोस्": "वर्ग कुंडली चुनें",
            "ग्रह दृष्टि": "ग्रह दृष्टि",
            "गणना जानकारी": "गणना जानकारी",
            "गणना प्रणाली:": "गणना प्रणाली:",
            "अयनांश:": "अयनांश:",
            "अयनांश मान:": "अयनांश मान:",
            "विम्शोत्तरी दशा": "विंशोत्तरी दशा",
            "अष्टकवर्ग विश्लेषण": "अष्टकवर्ग विश्लेषण",
            "जन्म नक्षत्र": "जन्म नक्षत्र",
            "नक्षत्र स्वामी": "नक्षत्र स्वामी",
            "नक्षत्र नम्बर": "नक्षत्र संख्या",
            "महादशा": "महादशा",
            "अन्तर्दशा": "अंतर्दशा",
            "प्रत्यन्तर्दशा": "प्रत्यंतरदशा",
            "सुरु": "आरंभ",
            "समाप्त": "समाप्त",
            "दिन": "दिन",
            "कुल बिन्दु": "कुल बिंदु",
            "कुल सर्वाष्टकवर्ग बिन्दु": "कुल सर्वाष्टकवर्ग बिंदु",
            "राशिको संख्या": "राशियों की संख्या",
            "योगदान गर्ने ग्रह": "योगदान देने वाले ग्रह",
            "गणना सम्बन्धी जानकारी": "गणना संबंधी जानकारी",
            "वक्री": "वक्री",
            "अस्त": "अस्त",
            "सामान्य": "सामान्य",
            "चरण": "चरण",
            "उपलब्ध छैन": "उपलब्ध नहीं",
            "यो कुण्डली उपलब्ध छैन।": "यह कुंडली उपलब्ध नहीं है।",
            "विवरण उपलब्ध छैन।": "विवरण उपलब्ध नहीं है।",
            "महादशा विवरण उपलब्ध भएन।": "महादशा विवरण उपलब्ध नहीं है।",
            "कुण्डली गणना हुँदैछ...": "कुंडली की गणना हो रही है...",
            "जन्मकुण्डली गणना भइरहेको छ। कृपया पर्खनुहोस्।": "जन्मकुंडली की गणना हो रही है। कृपया प्रतीक्षा करें।",
            "जन्ममिति र जन्मसमय भर्नुहोस्।": "जन्म तिथि और समय भरें।",
            "जन्मस्थान लेखेपछि आएको सूचीबाट स्थान छान्नुहोस्।": "जन्म स्थान लिखने के बाद सूची से स्थान चुनें।",
            "जन्मकुण्डली सफल भयो। अब विम्शोत्तरी दशा गणना हुँदैछ...": "जन्मकुंडली तैयार है। अब विंशोत्तरी दशा की गणना हो रही है..."
        },

        sa: {
            "नेपाली ज्योतिष": "नेपाली ज्योतिषम्",
            "वैदिक ज्योतिष तथा जन्मकुण्डली": "वैदिकज्योतिषं जन्मकुण्डली च",
            "नेपाली पात्रो": "नेपाली पञ्चाङ्गम्",
            "ज्योतिष / जन्मकुण्डली": "ज्योतिषम् / जन्मकुण्डली",
            "भाषा": "भाषा",
            "जन्मकुण्डली निर्माण": "जन्मकुण्डली निर्माणम्",
            "जन्म विवरण राखेर वैदिक ज्योतिषीय गणना गर्नुहोस्।": "जन्मविवरणं दत्त्वा वैदिकज्योतिषगणनां कुर्वन्तु।",
            "जन्म विवरण": "जन्मविवरणम्",
            "सही जन्म मिति, समय र स्थान राख्नुहोस्।": "सम्यक् जन्मतिथिं समयं स्थानं च लिखन्तु।",
            "जन्म मिति": "जन्मतिथिः",
            "जन्म समय": "जन्मसमयः",
            "जन्मस्थान खोज्नुहोस्": "जन्मस्थानं अन्विष्यताम्",
            "प्रदेश": "प्रदेशः",
            "जिल्ला": "जनपदः",
            "स्थानीय तह": "स्थानीयप्रशासनम्",
            "प्रदेश छान्नुहोस्": "प्रदेशं चिनुत",
            "पहिले प्रदेश छान्नुहोस्": "प्रथमं प्रदेशं चिनुत",
            "पहिले जिल्ला छान्नुहोस्": "प्रथमं जनपदं चिनुत",
            "जन्मकुण्डली गणना गर्नुहोस्": "जन्मकुण्डलीं गणयन्तु",
            "तपाईंको जन्मकुण्डली": "भवतः जन्मकुण्डली",
            "लग्न": "लग्नम्",
            "चन्द्र राशि": "चन्द्रराशिः",
            "नक्षत्र": "नक्षत्रम्",
            "नक्षत्र पाद": "नक्षत्रपादः",
            "ग्रहस्थिति": "ग्रहस्थितिः",
            "ग्रह": "ग्रहः",
            "राशि": "राशिः",
            "अंश": "अंशः",
            "भाव": "भावः",
            "स्थिति": "स्थितिः",
            "१२ भाव विश्लेषण": "द्वादशभावविश्लेषणम्",
            "जन्म पञ्चाङ्ग": "जन्मपञ्चाङ्गम्",
            "तिथि": "तिथिः",
            "पक्ष": "पक्षः",
            "नक्षत्र चरण": "नक्षत्रपादः",
            "योग": "योगः",
            "करण": "करणम्",
            "वर्ग कुण्डली D1–D60": "वर्गकुण्डली D1–D60",
            "वर्ग कुण्डली छान्नुहोस्": "वर्गकुण्डलीं चिनुत",
            "ग्रह दृष्टि": "ग्रहदृष्टिः",
            "गणना जानकारी": "गणनाविवरणम्",
            "गणना प्रणाली:": "गणनापद्धतिः:",
            "अयनांश:": "अयनांशः:",
            "अयनांश मान:": "अयनांशमानम्:",
            "विम्शोत्तरी दशा": "विंशोत्तरीदशा",
            "अष्टकवर्ग विश्लेषण": "अष्टकवर्गविश्लेषणम्",
            "जन्म नक्षत्र": "जन्मनक्षत्रम्",
            "नक्षत्र स्वामी": "नक्षत्राधिपतिः",
            "नक्षत्र नम्बर": "नक्षत्रसंख्या",
            "महादशा": "महादशा",
            "अन्तर्दशा": "अन्तर्दशा",
            "प्रत्यन्तर्दशा": "प्रत्यन्तर्दशा",
            "सुरु": "आरम्भः",
            "समाप्त": "समाप्तिः",
            "दिन": "दिनानि",
            "कुल बिन्दु": "कुलबिन्दवः",
            "कुल सर्वाष्टकवर्ग बिन्दु": "कुलसर्वाष्टकवर्गबिन्दवः",
            "राशिको संख्या": "राशिसङ्ख्या",
            "योगदान गर्ने ग्रह": "योगदानकर्तारः ग्रहाः",
            "गणना सम्बन्धी जानकारी": "गणनासम्बद्धविवरणम्",
            "वक्री": "वक्री",
            "अस्त": "अस्त",
            "सामान्य": "सामान्यम्",
            "चरण": "पादः",
            "उपलब्ध छैन": "उपलब्धं नास्ति",
            "यो कुण्डली उपलब्ध छैन।": "एषा कुण्डली उपलब्धा नास्ति।",
            "विवरण उपलब्ध छैन।": "विवरणम् उपलब्धं नास्ति।",
            "महादशा विवरण उपलब्ध भएन।": "महादशाविवरणम् उपलब्धं नास्ति।",
            "कुण्डली गणना हुँदैछ...": "कुण्डलीगणना प्रचलति...",
            "जन्मकुण्डली गणना भइरहेको छ। कृपया पर्खनुहोस्।": "जन्मकुण्डलीगणना प्रचलति। कृपया प्रतीक्षध्वम्।",
            "जन्ममिति र जन्मसमय भर्नुहोस्।": "जन्मतिथिं जन्मसमयं च लिखन्तु।",
            "जन्मस्थान लेखेपछि आएको सूचीबाट स्थान छान्नुहोस्।": "जन्मस्थानं लिखित्वा सूचीतः स्थानं चिनुत।",
            "जन्मकुण्डली सफल भयो। अब विम्शोत्तरी दशा गणना हुँदैछ...": "जन्मकुण्डली सफलम्। अधुना विंशोत्तरीदशागणना प्रचलति..."
        }
    };

    const nepaliSigns = {
        "मेष": ["Aries", "मेष", "मेष"],
        "वृष": ["Taurus", "वृषभ", "वृषभः"],
        "मिथुन": ["Gemini", "मिथुन", "मिथुनम्"],
        "कर्कट": ["Cancer", "कर्क", "कर्कटः"],
        "सिंह": ["Leo", "सिंह", "सिंहः"],
        "कन्या": ["Virgo", "कन्या", "कन्या"],
        "तुला": ["Libra", "तुला", "तुला"],
        "वृश्चिक": ["Scorpio", "वृश्चिक", "वृश्चिकः"],
        "धनु": ["Sagittarius", "धनु", "धनुः"],
        "मकर": ["Capricorn", "मकर", "मकरः"],
        "कुम्भ": ["Aquarius", "कुंभ", "कुम्भः"],
        "मीन": ["Pisces", "मीन", "मीनम्"]
    };

    const planetTranslations = {
        "सूर्य": ["Sun", "सूर्य", "सूर्यः"],
        "चन्द्र": ["Moon", "चंद्र", "चन्द्रः"],
        "मंगल": ["Mars", "मंगल", "मङ्गलः"],
        "बुध": ["Mercury", "बुध", "बुधः"],
        "बृहस्पति": ["Jupiter", "बृहस्पति", "बृहस्पतिः"],
        "शुक्र": ["Venus", "शुक्र", "शुक्रः"],
        "शनि": ["Saturn", "शनि", "शनिः"],
        "राहु": ["Rahu", "राहु", "राहुः"],
        "केतु": ["Ketu", "केतु", "केतुः"]
    };

    function currentLanguage() {
        return selector.value || "ne";
    }

    function translateText(value) {
        const lang = currentLanguage();
        if (lang === "ne") return value;

        const dict = dictionaries[lang];
        if (dict[value]) return dict[value];

        if (nepaliSigns[value]) {
            return nepaliSigns[value][lang === "en" ? 0 : lang === "hi" ? 1 : 2];
        }

        if (planetTranslations[value]) {
            return planetTranslations[value][lang === "en" ? 0 : lang === "hi" ? 1 : 2];
        }

        return value;
    }

    function translateNode(node) {
        if (node.nodeType === Node.TEXT_NODE) {
            const original = node.nodeValue.trim();
            if (!original) return;

            const translated = translateText(original);
            if (translated !== original) {
                node.nodeValue = node.nodeValue.replace(original, translated);
            }
            return;
        }

        if (node.nodeType !== Node.ELEMENT_NODE) return;

        if (node.matches("script, style")) return;

        ["placeholder", "title", "aria-label"].forEach(attribute => {
            if (node.hasAttribute(attribute)) {
                const original = node.getAttribute(attribute);
                const translated = translateText(original);
                if (translated !== original) {
                    node.setAttribute(attribute, translated);
                }
            }
        });

        Array.from(node.childNodes).forEach(translateNode);
    }

    function applyLanguage() {
        document.documentElement.lang = currentLanguage();

        document.querySelectorAll(
            "body header, body main, body footer"
        ).forEach(translateNode);
    }

    selector.addEventListener("change", applyLanguage);

    const observer = new MutationObserver(records => {
        records.forEach(record => {
            record.addedNodes.forEach(translateNode);

            if (record.type === "characterData") {
                translateNode(record.target);
            }
        });
    });

    observer.observe(document.body, {
        childList: true,
        subtree: true,
        characterData: true
    });

    applyLanguage();

})();
