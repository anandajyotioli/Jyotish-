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
        
displayDasha(result.dasha);

// योग र दोष डिस्प्ले कोड (सुरु)
const yogaDiv = document.getElementById("yogaDoshaResult");
if (yogaDiv && result.yogas_doshas) { // यहाँ data लाई result बनाइयो
    let html = "";
    const manglik = result.yogas_doshas.manglik_dosha;
    const gajakesari = result.yogas_doshas.gajakesari_yoga;
    
    if (manglik) {
        html += `<div style="margin-bottom: 10px; padding: 10px; border-left: 4px solid ${manglik.is_present ? '#d9534f' : '#5cb85c'}; background: #f9f9f9;">
            <strong>मांगलिक दोष:</strong> ${manglik.description}
        </div>`;
    }
    
    if (gajakesari) {
        html += `<div style="margin-bottom: 10px; padding: 10px; border-left: 4px solid ${gajakesari.is_present ? '#5cb85c' : '#d9534f'}; background: #f9f9f9;">
            <strong>गजकेसरी योग:</strong> ${gajakesari.description}
        </div>`;
    }

    const kaalSarp = result.yogas_doshas.kaal_sarp_dosha;
    if (kaalSarp) {
        html += `<div style="margin-bottom: 10px; padding: 10px; border-left: 4px solid ${kaalSarp.is_present ? '#d9534f' : '#5cb85c'}; background: #f9f9f9;">
            <strong>कालसर्प दोष:</strong> ${kaalSarp.description}
        </div>`;
    }
    
    const pitru = result.yogas_doshas.pitru_dosha;
    if (pitru) {
        html += `<div style="margin-bottom: 10px; padding: 10px; border-left: 4px solid ${pitru.is_present ? '#d9534f' : '#5cb85c'}; background: #f9f9f9;">
            <strong>पितृ दोष:</strong> ${pitru.description}
        </div>`;
    }
    
    // यो लाइन सबैभन्दा महत्त्वपूर्ण छ, जसले HTML लाई स्क्रिनमा राख्छ
    yogaDiv.innerHTML = html;
}

const pitru = data.yogas_doshas.pitru_dosha;
if (pitru) {
    html += `<div style="margin-bottom: 10px; padding: 10px; border-left: 4px solid ${pitru.is_present ? '#d9534f' : '#5cb85c'}; background: #f9f9f9;">
        <strong>पितृ दोष:</strong> ${pitru.description}
    </div>`;
                                }
    yogaDiv.innerHTML = html;
}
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
            <h4 style="margin-top:28px;">
    ५. शोधन पिण्ड (Shodhya Pinda)
</h4>

<p>
    एकाधिपत्य शोधनपछिको BAV बाट राशि पिण्ड,
    ग्रह पिण्ड र शोधन पिण्डको गणना।
</p>

<div id="shodhyaPindaResult"></div>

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
// SHODHYA PINDA DISPLAY
// --------------------------------------------------

function renderShodhyaPinda(data) {

    const box = $("shodhyaPindaResult");

    if (!data || typeof data !== "object") {
        box.innerHTML =
            "<p>शोधन पिण्डको विवरण उपलब्ध छैन।</p>";
        return;
    }

    const rows = ashtakavargaPlanetOrder
        .filter(planet => data[planet])
        .map(planet => {

            const item = data[planet];

            const rashiPinda = Number(item.rashi_pinda);
            const grahaPinda = Number(item.graha_pinda);
            const shodhyaPinda = Number(item.shodhya_pinda);

            if (
                !Number.isFinite(rashiPinda) ||
                !Number.isFinite(grahaPinda) ||
                !Number.isFinite(shodhyaPinda)
            ) {
                return "";
            }

            return `
                <tr>
                    <td>
                        ${escapeHTML(
                            planetNames[planet] || planet
                        )}
                    </td>

                    <td>${rashiPinda}</td>

                    <td>${grahaPinda}</td>

                    <td>
                        <strong>${shodhyaPinda}</strong>
                    </td>
                </tr>
            `;
        })
        .join("");

    if (!rows) {
        box.innerHTML =
            "<p>शोधन पिण्डको गणना परिणाम उपलब्ध छैन।</p>";
        return;
    }

    box.innerHTML = `
        <div class="table-wrap">
            <table>
                <thead>
                    <tr>
                        <th>ग्रह</th>
                        <th>राशि पिण्ड</th>
                        <th>ग्रह पिण्ड</th>
                        <th>शोधन पिण्ड</th>
                    </tr>
                </thead>

                <tbody>
                    ${rows}
                </tbody>
            </table>
        </div>

        <p style="font-size:12px;margin-top:10px;">
            शोधन पिण्ड = राशि पिण्ड + ग्रह पिण्ड।
        </p>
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

    // 5. SHODHYA PINDA

    renderShodhyaPinda(result.shodhya_pinda);

    // 6. NOTES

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
   COMPLETE KUNDALI LANGUAGE ENGINE
   Nepali / Hindi / English / Sanskrit
   Calendar language remains independent
================================================== */

(function () {
    "use strict";

    const selector = document.getElementById("kundaliLanguage");

    if (!selector) return;

    const STORAGE_KEY = "nepaliJyotish_kundali_language";

    // [Hindi, English, Sanskrit]
    const dictionary = {
        // HEADER AND NAVIGATION
        "नेपाली ज्योतिष": ["नेपाली ज्योतिष", "Nepali Astrology", "नेपाली ज्योतिषम्"],
        "वैदिक ज्योतिष तथा जन्मकुण्डली": ["वैदिक ज्योतिष तथा जन्मकुंडली", "Vedic Astrology & Birth Chart", "वैदिकज्योतिषं जन्मकुण्डली च"],
        "नेपाली पात्रो": ["नेपाली पंचांग", "Nepali Calendar", "नेपाली पञ्चाङ्गम्"],
        "ज्योतिष / जन्मकुण्डली": ["ज्योतिष / जन्मकुंडली", "Astrology / Birth Chart", "ज्योतिषम् / जन्मकुण्डली"],
        "भाषा": ["भाषा", "Language", "भाषा"],
        "ज्योतिष तथा कुण्डलीको भाषा": ["ज्योतिष तथा कुंडली की भाषा", "Astrology & Birth Chart Language", "ज्योतिषस्य कुण्डल्याश्च भाषा"],

        // MAIN FORM
        "जन्मकुण्डली निर्माण": ["जन्मकुंडली निर्माण", "Birth Chart Generation", "जन्मकुण्डली निर्माणम्"],
        "जन्म विवरण": ["जन्म विवरण", "Birth Details", "जन्मविवरणम्"],
        "जन्म विवरण राखेर वैदिक ज्योतिषीय गणना गर्नुहोस्।": ["जन्म विवरण भरकर वैदिक ज्योतिषीय गणना करें।", "Enter your birth details for Vedic astrology calculations.", "जन्मविवरणं दत्त्वा वैदिकज्योतिषगणनां कुर्वन्तु।"],
        "सही जन्म मिति, समय र स्थान राख्नुहोस्।": ["सही जन्म तिथि, समय और स्थान दर्ज करें।", "Enter your correct birth date, time and place.", "सम्यक् जन्मतिथिं समयं स्थानं च लिखन्तु।"],
        "जन्म मिति": ["जन्म तिथि", "Date of Birth", "जन्मतिथिः"],
        "जन्ममिति": ["जन्मतिथि", "Birth Date", "जन्मतिथिः"],
        "जन्म समय": ["जन्म समय", "Time of Birth", "जन्मसमयः"],
        "जन्मस्थान": ["जन्मस्थान", "Birth Place", "जन्मस्थानम्"],
        "जन्मस्थान खोज्नुहोस्": ["जन्म स्थान खोजें", "Search Birth Place", "जन्मस्थानम् अन्विष्यताम्"],
        "प्रदेश": ["प्रदेश", "Province", "प्रदेशः"],
        "जिल्ला": ["जिला", "District", "जनपदः"],
        "स्थानीय तह": ["स्थानीय निकाय", "Local Level", "स्थानीयप्रशासनम्"],
        "प्रदेश छान्नुहोस्": ["प्रदेश चुनें", "Select Province", "प्रदेशं चिनुत"],
        "जिल्ला छान्नुहोस्": ["जिला चुनें", "Select District", "जनपदं चिनुत"],
        "स्थानीय तह छान्नुहोस्": ["स्थानीय निकाय चुनें", "Select Local Level", "स्थानीयप्रशासनं चिनुत"],
        "पहिले प्रदेश छान्नुहोस्": ["पहले प्रदेश चुनें", "Select Province First", "प्रथमं प्रदेशं चिनुत"],
        "पहिले जिल्ला छान्नुहोस्": ["पहले जिला चुनें", "Select District First", "प्रथमं जनपदं चिनुत"],
        "जन्मकुण्डली गणना गर्नुहोस्": ["जन्मकुंडली की गणना करें", "Calculate Birth Chart", "जन्मकुण्डलीं गणयन्तु"],
        "तपाईंको जन्मकुण्डली": ["आपकी जन्मकुंडली", "Your Birth Chart", "भवतः जन्मकुण्डली"],

        // CHART SUMMARY
        "लग्न": ["लग्न", "Ascendant", "लग्नम्"],
        "चन्द्र राशि": ["चंद्र राशि", "Moon Sign", "चन्द्रराशिः"],
        "नक्षत्र": ["नक्षत्र", "Nakshatra", "नक्षत्रम्"],
        "नक्षत्र पाद": ["नक्षत्र चरण", "Nakshatra Pada", "नक्षत्रपादः"],
        "चरण": ["चरण", "Pada", "पादः"],
        "ग्रहस्थिति": ["ग्रह स्थिति", "Planetary Positions", "ग्रहस्थितिः"],
        "ग्रह स्थिति": ["ग्रह स्थिति", "Planetary Positions", "ग्रहस्थितिः"],
        "ग्रह": ["ग्रह", "Planet", "ग्रहः"],
        "राशि": ["राशि", "Zodiac Sign", "राशिः"],
        "अंश": ["अंश", "Degree", "अंशः"],
        "भाव": ["भाव", "House", "भावः"],
        "स्थिति": ["स्थिति", "Status", "स्थितिः"],
        "१२ भाव विश्लेषण": ["१२ भाव विश्लेषण", "12 Houses Analysis", "द्वादशभावविश्लेषणम्"],

        // HOUSES
        "पहिलो भाव": ["पहला भाव", "First House", "प्रथमभावः"],
        "दोस्रो भाव": ["दूसरा भाव", "Second House", "द्वितीयभावः"],
        "तेस्रो भाव": ["तीसरा भाव", "Third House", "तृतीयभावः"],
        "चौथो भाव": ["चौथा भाव", "Fourth House", "चतुर्थभावः"],
        "पाँचौँ भाव": ["पाँचवाँ भाव", "Fifth House", "पञ्चमभावः"],
        "छैटौँ भाव": ["छठा भाव", "Sixth House", "षष्ठभावः"],
        "सातौँ भाव": ["सातवाँ भाव", "Seventh House", "सप्तमभावः"],
        "आठौँ भाव": ["आठवाँ भाव", "Eighth House", "अष्टमभावः"],
        "नवौँ भाव": ["नौवाँ भाव", "Ninth House", "नवमभावः"],
        "दशौँ भाव": ["दसवाँ भाव", "Tenth House", "दशमभावः"],
        "एघारौँ भाव": ["ग्यारहवाँ भाव", "Eleventh House", "एकादशभावः"],
        "बाह्रौँ भाव": ["बारहवाँ भाव", "Twelfth House", "द्वादशभावः"],

        // PANCHANGA
        "जन्म पञ्चाङ्ग": ["जन्म पंचांग", "Birth Panchanga", "जन्मपञ्चाङ्गम्"],
        "पञ्चाङ्ग": ["पंचांग", "Panchanga", "पञ्चाङ्गम्"],
        "तिथि": ["तिथि", "Tithi", "तिथिः"],
        "पक्ष": ["पक्ष", "Paksha", "पक्षः"],
        "नक्षत्र चरण": ["नक्षत्र चरण", "Nakshatra Pada", "नक्षत्रपादः"],
        "योग": ["योग", "Yoga", "योगः"],
        "करण": ["करण", "Karana", "करणम्"],

        // VARGA
        "वर्ग कुण्डली": ["वर्ग कुंडली", "Divisional Chart", "वर्गकुण्डली"],
        "वर्ग कुण्डली छान्नुहोस्": ["वर्ग कुंडली चुनें", "Select Divisional Chart", "वर्गकुण्डलीं चिनुत"],
        "वर्ग कुण्डली D1–D60": ["वर्ग कुंडली D1–D60", "Divisional Charts D1–D60", "वर्गकुण्डली D1–D60"],
        "यो कुण्डली उपलब्ध छैन।": ["यह कुंडली उपलब्ध नहीं है।", "This chart is not available.", "एषा कुण्डली उपलब्धा नास्ति।"],

        // ASPECTS AND CALCULATION
        "ग्रह दृष्टि": ["ग्रह दृष्टि", "Planetary Aspects", "ग्रहदृष्टिः"],
        "औँ दृष्टि": ["वीं दृष्टि", "Aspect", "दृष्टिः"],
        "गणना जानकारी": ["गणना जानकारी", "Calculation Information", "गणनाविवरणम्"],
        "गणना प्रणाली:": ["गणना प्रणाली:", "Calculation System:", "गणनापद्धतिः:"],
        "अयनांश:": ["अयनांश:", "Ayanamsa:", "अयनांशः:"],
        "अयनांश मान:": ["अयनांश मान:", "Ayanamsa Value:", "अयनांशमानम्:"],

        // PLANET NAMES
        "सूर्य": ["सूर्य", "Sun", "सूर्यः"],
        "चन्द्र": ["चंद्र", "Moon", "चन्द्रः"],
        "मंगल": ["मंगल", "Mars", "मङ्गलः"],
        "बुध": ["बुध", "Mercury", "बुधः"],
        "बृहस्पति": ["बृहस्पति", "Jupiter", "बृहस्पतिः"],
        "शुक्र": ["शुक्र", "Venus", "शुक्रः"],
        "शनि": ["शनि", "Saturn", "शनिः"],
        "राहु": ["राहु", "Rahu", "राहुः"],
        "केतु": ["केतु", "Ketu", "केतुः"],

        // ZODIAC SIGNS
        "मेष": ["मेष", "Aries", "मेषः"],
        "वृष": ["वृषभ", "Taurus", "वृषभः"],
        "मिथुन": ["मिथुन", "Gemini", "मिथुनम्"],
        "कर्कट": ["कर्क", "Cancer", "कर्कटः"],
        "सिंह": ["सिंह", "Leo", "सिंहः"],
        "कन्या": ["कन्या", "Virgo", "कन्या"],
        "तुला": ["तुला", "Libra", "तुला"],
        "वृश्चिक": ["वृश्चिक", "Scorpio", "वृश्चिकः"],
        "धनु": ["धनु", "Sagittarius", "धनुः"],
        "मकर": ["मकर", "Capricorn", "मकरः"],
        "कुम्भ": ["कुंभ", "Aquarius", "कुम्भः"],
        "मीन": ["मीन", "Pisces", "मीनम्"],

        // PLANET CONDITIONS
        "वक्री": ["वक्री", "Retrograde", "वक्री"],
        "अस्त": ["अस्त", "Combust", "अस्त"],
        "सामान्य": ["सामान्य", "Normal", "सामान्यम्"],
        "उच्च": ["उच्च", "Exalted", "उच्चः"],
        "नीच": ["नीच", "Debilitated", "नीचः"],
        "स्वगृही": ["स्वगृही", "Own Sign", "स्वक्षेत्री"],

        // VIMSHOTTARI DASHA
        "विम्शोत्तरी दशा": ["विंशोत्तरी दशा", "Vimshottari Dasha", "विंशोत्तरीदशा"],
        "दशा गणना हुँदैछ...": ["दशा की गणना हो रही है...", "Calculating Dasha...", "दशागणना प्रचलति..."],
        "विम्शोत्तरी दशा गणना हुँदैछ...": ["विंशोत्तरी दशा की गणना हो रही है...", "Calculating Vimshottari Dasha...", "विंशोत्तरीदशागणना प्रचलति..."],
        "जन्म समयमा चलिरहेको दशा": ["जन्म के समय चल रही दशा", "Dasha Active at Birth", "जन्मकाले प्रवर्तमानदशा"],
        "जन्म महादशाको बाँकी अवधि": ["जन्म महादशा की शेष अवधि", "Remaining Birth Mahadasha", "जन्ममहादशायाः अवशिष्टकालः"],
        "महादशा तालिका": ["महादशा तालिका", "Mahadasha Table", "महादशासारणी"],
        "जन्म नक्षत्र": ["जन्म नक्षत्र", "Birth Nakshatra", "जन्मनक्षत्रम्"],
        "नक्षत्र स्वामी": ["नक्षत्र स्वामी", "Nakshatra Lord", "नक्षत्राधिपतिः"],
        "नक्षत्र नम्बर": ["नक्षत्र संख्या", "Nakshatra Number", "नक्षत्रसंख्या"],
        "महादशा": ["महादशा", "Mahadasha", "महादशा"],
        "अन्तर्दशा": ["अंतर्दशा", "Antardasha", "अन्तर्दशा"],
        "प्रत्यन्तर्दशा": ["प्रत्यंतरदशा", "Pratyantardasha", "प्रत्यन्तर्दशा"],
        "सुरु": ["आरंभ", "Start", "आरम्भः"],
        "समाप्त": ["समाप्त", "End", "समाप्तिः"],
        "दिन": ["दिन", "Days", "दिनानि"],
        "देखि": ["से", "to", "तः"],
        "को प्रत्यन्तरदशा हेर्नुहोस्": ["की प्रत्यंतरदशा देखें", "View Pratyantardasha", "प्रत्यन्तर्दशां पश्यन्तु"],
        "अवधि उपलब्ध छैन।": ["अवधि उपलब्ध नहीं है।", "Period is not available.", "अवधिः उपलब्धा नास्ति।"],
        "महादशा विवरण उपलब्ध भएन।": ["महादशा विवरण उपलब्ध नहीं है।", "Mahadasha details are not available.", "महादशाविवरणम् उपलब्धं नास्ति।"],
        "बाँकी वर्ष": ["शेष वर्ष", "Remaining Years", "अवशिष्टवर्षाणि"],
        "बाँकी दिन": ["शेष दिन", "Remaining Days", "अवशिष्टदिनानि"],
        "बितिसकेको वर्ष": ["बीत चुके वर्ष", "Elapsed Years", "व्यतीतवर्षाणि"],

        // ASHTAKAVARGA
        "अष्टकवर्ग विश्लेषण": ["अष्टकवर्ग विश्लेषण", "Ashtakavarga Analysis", "अष्टकवर्गविश्लेषणम्"],
        "अष्टकवर्ग गणना हुँदैछ...": ["अष्टकवर्ग की गणना हो रही है...", "Calculating Ashtakavarga...", "अष्टकवर्गगणना प्रचलति..."],
        "मूल सर्वाष्टकवर्ग": ["मूल सर्वाष्टकवर्ग", "Original Sarvashtakavarga", "मूलसर्वाष्टकवर्गः"],
        "मूल सर्वाष्टकवर्ग विश्लेषण": ["मूल सर्वाष्टकवर्ग विश्लेषण", "Original Sarvashtakavarga Analysis", "मूलसर्वाष्टकवर्गविश्लेषणम्"],
        "भिन्नाष्टकवर्ग": ["भिन्नाष्टकवर्ग", "Bhinnashtakavarga", "भिन्नाष्टकवर्गः"],
        "सात ग्रहको छुट्टाछुट्टै बिन्दु विवरण।": ["सात ग्रहों का अलग-अलग बिंदु विवरण।", "Individual point details for seven planets.", "सप्तग्रहाणां पृथक् बिन्दुविवरणम्।"],
        "त्रिकोण शोधन": ["त्रिकोण शोधन", "Trikona Shodhana", "त्रिकोणशोधनम्"],
        "एकाधिपत्य शोधन": ["एकाधिपत्य शोधन", "Ekadhipatya Shodhana", "एकाधिपत्यशोधनम्"],
        "गणना उपलब्ध": ["गणना उपलब्ध", "Calculation Available", "गणना उपलब्धा"],
        "कुल बिन्दु": ["कुल बिंदु", "Total Points", "कुलबिन्दवः"],
        "कुल सर्वाष्टकवर्ग बिन्दु": ["कुल सर्वाष्टकवर्ग बिंदु", "Total Sarvashtakavarga Points", "कुलसर्वाष्टकवर्गबिन्दवः"],
        "राशिको संख्या": ["राशियों की संख्या", "Number of Signs", "राशिसङ्ख्या"],
        "योगदान गर्ने ग्रह": ["योगदान देने वाले ग्रह", "Contributing Planets", "योगदानकर्तारः ग्रहाः"],
        "गणना सम्बन्धी जानकारी": ["गणना संबंधी जानकारी", "Calculation Notes", "गणनासम्बद्धविवरणम्"],
        "विवरण उपलब्ध छैन।": ["विवरण उपलब्ध नहीं है।", "Details are not available.", "विवरणम् उपलब्धं नास्ति।"],
        "ग्रहगत मूल भिन्नाष्टकवर्ग": ["ग्रहगत मूल भिन्नाष्टकवर्ग", "Original Planetary Bhinnashtakavarga", "ग्रहगतं मूलभिन्नाष्टकवर्गम्"],
        "त्रिकोण शोधनपछिको BAV": ["त्रिकोण शोधन के बाद BAV", "BAV After Trikona Shodhana", "त्रिकोणशोधनानन्तरं BAV"],
        "त्रिकोण शोधनपछिको SAV": ["त्रिकोण शोधन के बाद SAV", "SAV After Trikona Shodhana", "त्रिकोणशोधनानन्तरं SAV"],
        "एकाधिपत्य शोधनपछिको BAV": ["एकाधिपत्य शोधन के बाद BAV", "BAV After Ekadhipatya Shodhana", "एकाधिपत्यशोधनानन्तरं BAV"],
        "एकाधिपत्य शोधनपछिको SAV": ["एकाधिपत्य शोधन के बाद SAV", "SAV After Ekadhipatya Shodhana", "एकाधिपत्यशोधनानन्तरं SAV"],
        "तालिकाको जोड:": ["तालिका का योग:", "Table Sum:", "सारण्याः योगः:"],
        "कुल बिन्दुसँग मिल्यो": ["कुल बिंदु से मेल खाता है", "Matches total points", "कुलबिन्दुभिः समानम्"],
        "कुल बिन्दुसँग मिलेन": ["कुल बिंदु से मेल नहीं खाता", "Does not match total points", "कुलबिन्दुभिः समानं नास्ति"],
        "शोधन पिण्ड": [
    "शोध्य पिंड",
    "Shodhya Pinda",
    "शोध्यपिण्डः"
],

"शोधन पिण्ड (Shodhya Pinda)": [
    "शोध्य पिंड (Shodhya Pinda)",
    "Shodhya Pinda",
    "शोध्यपिण्डम्"
],

"राशि पिण्ड": [
    "राशि पिंड",
    "Rashi Pinda",
    "राशिपिण्डम्"
],

"ग्रह पिण्ड": [
    "ग्रह पिंड",
    "Graha Pinda",
    "ग्रहपिण्डम्"
],

"शोधन पिण्डको विवरण उपलब्ध छैन।": [
    "शोध्य पिंड का विवरण उपलब्ध नहीं है।",
    "Shodhya Pinda details are unavailable.",
    "शोध्यपिण्डविवरणम् उपलब्धं नास्ति।"
], 

        // LOCATION SEARCH
        "स्थान खोज्दै...": ["स्थान खोजा जा रहा है...", "Searching location...", "स्थानम् अन्विष्यते..."],
        "स्थान भेटिएन। अर्को नाम प्रयास गर्नुहोस्।": ["स्थान नहीं मिला। दूसरा नाम आज़माएँ।", "Location not found. Try another name.", "स्थानं न प्राप्तम्। अन्यं नाम प्रयतन्ताम्।"],
        "स्थान खोज्न सकिएन।": ["स्थान खोजा नहीं जा सका।", "Could not search for location.", "स्थानम् अन्वेष्टुं न शक्यते।"],
        "स्थान खोज्न समस्या:": ["स्थान खोजने में समस्या:", "Location search problem:", "स्थानान्वेषणे समस्या:"],
        "कृपया सूचीबाट आफ्नो जन्मस्थान छान्नुहोस्।": ["कृपया सूची से अपना जन्मस्थान चुनें।", "Please select your birthplace from the list.", "कृपया सूचीतः जन्मस्थानं चिनुत।"],
        "चयन गरिएको स्थान:": ["चुना गया स्थान:", "Selected Location:", "चयनितं स्थानम्:"],
        "समय क्षेत्र:": ["समय क्षेत्र:", "Time Zone:", "समयक्षेत्रम्:"],
        "उपलब्ध छैन": ["उपलब्ध नहीं", "Not Available", "उपलब्धं नास्ति"],

        // STATUS AND ERRORS
        "कुण्डली गणना हुँदैछ...": ["कुंडली की गणना हो रही है...", "Calculating birth chart...", "कुण्डलीगणना प्रचलति..."],
        "जन्मकुण्डली गणना भइरहेको छ। कृपया पर्खनुहोस्।": ["जन्मकुंडली की गणना हो रही है। कृपया प्रतीक्षा करें।", "Your birth chart is being calculated. Please wait.", "जन्मकुण्डलीगणना प्रचलति। कृपया प्रतीक्षध्वम्।"],
        "जन्ममिति र जन्मसमय भर्नुहोस्।": ["जन्म तिथि और समय भरें।", "Please enter your date and time of birth.", "जन्मतिथिं जन्मसमयं च लिखन्तु।"],
        "जन्मस्थान लेखेपछि आएको सूचीबाट स्थान छान्नुहोस्।": ["जन्म स्थान लिखने के बाद सूची से स्थान चुनें।", "Please select a location from the search results.", "जन्मस्थानं लिखित्वा सूचीतः स्थानं चिनुत।"],
        "जन्मकुण्डली सफल भयो। अब विम्शोत्तरी दशा गणना हुँदैछ...": ["जन्मकुंडली तैयार है। अब विंशोत्तरी दशा की गणना हो रही है...", "Birth chart calculated. Now calculating Vimshottari Dasha...", "जन्मकुण्डली सिद्धा। अधुना विंशोत्तरीदशागणना प्रचलति..."],
        "कुण्डली गणना गर्न सकिएन:": ["कुंडली की गणना नहीं हो सकी:", "Could not calculate birth chart:", "कुण्डलीगणना कर्तुं न शक्यते:"],
        "दशा गणना गर्न समस्या भयो:": ["दशा गणना में समस्या हुई:", "Dasha calculation failed:", "दशागणनायां समस्या जाता:"],
        "अष्टकवर्ग गणना गर्न समस्या भयो:": ["अष्टकवर्ग गणना में समस्या हुई:", "Ashtakavarga calculation failed:", "अष्टकवर्गगणनायां समस्या जाता:"]
    };

    const originalText = new WeakMap();
    const originalAttributes = new WeakMap();

    function getLanguageIndex() {
        return {
            hi: 0,
            en: 1,
            sa: 2
        }[selector.value] ?? -1;
    }

    const translationEntries = Object.entries(dictionary)
        .sort((a, b) => b[0].length - a[0].length);

    function translateString(source) {
        const index = getLanguageIndex();

        if (index < 0) {
            return source;
        }

        let result = String(source);

        for (const [nepali, values] of translationEntries) {
            result = result.split(nepali).join(values[index]);
        }

        return result;
    }

    function translateTree(root) {
        if (!root) return;

        // Direct text node
        if (root.nodeType === Node.TEXT_NODE) {
            if (!originalText.has(root)) {
                originalText.set(root, root.nodeValue);
            }

            root.nodeValue = translateString(
                originalText.get(root)
            );

            return;
        }

        // All text nodes inside the element
        const walker = document.createTreeWalker(
            root,
            NodeFilter.SHOW_TEXT
        );

        const textNodes = [];

        while (walker.nextNode()) {
            textNodes.push(walker.currentNode);
        }

        textNodes.forEach(node => {
            if (!originalText.has(node)) {
                originalText.set(node, node.nodeValue);
            }

            node.nodeValue = translateString(
                originalText.get(node)
            );
        });

        // Translate placeholders and accessibility labels
        const elements = [];

        if (root.nodeType === Node.ELEMENT_NODE) {
            elements.push(root);
        }

        if (root.querySelectorAll) {
            elements.push(...root.querySelectorAll("*"));
        }

        elements.forEach(element => {
            [
                "placeholder",
                "title",
                "aria-label"
            ].forEach(attribute => {

                if (!element.hasAttribute(attribute)) return;

                let saved = originalAttributes.get(element);

                if (!saved) {
                    saved = {};
                    originalAttributes.set(element, saved);
                }

                if (!(attribute in saved)) {
                    saved[attribute] =
                        element.getAttribute(attribute);
                }

                element.setAttribute(
                    attribute,
                    translateString(saved[attribute])
                );
            });
        });
    }

    function applyLanguage() {
        const language = selector.value || "ne";

        if (!["ne", "hi", "en", "sa"].includes(language)) {
            return;
        }

        document.documentElement.lang = language;

        document.documentElement.dataset.kundaliLanguage =
            language;

        localStorage.setItem(STORAGE_KEY, language);

        // Only Kundali page language changes.
        // Calendar language is not changed.
        translateTree(document.body);

        document.dispatchEvent(
            new CustomEvent("jyotishLanguageChanged", {
                detail: {
                    type: "kundali",
                    language: language
                }
            })
        );
    }

    // Load previously selected Kundali language
    const savedLanguage =
        localStorage.getItem(STORAGE_KEY) || "ne";

    selector.value = savedLanguage;

    // Translate dynamically generated content:
    // Chart, D1-D60, Dasha, Ashtakavarga and location results.
    const observer = new MutationObserver(records => {
        records.forEach(record => {
            record.addedNodes.forEach(node => {
                if (
                    node.nodeType === Node.ELEMENT_NODE ||
                    node.nodeType === Node.TEXT_NODE
                ) {
                    translateTree(node);
                }
            });
        });
    });

    observer.observe(document.body, {
        childList: true,
        subtree: true
    });

    // Change language immediately when selector changes
    selector.addEventListener("change", applyLanguage);

    // Apply saved language on page load
    applyLanguage();

})();
