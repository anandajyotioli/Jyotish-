/* =========================================================
   NEPALI JYOTISH — Unified Frontend Script
   Birth chart, location search, D1-D60, Dasha,
   Ashtakavarga, Yoga/Dosha and language support.
   ========================================================= */
"use strict";

const API_BASE = "";
const $ = (id) => document.getElementById(id);

let selectedPlace = null;
let chartData = null;
let dashaData = null;
let ashtakavargaData = null;
let searchTimer = null;
let latestRequest = 0;

const planetNames = {
  Sun: "सूर्य", Moon: "चन्द्र", Mars: "मंगल", Mercury: "बुध",
  Jupiter: "बृहस्पति", Venus: "शुक्र", Saturn: "शनि",
  Rahu: "राहु", Ketu: "केतु"
};

const houseNames = {
  1: "पहिलो भाव", 2: "दोस्रो भाव", 3: "तेस्रो भाव",
  4: "चौथो भाव", 5: "पाँचौँ भाव", 6: "छैटौँ भाव",
  7: "सातौँ भाव", 8: "आठौँ भाव", 9: "नवौँ भाव",
  10: "दशौँ भाव", 11: "एघारौँ भाव", 12: "बाह्रौँ भाव"
};

const dashaNames = {
  Ketu: "केतु", Venus: "शुक्र", Sun: "सूर्य", Moon: "चन्द्र",
  Mars: "मंगल", Rahu: "राहु", Jupiter: "बृहस्पति",
  Saturn: "शनि", Mercury: "बुध"
};

const signNamesNepali = [
  "मेष", "वृष", "मिथुन", "कर्कट", "सिंह", "कन्या",
  "तुला", "वृश्चिक", "धनु", "मकर", "कुम्भ", "मीन"
];

const ashtakavargaPlanetOrder = [
  "Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"
];

function escapeHTML(value) {
  return String(value ?? "").replace(/[&<>"']/g, (char) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;",
    '"': "&quot;", "'": "&#39;"
  })[char]);
}

function setText(id, value) {
  const element = $(id);
  if (element) element.textContent = value ?? "";
}

function setHTML(id, value) {
  const element = $(id);
  if (element) element.innerHTML = value ?? "";
}

let lastKundaliStatusMessage = "";
let lastKundaliStatusType = "info";

function renderKundaliStatus() {
  const box = $("statusMessage");
  if (!box || !lastKundaliStatusMessage) return;

  const language = currentKundaliLanguage();
  box.textContent = translateText(lastKundaliStatusMessage, language);
  box.className = `status-message ${lastKundaliStatusType}`;
}

function showStatus(message, type = "info") {
  lastKundaliStatusMessage = String(message ?? "");
  lastKundaliStatusType = type;
  renderKundaliStatus();
}

document.addEventListener("jyotishLanguageChanged", renderKundaliStatus);

function clearLocationResults() {
  const box = $("locationResults");
  if (box) box.innerHTML = "";
}

function renderSelectedLocation() {
  const language = currentKundaliLanguage();
  if (!selectedPlace) {
    setText(
      "selectedLocation",
      translateText("कृपया सूचीबाट आफ्नो जन्मस्थान छान्नुहोस्।", language)
    );
    return;
  }

  const placeText = [selectedPlace.display_name || selectedPlace.name,
    selectedPlace.display_admin1 || selectedPlace.admin1,
    selectedPlace.display_country || selectedPlace.country].filter(Boolean).join(", ");
  const prefix = translateText("चयन गरिएको स्थान: ", language);
  const timezoneLabel = translateText(" | समय क्षेत्र: ", language);
  const timezone = selectedPlace.timezone || "उपलब्ध छैन";
  setText("selectedLocation", `${prefix}${placeText}${timezoneLabel}${translateText(timezone, language)}`);
}

function renderLocationMessage(message) {
  const box = $("locationResults");
  if (!box) return;
  box.replaceChildren();
  const node = document.createElement("div");
  node.className = "location-item";
  node.dataset.sourceMessage = String(message ?? "");
  node.textContent = translateText(node.dataset.sourceMessage, currentKundaliLanguage());
  box.appendChild(node);
}

function refreshLocationMessages() {
  const box = $("locationResults");
  if (!box) return;
  box.querySelectorAll("[data-source-message]").forEach((node) => {
    node.textContent = translateText(node.dataset.sourceMessage, currentKundaliLanguage());
  });
}

function resetLocation() {
  selectedPlace = null;
  if ($("latitude")) $("latitude").value = "";
  if ($("longitude")) $("longitude").value = "";
  if ($("timezone")) $("timezone").value = "";
  renderSelectedLocation();
}

function selectLocation(item) {
  selectedPlace = item;
  const placeText = [item.name, item.admin1, item.country]
    .filter(Boolean).join(", ");
  if ($("birthPlace")) $("birthPlace").value = placeText;
  if ($("latitude")) $("latitude").value = item.lat;
  if ($("longitude")) $("longitude").value = item.lon;
  if ($("timezone")) $("timezone").value = item.timezone || "";
  renderSelectedLocation();
  clearLocationResults();
}

async function searchLocation(query) {
  if (query.trim().length < 2) {
    clearLocationResults();
    return;
  }

  const box = $("locationResults");
  if (!box) return;
  renderLocationMessage("स्थान खोज्दै...");

  try {
    const response = await fetch(
      `${API_BASE}/api/geocode?q=${encodeURIComponent(query)}`
    );
    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.detail || data.error || "स्थान खोज्न सकिएन।");
    }

    box.innerHTML = "";
    const results = Array.isArray(data.results) ? data.results : [];
    if (!results.length) {
      renderLocationMessage("स्थान भेटिएन। अर्को नाम प्रयास गर्नुहोस्।");
      return;
    }

    results.forEach((item) => {
      const button = document.createElement("button");
      button.type = "button";
      button.className = "location-item";
      button.textContent = [item.name, item.admin1, item.country]
        .filter(Boolean).join(", ");
      button.addEventListener("click", () => selectLocation(item));
      box.appendChild(button);
    });
  } catch (error) {
    renderLocationMessage(`स्थान खोज्न समस्या: ${error.message}`);
  }
}

document.addEventListener("nepal-location-selected", (event) => {
    const item = event.detail;
    if (!item) return;

    const lat = Number(item.lat);
    const lon = Number(item.lon);

    if (!Number.isFinite(lat) || !Number.isFinite(lon)) {
        showStatus("चयन गरिएको स्थानको निर्देशांक अमान्य छ।", "error");
        return;
    }

    clearTimeout(searchTimer);

    selectedPlace = item;

    if ($("birthPlace")) {
        $("birthPlace").value = [
            item.display_name || item.name,
            item.display_admin1 || item.admin1,
            item.display_country || item.country
        ].filter(Boolean).join(", ");
    }

    if ($("latitude")) $("latitude").value = String(lat);
    if ($("longitude")) $("longitude").value = String(lon);
    if ($("timezone")) {
        $("timezone").value = item.timezone || "Asia/Kathmandu";
    }

    renderSelectedLocation();

    clearLocationResults();
    showStatus("नेपालको स्थानीय तह र निर्देशांक चयन भयो।");
});

function initializeLocationSearch() {
  const input = $("birthPlace");
  if (!input) return;

  input.addEventListener("input", () => {
    resetLocation();
    clearTimeout(searchTimer);
    const query = input.value;
    searchTimer = setTimeout(() => searchLocation(query), 500);
  });

  input.addEventListener("keydown", (event) => {
    if (event.key === "Escape") clearLocationResults();
  });

  document.addEventListener("click", (event) => {
    if (!event.target.closest(".location-group")) clearLocationResults();
  });
}

/* ----------------------- FORM / API ----------------------- */

function buildBirthPayload() {
  const date = $("birthDate")?.value;
  const time = $("birthTime")?.value;
  const lat = $("latitude")?.value;
  const lon = $("longitude")?.value;
  const timezone = $("timezone")?.value;

  if (!date || !time) {
    showStatus("जन्ममिति र जन्मसमय भर्नुहोस्।", "error");
    return null;
  }
  if (!selectedPlace || lat === "" || lon === "") {
    showStatus(
      "जन्मस्थान लेखेपछि आएको सूचीबाट स्थान छान्नुहोस्।",
      "error"
    );
    return null;
  }

  return {
    bs_date: date,
    time,
    place: [
      selectedPlace.name,
      selectedPlace.admin1,
      selectedPlace.country
    ].filter(Boolean).join(", ") || $("birthPlace")?.value || "",
    lat: Number(lat),
    lon: Number(lon),
    timezone: timezone || ""
  };
}

function initializeBirthForm() {
  const form = $("birthForm");
  if (!form) return;

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const payload = buildBirthPayload();
    if (!payload) return;

    const requestId = ++latestRequest;
    const button = $("calculateButton");
    if (button) {
      button.disabled = true;
      button.textContent = "कुण्डली गणना हुँदैछ...";
    }
    if ($("resultSection")) $("resultSection").hidden = true;
    showStatus("जन्मकुण्डली गणना भइरहेको छ। कृपया पर्खनुहोस्।");

    try {
      const response = await fetch(`${API_BASE}/api/chart`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
      });
      const data = await response.json();

      if (!response.ok || !data.success) {
        throw new Error(data.detail || data.error || "कुण्डली गणना असफल भयो।");
      }
      if (requestId !== latestRequest) return;

      chartData = data;
      displayChart(data);
      if ($("resultSection")) $("resultSection").hidden = false;

      // Optional feature calls are isolated: their failure must not
      // hide or invalidate the successfully calculated birth chart.
      showStatus("जन्मकुण्डली सफल भयो। दशा र अष्टकवर्ग गणना हुँदैछ।");
      await Promise.allSettled([
        loadAndDisplayDasha(payload),
        loadAndDisplayAshtakavarga(payload)
      ]);

      // Yoga/Dosha may be returned by /api/chart. If available, show it.
      renderYogaDosha(data.yogas_doshas);

      showStatus("जन्मकुण्डली गणना सफल भयो।", "success");
      $("resultSection")?.scrollIntoView({
        behavior: "smooth",
        block: "start"
      });
    } catch (error) {
      console.error("Chart error:", error);
      showStatus(`कुण्डली गणना गर्न सकिएन: ${error.message}`, "error");
    } finally {
      if (button) {
        button.disabled = false;
        button.textContent = "जन्मकुण्डली गणना गर्नुहोस्";
      }
    }
  });
}

/* ----------------------- MAIN CHART ----------------------- */

function displayChart(data) {
  const birth = data.birth || {};
  setText(
    "birthSummary",
    `${birth.date || ""} ${birth.time || ""} | ${birth.place || ""} | ${birth.timezone || ""}`
  );

  setText(
    "ascendantResult",
    data.ascendant
      ? `${data.ascendant.sign || ""} (${data.ascendant.degree_text || ""})`
      : "—"
  );
  setText("moonSignResult", data.moon_sign || "—");
  setText("nakshatraResult", data.moon_nakshatra?.name || "—");
  setText(
    "padaResult",
    data.moon_nakshatra?.pada != null
      ? `${data.moon_nakshatra.pada} चरण`
      : "—"
  );

  displayPlanets(data.planets || {});
  displayHouses(data.houses || []);
  displayBhavaAnalysis(data.bhava_analysis || null);
  displayLifeAreaAnalysis(data.life_area_analysis || null);
  displayPanchang(data.panchang || {});
  displayAspects(data.aspects || {}, data.aspect_analysis || null);
  displayParashariAspects(data.parashari_aspect_data || null);
  displayConjunctions(data.conjunction_data || null);
  displayCalculationInfo(data.calculation || {}, data.ayanamsa);
  setupVargaSelector(data.vargas || {}, data.planets || {}, data.varga_analysis || {});
}

function displayPlanets(planets) {
  const body = $("planetTable");
  if (!body) return;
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

function displayHouses(houses) {
  const body = $("houseTable");
  if (!body) return;
  body.innerHTML = "";

  (Array.isArray(houses) ? houses : []).forEach((house) => {
    const row = document.createElement("tr");
    const degree = Number(house.degree);
    row.innerHTML = `
      <td>${escapeHTML(houseNames[house.house] || house.house)}</td>
      <td>${escapeHTML(house.sign)}</td>
      <td>${Number.isFinite(degree) ? degree.toFixed(4) + "°" : "—"}</td>
    `;
    body.appendChild(row);
  });
}


function displayBhavaAnalysis(data) {
  const resultRoot = $("resultSection");
  if (!resultRoot) return;

  let section = $("bhavaAnalysisSection");
  if (!section) {
    section = document.createElement("section");
    section.id = "bhavaAnalysisSection";
    section.className = "result-card";
    const heading = document.createElement("h3");
    heading.textContent = "१२ भावको विस्तृत तथ्य विश्लेषण";
    const note = document.createElement("p");
    note.className = "muted";
    note.textContent = "सबै भाव समावेश छन्। ग्रहविहीन भावलाई निष्फल मानिएको छैन; भावेश, दृष्टि र कारकसमेत देखाइएका छन्।";
    section.append(heading, note);
    resultRoot.appendChild(section);
  }

  section.querySelectorAll(".bhava-house-list").forEach((node) => node.remove());
  section.querySelectorAll(".bhava-unavailable").forEach((node) => node.remove());

  const houses = Array.isArray(data?.houses) ? data.houses : [];
  if (!houses.length) {
    const unavailable = document.createElement("p");
    unavailable.className = "muted bhava-unavailable";
    unavailable.textContent = translateText(
      "भाव विश्लेषण उपलब्ध छैन।",
      currentKundaliLanguage()
    );
    section.appendChild(unavailable);
    return;
  }

  const list = document.createElement("div");
  list.className = "bhava-house-list";

  const makeLine = (label, value) => {
    const p = document.createElement("p");
    const strong = document.createElement("strong");
    strong.textContent = `${label}: `;
    p.appendChild(strong);
    p.appendChild(document.createTextNode(value ?? "यो विवरण गणना गरिएको छैन"));
    return p;
  };

  houses.forEach((house) => {
    const details = document.createElement("details");
    details.className = "bhava-detail-card";
    const summary = document.createElement("summary");
    summary.textContent = `${house.house}औँ भाव — ${house.sign || "राशि अज्ञात"} | भावेश: ${house.lord_np || house.lord || "अज्ञात"} | ${house.is_empty ? "ग्रहविहीन" : `${(house.occupants || []).length} ग्रहस्थित`}`;
    details.appendChild(summary);

    const body = document.createElement("div");
    body.className = "bhava-detail-content";
    body.appendChild(makeLine("भावको विषय", house.theme));
    const lord = house.lord_state || {};
    const lordText = lord.available === false
      ? (lord.message || "भावेशको स्थिति उपलब्ध छैन।")
      : `${lord.sign || "राशि अज्ञात"} राशि, ${lord.house || "भाव गणना गरिएको छैन"} भाव, अवस्था ${lord.dignity || "गणना गरिएको छैन"}${lord.retrograde ? ", वक्री" : ""}${lord.combust ? ", अस्त" : ""}`;
    body.appendChild(makeLine("भावेशको स्थिति", lordText));

    const occupants = Array.isArray(house.occupants) ? house.occupants : [];
    const occupantText = occupants.length
      ? occupants.map((p) => `${p.planet_np || p.planet} (${p.sign || "राशि अज्ञात"}, ${p.dignity || "अवस्था गणना गरिएको छैन"}${p.retrograde ? ", वक्री" : ""}${p.combust ? ", अस्त" : ""})`).join(" • ")
      : "यस भावमा ग्रह छैनन्; यसको अर्थ भाव निष्फल भन्ने होइन।";
    body.appendChild(makeLine("भावस्थित ग्रह", occupantText));

    const aspects = Array.isArray(house.aspects) ? house.aspects : [];
    const aspectText = aspects.length
      ? aspects.map((item) => `${item.planet_np} को ${item.aspect_number}औँ दृष्टि (${item.source_sign || "राशि अज्ञात"})`).join(" • ")
      : "दिइएको पराशरी दृष्टि नियमअनुसार दृष्टि भेटिएन।";
    body.appendChild(makeLine("भावमाथिका दृष्टि", aspectText));

    const conjunctions = Array.isArray(house.conjunctions) ? house.conjunctions : [];
    const conjunctionText = conjunctions.length
      ? conjunctions.map((item) => `${item.planet_a_np || item.planet_a}–${item.planet_b_np || item.planet_b}, orb ${(typeof item.orb === "number" && Number.isFinite(item.orb) ? item.orb.toFixed(3) : "—")}°`).join(" • ")
      : "यस भावका ग्रहहरूबीच सूचीबद्ध युति छैन।";
    body.appendChild(makeLine("भावभित्रका युति", conjunctionText));

    const karakas = Array.isArray(house.natural_karakas) ? house.natural_karakas : [];
    body.appendChild(makeLine("प्राकृतिक कारक", karakas.map((item) => item.planet_np).join(" • ")));

    const vargas = Array.isArray(house.related_vargas) ? house.related_vargas : [];
    const vargaText = vargas.length
      ? vargas.map((item) => `${item.division}: ${item.description}; भावेश ${item.lord_sign || "उपलब्ध छैन"} राशिमा (${item.status})`).join(" • ")
      : "यस भावका लागि छुट्टै सम्बन्धित वर्गीय विवरण जोडिएको छैन।";
    body.appendChild(makeLine("सम्बन्धित वर्ग", vargaText));
    body.appendChild(makeLine("परम्परागत सन्दर्भ", house.interpretation));
    body.appendChild(makeLine("सीमा", "षड्बल र दशा-आधारित समयफल गणना गरिएको छैन; यो निश्चित भविष्यवाणी होइन।"));

    details.appendChild(body);
    list.appendChild(details);
  });

  section.appendChild(list);
}


function displayLifeAreaAnalysis(data) {
  const root = $("resultSection");
  if (!root) return;

  let section = $("lifeAreaAnalysisSection");
  if (!section) {
    section = document.createElement("section");
    section.id = "lifeAreaAnalysisSection";
    section.className = "result-card";
    root.appendChild(section);
  }

  section.innerHTML = "";

  const language = currentKundaliLanguage();
  const addText = (parent, text, className = "") => {
    const node = document.createElement("p");
    if (className) node.className = className;
    node.textContent = translateText(String(text ?? "—"), language);
    parent.appendChild(node);
    return node;
  };

  const addHeading = (parent, text, level = "h5") => {
    const node = document.createElement(level);
    node.textContent = translateText(text, language);
    parent.appendChild(node);
    return node;
  };

  const heading = document.createElement("h3");
  heading.textContent = translateText(
    "जीवनका १२ क्षेत्रको विस्तृत विश्लेषण",
    language
  );
  section.appendChild(heading);

  addText(
    section,
    "D1 का भाव, भावेश, ग्रहस्थिति, दृष्टि र युतिमा उपलब्ध तथ्यमा आधारित सर्तसहितको व्याख्या।",
    "muted"
  );

  addText(
    section,
    "यो तथ्यमा आधारित प्रस्तुति हो; प्रमाणित शास्त्रीय फलादेश होइन।",
    "muted life-area-evidence-notice"
  );

  if (!data?.available || !Array.isArray(data.areas) || !data.areas.length) {
    addText(section, "जीवनक्षेत्र विश्लेषण उपलब्ध छैन।");
    return;
  }

  const grid = document.createElement("div");
  grid.className = "life-area-grid";

  const addAnalysisList = (card, title, items, field = "interpretation") => {
    addHeading(card, title);
    const list = document.createElement("ul");
    list.className = "life-area-analysis-list";

    (Array.isArray(items) ? items : []).forEach((item) => {
      const li = document.createElement("li");
      const value = typeof item === "string" ? item : item?.[field];
      li.textContent = translateText(value || "विवरण उपलब्ध छैन।", language);
      list.appendChild(li);
    });

    if (!list.children.length) {
      const li = document.createElement("li");
      li.textContent = translateText("यस विषयको विवरण उपलब्ध छैन।", language);
      list.appendChild(li);
    }
    card.appendChild(list);
  };

  data.areas.forEach((area) => {
    const card = document.createElement("article");
    card.className = "life-area-card";

    const title = document.createElement("h4");
    title.textContent = translateText(
      area.title || area.key || "जीवनक्षेत्र",
      language
    );
    card.appendChild(title);

    addText(card, `सम्बन्धित भाव: ${(area.houses || []).join(", ")}`);

    if (!area.available) {
      addText(card, area.conditional_reading || "आवश्यक भावको प्रमाण उपलब्ध छैन।");
      grid.appendChild(card);
      return;
    }

    addHeading(card, "भावेशको विश्लेषण");
    addText(card, area.lord_analysis?.text || "भावेशको विवरण उपलब्ध छैन।");

    addAnalysisList(
      card,
      "भावमा रहेका ग्रहहरूको विश्लेषण",
      area.occupant_analysis
    );

    addAnalysisList(
      card,
      "ग्रहदृष्टिको विश्लेषण",
      area.aspect_analysis
    );

    addAnalysisList(
      card,
      "ग्रहयुतिको विश्लेषण",
      area.conjunction_analysis
    );

    const synthesis = document.createElement("div");
    synthesis.className = "life-area-synthesis";
    addHeading(synthesis, "उपलब्ध तथ्यको सारांश", "h5");
    addText(synthesis, area.synthesis || area.conditional_reading || "निष्कर्ष उपलब्ध छैन।");
    card.appendChild(synthesis);

    (area.limitations || []).forEach((limitation) => {
      addText(card, limitation, "muted");
    });

    grid.appendChild(card);
  });

  section.appendChild(grid);

  (data.limitations || []).forEach((limitation) => {
    addText(section, limitation, "muted");
  });
}

function displayPanchang(panchang) {
  const box = $("panchangResult");
  if (!box) return;
  const items = [
    ["तिथि", panchang.tithi],
    ["पक्ष", panchang.paksha],
    ["नक्षत्र", panchang.nakshatra],
    ["नक्षत्र चरण", panchang.nakshatra_pada],
    ["योग", panchang.yoga],
    ["करण", panchang.karana]
  ];
  box.innerHTML = items.map(([label, value]) => `
    <div class="panchang-item">
      <span>${escapeHTML(label)}</span>
      <strong>${escapeHTML(value ?? "—")}</strong>
    </div>
  `).join("");
}

function displayAspects(aspects, analysis) {
  const box = $("aspectResult");
  if (!box) return;
  box.innerHTML = "";

  const items = analysis?.items || {};
  const signNames = ["मेष", "वृष", "मिथुन", "कर्कट", "सिंह", "कन्या", "तुला", "वृश्चिक", "धनु", "मकर", "कुम्भ", "मीन"];
  const safe = (value) => value === null || value === undefined || value === "" ? "यो विवरण गणना गरिएको छैन" : String(value);

  Object.entries(aspects || {}).forEach(([planet, targets]) => {
    const card = document.createElement("div");
    card.className = "aspect-item aspect-planet-card";
    const title = document.createElement("h4");
    title.textContent = planetNames[planet] || planet;
    card.appendChild(title);
    const calculated = Array.isArray(items[planet]) ? items[planet] : [];

    (Array.isArray(targets) ? targets : []).forEach((target) => {
      const detail = calculated.find((item) => Number(item.aspect) === Number(target.aspect) && Number(item.target_sign_index) === Number(target.sign_index));
      const sign = detail?.target_sign || target.sign || "राशि अज्ञात";
      const house = detail?.target_house;
      const summary = document.createElement("summary");
      summary.textContent = `${target.aspect ?? "?"} औँ दृष्टि → ${sign}${house ? ` (${house}औँ भाव)` : ""} — विस्तृत विवरण`;
      const disclosure = document.createElement("details");
      disclosure.className = "aspect-detail-card";
      disclosure.appendChild(summary);

      const body = document.createElement("div");
      body.className = "aspect-detail-content";
      if (!detail) {
        body.innerHTML = `<p><strong>यो विवरण गणना गरिएको छैन।</strong></p><p>दृष्टिको राशि देखिएको छ, तर व्यक्तिगत विश्लेषणका लागि आवश्यक गणना उपलब्ध छैन।</p>`;
      } else {
        const facts = [
          ["दृष्टि दिने ग्रह", planetNames[detail.source_planet] || planet],
          ["दृष्टिको क्रम", `${detail.aspect} औँ दृष्टि`],
          ["दृष्टि दिने ग्रहको राशि", detail.source_sign],
          ["दृष्टि दिने ग्रहको भाव", detail.source_house],
          ["दृष्टि पर्ने राशि", detail.target_sign],
          ["दृष्टि पर्ने भाव", detail.target_house]
        ];
        body.innerHTML = `
          <h5>गणनाबाट प्राप्त तथ्य</h5>
          <dl class="aspect-facts">${facts.map(([label,value]) => `<div><dt>${escapeHTML(label)}</dt><dd>${escapeHTML(safe(value))}</dd></div>`).join("")}</dl>
          <h5>शास्त्रीय नियमको सीमा</h5>
          <p>यो BPHS अध्याय २६ अनुसार दृष्टि पर्ने स्थानको गणना हो। यसबाट मात्र ग्रहको बल, शुभाशुभ फल वा जीवनघटनाको निष्कर्ष निकालिएको छैन।</p>
        `;
      }
      disclosure.appendChild(body);
      card.appendChild(disclosure);
    });
    box.appendChild(card);
  });

  if (analysis?.notes?.length) {
    const note = document.createElement("p");
    note.className = "aspect-analysis-note";
    note.textContent = analysis.notes.join(" ");
    box.appendChild(note);
  }
}

function getOrCreateResultSection(id, title) {
  let section = $(id);
  if (!section) {
    section = document.createElement("section");
    section.id = id;
    section.className = "result-card";
    const heading = document.createElement("h3");
    heading.textContent = title;
    const content = document.createElement("div");
    content.id = `${id}Content`;
    section.append(heading, content);
    $("resultSection")?.appendChild(section);
  }
  return { section, content: $(`${id}Content`) };
}

function displayParashariAspects(data) {
  const { section, content } = getOrCreateResultSection(
    "parashariAspectResult",
    "पराशरी ग्रह दृष्टि"
  );
  if (!content) return;
  content.innerHTML = "";

  if (!data || data.calculation_status !== "calculated" || !Array.isArray(data.items)) {
    content.textContent = "पराशरी दृष्टिको गणना विवरण उपलब्ध छैन।";
    return;
  }

  const method = document.createElement("p");
  const nodeNote = data.node_aspect_status === "excluded_insufficient_verified_bphs_basis"
    ? "राहु–केतुको दृष्टि प्रमाणित BPHS अध्याय २६ आधार नपुगेकाले गणनाबाट अलग राखिएको छ।"
    : "राहु–केतुको दृष्टि सम्बन्धी स्थिति उपलब्ध छैन।";
  method.textContent = `${data.method || "पराशरी राशि-आधारित ग्रह दृष्टि"}। ${nodeNote}`;
  content.appendChild(method);

  if (data.items.length === 0) {
    const empty = document.createElement("p");
    empty.textContent = "ग्रह दृष्टिको विवरण देखाउन पर्याप्त ग्रह-स्थिति उपलब्ध भएन।";
    content.appendChild(empty);
    return;
  }

  const names = {
    Sun: "सूर्य", Moon: "चन्द्र", Mars: "मंगल", Mercury: "बुध",
    Jupiter: "बृहस्पति", Venus: "शुक्र", Saturn: "शनि",
    Rahu: "राहु", Ketu: "केतु"
  };
  const list = document.createElement("div");
  list.className = "aspect-items";

  data.items.forEach((item) => {
    const card = document.createElement("article");
    card.className = "aspect-item";
    const source = names[item.source_planet] || item.source_planet_np || item.source_planet || "ग्रह";
    const targetSign = item.target_sign_np || "राशि उपलब्ध छैन";
    const houseText = item.target_house == null ? "भाव गणना उपलब्ध छैन" : `${item.target_house}औँ भाव`;
    const targetPlanets = Array.isArray(item.target_planets)
      ? item.target_planets.map((planet) => names[planet.planet] || planet.planet_np || planet.planet).join(", ")
      : "";
    const mutual = item.mutual_aspect ? "परस्पर दृष्टि छ" : "परस्पर दृष्टि छैन";
    card.innerHTML = `
      <strong>${escapeHTML(source)} → ${escapeHTML(item.aspect_number ?? "?")}औँ दृष्टि</strong>
      <p>लक्ष्य राशि: ${escapeHTML(targetSign)} (${escapeHTML(houseText)})</p>
      <p>त्यहाँ रहेका ग्रह: ${escapeHTML(targetPlanets || "कुनै अन्य ग्रह छैन / विवरण छैन")}</p>
      <small>${escapeHTML(mutual)} · अवस्था: ${escapeHTML(item.calculation_status || "अज्ञात")}</small>
    `;
    list.appendChild(card);
  });
  content.appendChild(list);
}

function displayConjunctions(data) {
  const { content } = getOrCreateResultSection(
    "conjunctionResult",
    "ग्रह युति तथा अंश दूरी"
  );
  if (!content) return;
  content.innerHTML = "";

  if (!data || data.calculation_status !== "calculated" || !Array.isArray(data.items)) {
    content.textContent = "ग्रह युति गणनाको विवरण उपलब्ध छैन।";
    return;
  }

  const names = {
    Sun: "सूर्य", Moon: "चन्द्र", Mars: "मंगल", Mercury: "बुध",
    Jupiter: "बृहस्पति", Venus: "शुक्र", Saturn: "शनि",
    Rahu: "राहु", Ketu: "केतु"
  };
  const summary = document.createElement("p");
  summary.textContent = `गणना विधि: ${data.method || "ग्रहहरूको देशान्तर दूरी"} · देखाउने सीमा: ${Number(data.display_orb_limit ?? 0).toFixed(2)}° · भेटिएका जोडी: ${data.total_pairs_found ?? data.items.length}`;
  content.appendChild(summary);

  if (data.items.length === 0) {
    const empty = document.createElement("p");
    empty.textContent = "निर्धारित प्रदर्शन सीमाभित्र कुनै ग्रह युति भेटिएन।";
    content.appendChild(empty);
  } else {
    const list = document.createElement("div");
    list.className = "aspect-items";
    data.items.forEach((item) => {
      const card = document.createElement("article");
      card.className = "aspect-item";
      const a = names[item.planet_a] || item.planet_a_np || item.planet_a || "ग्रह १";
      const b = names[item.planet_b] || item.planet_b_np || item.planet_b || "ग्रह २";
      const separation = Number(item.angular_separation);
      const orb = Number(item.orb);
      card.innerHTML = `
        <strong>${escapeHTML(a)} – ${escapeHTML(b)}</strong>
        <p>कोणीय दूरी: ${Number.isFinite(separation) ? separation.toFixed(4) + "°" : "—"}</p>
        <p>युति अंश: ${Number.isFinite(orb) ? orb.toFixed(4) + "°" : "—"}</p>
        <small>${item.same_sign ? "एउटै राशिमा" : "फरक राशिमा"} · ${item.within_display_orb ? "प्रदर्शन सीमाभित्र" : "एउटै राशि भएकाले समावेश"}</small>
      `;
      list.appendChild(card);
    });
    content.appendChild(list);
  }

  const note = document.createElement("p");
  note.className = "aspect-analysis-note";
  note.textContent = data.display_orb_note || "Orb सीमा प्रदर्शनका लागि मात्र हो; यसलाई सार्वभौमिक युति नियम वा बलको वर्गीकरण मानिएको छैन।";
  content.appendChild(note);
}

function displayCalculationInfo(info, ayanamsa) {
  const numericAyanamsa = Number(ayanamsa);
  setHTML("calculationInfo", `
    <p><strong>गणना प्रणाली:</strong> ${escapeHTML(info.engine || "—")}</p>
    <p><strong>अयनांश:</strong> ${escapeHTML(info.ayanamsa || "—")}</p>
    <p><strong>अयनांश मान:</strong>
      ${Number.isFinite(numericAyanamsa) ? numericAyanamsa.toFixed(6) + "°" : "—"}
    </p>
    <p>${escapeHTML(info.varga_note || "")}</p>
  `);
}

/* ----------------------- D1–D60 VARGAS ----------------------- */


function createVargaGrid(chart, compact = false) {
  const root = document.createElement("div");
  root.className = compact
    ? "north-indian-chart north-indian-chart-compact"
    : "north-indian-chart";

  const ascendant = chart?.Ascendant;
  const ascSign = Number(ascendant?.sign_index);

  if (!Number.isInteger(ascSign) || ascSign < 0 || ascSign > 11) {
    const error = document.createElement("p");
    error.className = "varga-chart-note";
    error.textContent = "लग्न राशिको प्रमाणित sign_index उपलब्ध छैन।";
    root.appendChild(error);
    return root;
  }

  // उत्तर भारतीय शैलीमा भावको स्थान स्थिर हुन्छ।
  // लग्न राशिबाट प्रत्येक भावको राशि निकालिन्छ।
  const houses = Array.from({ length: 12 }, (_, i) => ({
    house: i + 1,
    signIndex: (ascSign + i) % 12,
    planets: []
  }));

  Object.entries(chart || {}).forEach(([name, item]) => {
    if (name === "Ascendant") return;

    const signIndex = Number(item?.sign_index);
    if (!Number.isInteger(signIndex) || signIndex < 0 || signIndex > 11) return;

    const houseIndex = (signIndex - ascSign + 12) % 12;
    houses[houseIndex].planets.push(planetNames[name] || name);
  });

  const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  svg.setAttribute("viewBox", "0 0 400 400");
  svg.setAttribute("class", "north-indian-chart-lines");
  svg.setAttribute("role", "img");
  svg.setAttribute("aria-label", "उत्तर भारतीय शैलीको बाह्र भावको कुण्डली");

  const lines = [
    "M 2 2 H 398 V 398 H 2 Z",
    "M 2 2 L 398 398",
    "M 398 2 L 2 398",
    "M 200 2 L 398 200 L 200 398 L 2 200 Z"
  ];

  lines.forEach((d) => {
    const path = document.createElementNS("http://www.w3.org/2000/svg", "path");
    path.setAttribute("d", d);
    svg.appendChild(path);
  });

  root.appendChild(svg);

  // प्रत्येक भावको स्थान उत्तर भारतीय चार्टअनुसार स्थिर।
  const positions = [
    [50, 25],  // 1: माथिको बीचको हीरा
    [25, 8],   // 2: माथि-बायाँ
    [8, 25],   // 3: बायाँ-माथि
    [25, 50],  // 4: बायाँको हीरा
    [8, 75],   // 5: बायाँ-तल
    [25, 92],  // 6: तल-बायाँ
    [50, 75],  // 7: तलको हीरा
    [75, 92],  // 8: तल-दायाँ
    [92, 75],  // 9: दायाँ-तल
    [75, 50],  // 10: दायाँको हीरा
    [92, 25],  // 11: दायाँ-माथि
    [75, 8]    // 12: माथि-दायाँ
  ];

  houses.forEach((house, index) => {
    const cell = document.createElement("div");
    cell.className = "north-indian-house";
    cell.dataset.house = String(house.house);

    cell.style.left = `${positions[index][0]}%`;
    cell.style.top = `${positions[index][1]}%`;

    const sign = document.createElement("span");
    sign.className = "north-indian-sign";
    sign.textContent = String(house.signIndex + 1)
      .replace(/\d/g, d => "०१२३४५६७८९"[Number(d)]);

    const occupants = document.createElement("div");
    occupants.className = "north-indian-occupants";

    if (index === 0) {
      const asc = document.createElement("span");
      asc.className = "north-indian-planet north-indian-ascendant";
      asc.textContent = "लग्न";
      occupants.appendChild(asc);
    }

    house.planets.forEach((planet) => {
      const item = document.createElement("span");
      item.className = "north-indian-planet";
      item.textContent = planet;
      occupants.appendChild(item);
    });

    cell.append(sign, occupants);
    root.appendChild(cell);
  });

  return root;
}

const VARGA_PURPOSES = {
  2: "होरा — धन, स्रोत र आर्थिक प्रवृत्तिको परम्परागत अध्ययन।",
  3: "द्रेष्काण — सहोदर, साहस, प्रयास र पराक्रम।",
  4: "चतुर्थांश — घर, भूमि, सम्पत्ति र सुख।",
  5: "पञ्चमांश — केही परम्परामा प्रतिभा तथा विशेष क्षमता; प्रयोगमा मतभेद छन्।",
  6: "षष्ठांश — स्वास्थ्य तथा चुनौतीसम्बन्धी केही परम्परागत अध्ययन; नियममा मतभेद छन्।",
  7: "सप्तमांश — सन्तान तथा सन्तानसम्बन्धी विषय।",
  8: "अष्टमांश — परिवर्तन तथा कठिनाइसम्बन्धी केही परम्परागत अध्ययन।",
  9: "नवमांश — धर्म, वैवाहिक जीवन र ग्रहको नवमांश स्थिति।",
  10: "दशमांश — कर्म, पेशा र सार्वजनिक भूमिकाको अध्ययन।",
  11: "एकादशांश — लाभ तथा उपलब्धिसम्बन्धी केही परम्परागत प्रयोग।",
  12: "द्वादशांश — वंश, माता-पिता र पारिवारिक पृष्ठभूमि।",
  16: "षोडशांश — वाहन, सुविधा र सुख।",
  20: "विंशांश — आध्यात्मिक अभ्यास तथा उपासना।",
  24: "चतुर्विंशांश — शिक्षा, अध्ययन र विद्या।",
  27: "भांश — क्षमता, सामर्थ्य र कमजोरीको परम्परागत अध्ययन।",
  30: "त्रिंशांश — कठिनाइ तथा अशुभ प्रवृत्तिको परम्परागत अध्ययन।",
  40: "खवेदांश — शुभ-अशुभ सूक्ष्म वर्गीय अध्ययन।",
  45: "अक्षवेदांश — चरित्र तथा धर्मसम्बन्धी केही परम्परागत अध्ययन।",
  60: "षष्ट्यंश — सूक्ष्म वर्ग; जन्मसमयको सानो फरकले पनि परिणाम बदलिन सक्छ।"
};

function vargaPurpose(number) {
  return VARGA_PURPOSES[number] ||
    `D${number} वर्ग — यस वर्गको विशिष्ट परम्परागत नियमअनुसार अध्ययन गर्नुपर्छ।`;
}

function addVargaHeading(box, title, description) {
  const heading = document.createElement("h3");
  heading.textContent = title;
  box.appendChild(heading);

  const note = document.createElement("p");
  note.className = "varga-chart-note";
  note.textContent = description;
  box.appendChild(note);
}

function renderVargaPlanetTable(
  box,
  chart,
  sourcePlanets = null,
  compareChart = null,
  divisionNumber = 1
) {
  if (!chart || typeof chart !== "object") {
    box.textContent = "ग्रहस्थितिको विवरण उपलब्ध छैन।";
    return;
  }

  const table = document.createElement("div");
  table.className = "table-responsive";

  const rows = Object.entries(chart).filter(([name]) => name !== "Ascendant");
  const tableElement = document.createElement("table");
  const division = `D${divisionNumber}`;

  const headers = [
    "ग्रह",
    `${division} राशि`,
    `${division} भाव`,
    "D1 अंश",
    "D1 अवस्था"
  ];

  if (compareChart) {
    headers.push("D9 राशि", "D9 भाव");
  }

  const thead = document.createElement("thead");
  const headerRow = document.createElement("tr");

  headers.forEach(label => {
    const th = document.createElement("th");
    th.textContent = label;
    headerRow.appendChild(th);
  });

  thead.appendChild(headerRow);
  tableElement.appendChild(thead);

  const tbody = document.createElement("tbody");
  const ascSign = Number(chart?.Ascendant?.sign_index);
  const compareAscSign = Number(compareChart?.Ascendant?.sign_index);

  function getHouse(item, ascendantSign) {
    const sign = Number(item?.sign_index);
    if (!Number.isInteger(sign) || !Number.isInteger(ascendantSign)) {
      return "—";
    }
    return String(((sign - ascendantSign + 12) % 12) + 1);
  }

  rows.forEach(([name, item]) => {
    const planet = sourcePlanets?.[name] || {};
    const degree = Number(planet.degree_in_sign);

    const state = [
      planet.dignity || "",
      planet.retrograde ? "वक्री" : "",
      planet.combust ? "अस्त" : ""
    ].filter(Boolean).join(" / ") || "D1 अवस्था उपलब्ध छैन";

    const cells = [
      planetNames[name] || name,
      item?.sign || "—",
      getHouse(item, ascSign),
      Number.isFinite(degree) ? `${degree.toFixed(2)}°` : "—",
      state
    ];

    if (compareChart) {
      cells.push(
        compareChart?.[name]?.sign || "—",
        getHouse(compareChart?.[name], compareAscSign)
      );
    }

    const tr = document.createElement("tr");
    cells.forEach(value => {
      const td = document.createElement("td");
      td.textContent = String(value);
      tr.appendChild(td);
    });
    tbody.appendChild(tr);
  });

  tableElement.appendChild(tbody);
  table.appendChild(tableElement);
  box.appendChild(table);
}


function renderVargaAnalysis(container, analysis) {
  if (!container || !analysis) return;

  const section = document.createElement("section");
  section.className = "varga-analysis-section";
  section.style.marginTop = "18px";

  addVargaHeading(
    section,
    `${analysis.name || "वर्ग"} विस्तृत भाव विश्लेषण`,
    `${analysis.purpose || ""} लग्न: ${analysis.ascendant_sign || "उपलब्ध छैन"}। ` +
    `${analysis.house_method || "भाव पद्धति उपलब्ध छैन।"}`
  );

  if (!analysis.available) {
    const unavailable = document.createElement("p");
    unavailable.textContent = analysis.message || "विस्तृत विश्लेषण उपलब्ध छैन।";
    section.appendChild(unavailable);
    container.appendChild(section);
    return;
  }

  const summary = document.createElement("p");
  summary.className = "varga-chart-note";
  summary.textContent =
    `उपलब्ध ग्रह: ${analysis.planet_count ?? 0}। ` +
    "तलका १२ भावमा राशि, भावेश, ग्रहस्थिति र दृष्टि छुट्टाछुट्टै देखाइएको छ।";
  section.appendChild(summary);

  // Planet-by-planet divisional chart analysis
  const planetHeading = document.createElement("h3");
  planetHeading.textContent = "ग्रहगत विस्तृत विश्लेषण";
  planetHeading.style.marginTop = "20px";
  section.appendChild(planetHeading);

  const planetGrid = document.createElement("div");
  planetGrid.className = "varga-planet-analysis-grid";
  planetGrid.style.display = "grid";
  planetGrid.style.gridTemplateColumns = "repeat(auto-fit, minmax(260px, 1fr))";
  planetGrid.style.gap = "12px";

  (analysis.planet_analysis || []).forEach(planet => {
    const card = document.createElement("article");
    card.className = "varga-analysis-card varga-planet-card";
    card.style.padding = "14px";
    card.style.border = "1px solid var(--border-color, #ddd)";
    card.style.borderRadius = "10px";
    card.style.background = "var(--card-bg, transparent)";

    const title = document.createElement("h4");
    title.textContent = planet.planet_np || planet.planet || "ग्रह";
    card.appendChild(title);

    const addDetail = (label, value) => {
      const p = document.createElement("p");
      p.textContent = `${label}: ${value || "उपलब्ध छैन"}`;
      card.appendChild(p);
    };

    addDetail("राशि", planet.sign);
    addDetail("भाव", `${planet.house || "—"} औँ`);
    addDetail("राशि अवस्था", planet.dignity?.label);

    const owned = (planet.owned_houses || [])
      .map(h => `${h} औँ`).join(", ");
    addDetail("स्वामित्व भएका भाव", owned || "यस लग्नमा स्वामित्व छैन");

    const conjunctions = (planet.conjunctions || []).join(", ");
    addDetail("एउटै राशिमा रहेका ग्रह", conjunctions || "अन्य ग्रह छैन");

    const given = (planet.aspects_given || []).map(item =>
      `${item.aspect_number} औँ दृष्टि → ${item.target_house} औँ भाव (${item.target_sign})`
    ).join("; ");
    addDetail("दिने दृष्टि", given || "उपलब्ध छैन");

    const received = (planet.aspects_received || []).map(item =>
      `${item.planet_np} को ${item.aspect_number} औँ दृष्टि`
    ).join("; ");
    addDetail("पाउने दृष्टि", received || "देखिएन");

    // Sign lord (dispositor) and its chart relationship
    const dispositor = planet.dispositor || {};
    const dispositorDetails = document.createElement("details");
    dispositorDetails.className = "varga-planet-dispositor";

    const dispositorSummary = document.createElement("summary");
    dispositorSummary.textContent = "राशि स्वामी (Dispositor)";
    dispositorDetails.appendChild(dispositorSummary);

    const dispositorInfo = document.createElement("p");

    if (dispositor.available && dispositor.relationship === "self_owned") {
      dispositorInfo.textContent =
        `${dispositor.planet_np || dispositor.planet || "स्वयं"} — आफ्नै राशिको स्वामी`;
    } else if (dispositor.available) {
      const relation = dispositor.relationship || {};
      dispositorInfo.textContent =
        `${dispositor.planet_np || dispositor.planet || "ग्रह"}` +
        `; राशि: ${dispositor.sign || "—"}` +
        `; भाव: ${dispositor.house || "—"}` +
        `; प्राकृतिक: ${relation.natural_label || "निर्धारण छैन"}` +
        `; तात्कालिक: ${relation.temporary_label || "निर्धारण छैन"}` +
        `; संयुक्त: ${relation.compound_label || "निर्धारण छैन"}`;
    } else {
      dispositorInfo.textContent =
        dispositor.message || "राशि स्वामीको ग्रहस्थिति उपलब्ध छैन।";
    }

    dispositorDetails.appendChild(dispositorInfo);
    card.appendChild(dispositorDetails);

    const relationships = planet.relationships || [];

    if (relationships.length) {
      const relationDetails = document.createElement("details");
      relationDetails.className = "varga-planet-relationships";

      const relationSummary = document.createElement("summary");
      relationSummary.textContent = "अन्य ग्रहसँगको मैत्रीसम्बन्ध";
      relationDetails.appendChild(relationSummary);

      const relationList = document.createElement("ul");

      relationships.forEach(relation => {
        const li = document.createElement("li");

        li.textContent =
          (relation.planet_np || relation.planet || "ग्रह") +
          " — प्राकृतिक: " + (relation.natural_label || "निर्धारण छैन") +
          "; तात्कालिक: " + (relation.temporary_label || "निर्धारण छैन") +
          "; संयुक्त: " + (relation.compound_label || "निर्धारण छैन");

        relationList.appendChild(li);
      });

      relationDetails.appendChild(relationList);
      card.appendChild(relationDetails);
    }

    const interpretation = document.createElement("p");
    interpretation.textContent =
      planet.interpretation || "विस्तृत व्याख्या उपलब्ध छैन।";
    interpretation.className = "varga-planet-interpretation";
    card.appendChild(interpretation);

    if (planet.limitations?.length) {
      const details = document.createElement("details");
      const summary = document.createElement("summary");
      summary.textContent = "यस ग्रहको विश्लेषणका सीमाहरू";
      details.appendChild(summary);

      const list = document.createElement("ul");
      planet.limitations.forEach(item => {
        const li = document.createElement("li");
        li.textContent = item;
        list.appendChild(li);
      });
      details.appendChild(list);
      card.appendChild(details);
    }

    planetGrid.appendChild(card);
  });

  if (planetGrid.childElementCount) {
    section.appendChild(planetGrid);
  } else {
    const unavailable = document.createElement("p");
    unavailable.textContent = "ग्रहगत विस्तृत विश्लेषण उपलब्ध छैन।";
    section.appendChild(unavailable);
  }

  const grid = document.createElement("div");
  grid.className = "varga-analysis-grid";
  grid.style.display = "grid";
  grid.style.gridTemplateColumns = "repeat(auto-fit, minmax(250px, 1fr))";
  grid.style.gap = "12px";

  (analysis.houses || []).forEach(house => {
    const card = document.createElement("article");
    card.className = "varga-analysis-card";
    card.style.padding = "12px";
    card.style.border = "1px solid var(--border-color, #ddd)";
    card.style.borderRadius = "10px";
    card.style.background = "var(--card-bg, transparent)";

    const title = document.createElement("h4");
    title.textContent =
      `${house.house} औँ भाव — ${house.theme || ""} (${house.sign || "—"})`;
    card.appendChild(title);

    const lord = document.createElement("p");
    lord.textContent = `भावेश: ${house.lord_np || house.lord || "—"}`;
    card.appendChild(lord);

    const lordPosition = document.createElement("p");
    if (house.lord_position) {
      lordPosition.textContent =
        `भावेशको स्थिति: ${house.lord_position.sign || "—"} राशि, ` +
        `${house.lord_position.house || "—"} औँ भाव`;
    } else {
      lordPosition.textContent = "भावेशको स्थिति उपलब्ध छैन।";
    }
    card.appendChild(lordPosition);

    const occupants = document.createElement("p");
    occupants.textContent = "स्थित ग्रह: " +
      ((house.occupants || []).map(item => item.planet_np).join(", ") || "कुनै ग्रह छैन");
    card.appendChild(occupants);

    const aspects = document.createElement("p");
    aspects.textContent = "दृष्टि: " +
      ((house.aspects || []).map(item =>
        `${item.planet_np} (${item.aspect_number} औँ)`
      ).join(", ") || "देखिएन");
    card.appendChild(aspects);

    const interpretation = document.createElement("p");
    interpretation.textContent = house.interpretation || "व्याख्या उपलब्ध छैन।";
    card.appendChild(interpretation);

    if (house.conjunctions?.length) {
      const conjunction = document.createElement("p");
      conjunction.textContent =
        "युति संकेत: " + house.conjunctions
          .map(item => item.planets.join(" + "))
          .join("; ") +
        "। अंश/अर्ब उपलब्ध नभएकाले राशि-आधारित उपस्थिति मात्र हो।";
      card.appendChild(conjunction);
    }

    grid.appendChild(card);
  });

  section.appendChild(grid);

  if (analysis.limitations?.length) {
    const limits = document.createElement("details");
    limits.style.marginTop = "12px";
    const summary = document.createElement("summary");
    summary.textContent = "गणना आधार तथा सीमाहरू";
    limits.appendChild(summary);

    const list = document.createElement("ul");
    analysis.limitations.forEach(item => {
      const li = document.createElement("li");
      li.textContent = item;
      list.appendChild(li);
    });
    limits.appendChild(list);
    section.appendChild(limits);
  }

  container.appendChild(section);
}

function renderPrimaryVargaCharts(vargas, planets, analysis = {}) {
  const d1Box = $("d1MainChart");
  const d9Box = $("d9MainChart");
  const d1Details = $("d1PlanetDetails");
  const d9Details = $("d9PlanetComparison");

  if (d1Box) {
    d1Box.innerHTML = "";
    if (vargas?.D1) {
      d1Box.appendChild(createVargaGrid(vargas.D1));
    } else {
      d1Box.textContent = "D1 चार्ट उपलब्ध छैन।";
    }
  }

  if (d9Box) {
    d9Box.innerHTML = "";
    if (vargas?.D9) {
      d9Box.appendChild(createVargaGrid(vargas.D9));
    } else {
      d9Box.textContent = "D9 चार्ट उपलब्ध छैन।";
    }
  }

  if (d1Details) {
    d1Details.innerHTML = "";
    addVargaHeading(
      d1Details,
      "D1 ग्रहस्थिति",
      "ग्रहको वास्तविक जन्मकुण्डली राशि र भाव। ग्रहको dignity, वक्री तथा अस्त अवस्था उपलब्ध D1 गणनाबाट लिइएको हो।"
    );
    renderVargaPlanetTable(d1Details, vargas?.D1, planets);
  }

  if (d9Details) {
    d9Details.innerHTML = "";
    addVargaHeading(
      d9Details,
      "D1 र D9 ग्रहस्थिति तुलना",
      "यो तुलना राशि स्थितिमा आधारित छ। D9 को राशि परिवर्तनलाई एक्लै शुभ वा अशुभ निष्कर्ष मानिएको छैन।"
    );
    renderVargaPlanetTable(d9Details, vargas?.D1, planets, vargas?.D9);
  }

  renderVargaAnalysis(d1Box, analysis?.D1);
  renderVargaAnalysis(d9Box, analysis?.D9);
}

function setupVargaSelector(vargas, planets = {}, analysis = {}) {
  renderPrimaryVargaCharts(vargas, planets, analysis);

  const select = $("vargaSelect");
  if (!select) return;

  select.innerHTML = "";

  for (let i = 2; i <= 60; i++) {
    const option = document.createElement("option");
    option.value = String(i);
    const chart = vargas?.[`D${i}`];
    const hasChart = chart && typeof chart === "object" && Object.keys(chart).length > 0;
    const availability = hasChart ? "" : " — गणना उपलब्ध छैन";
    option.textContent = `D${i} — ${vargaPurpose(i).split("—")[0].trim()}${availability}`;
    select.appendChild(option);
  }

  select.value = "2";
  select.onchange = () => displayVarga(vargas, Number(select.value), planets, analysis);

  displayVarga(vargas, 2, planets, analysis);
}

function displayVarga(vargas, number, planets = {}, analysis = {}) {
  const key = `D${number}`;
  const chart = vargas?.[key];
  const box = $("vargaResult");
  if (!box) return;

  box.innerHTML = "";

  if (!chart || typeof chart !== "object" || Object.keys(chart).length === 0) {
    addVargaHeading(
      box,
      `${key} वर्ग कुण्डली`,
      vargaPurpose(number)
    );

    const unavailable = document.createElement("p");
    unavailable.className = "varga-chart-note";
    unavailable.setAttribute("role", "status");
    unavailable.textContent =
      analysis?.[key]?.message ||
      `${key} को गणना सूत्र प्रमाणित नभएकाले यो वर्ग कुण्डली अहिले उपलब्ध छैन।`;
    box.appendChild(unavailable);
    return;
  }

  addVargaHeading(
    box,
    `${key} वर्ग कुण्डली`,
    vargaPurpose(number)
  );

  const note = document.createElement("p");
  note.className = "varga-chart-note";
  note.textContent =
    "चार्टमा लग्न राशिबाट भाव क्रम निर्धारण गरिएको छ। राशि अंकले मेषदेखि मीनसम्मको क्रम जनाउँछ।";
  box.appendChild(note);

  box.appendChild(createVargaGrid(chart));

  const details = document.createElement("div");
  details.className = "varga-planet-details";
  addVargaHeading(
    details,
    `${key} ग्रहहरूको राशि तथा भाव स्थिति`,
    "यो तालिका उपलब्ध वर्गीय राशि र त्यस वर्गको लग्नबाट निकालिएको भावमा आधारित छ। D1 का dignity, वक्री र अस्त अवस्था D1 का तथ्य हुन्; तिनलाई स्वतः यस वर्गको बल मानिएको छैन।"
  );
  renderVargaPlanetTable(details, chart, planets, null, number);
  box.appendChild(details);
  renderVargaAnalysis(box, analysis?.[key]);
}


/* ----------------------- YOGA / DOSHA ----------------------- */

function renderYogaDosha(data) {
  if (!data || typeof data !== "object") return;

  let box = $("yogaDoshaResult");
  if (!box) {
    box = document.createElement("section");
    box.id = "yogaDoshaResult";
    box.className = "result-card";
    box.innerHTML = "<h3>योग तथा दोष विश्लेषण</h3><div id='yogaDoshaContent'></div>";
    $("resultSection")?.appendChild(box);
  }

  const content = $("yogaDoshaContent") || box;
  const items = [
    ["manglik_dosha", "मांगलिक दोष"],
    ["gajakesari_yoga", "गजकेसरी योग"],
    ["kaal_sarp_dosha", "कालसर्प दोष"],
    ["pitru_dosha", "पितृ दोष"]
  ];

  const html = items.map(([key, title]) => {
    const item = data[key];
    if (!item) return "";
    const preliminary = item.status === "preliminary";
    const unavailable = item.status === "unavailable";
    const border = preliminary ? "#b8860b" : (unavailable ? "#888" : "#b8860b");
    const statusLabel = preliminary
      ? "प्रारम्भिक स्थानगत सङ्केत — पुष्टि भएको योग/दोष होइन"
      : (unavailable ? "गणना उपलब्ध छैन" : "स्थिति अप्रमाणित");
    return `
      <div style="margin-bottom:10px;padding:10px;border-left:4px solid ${border};background:#f9f9f9;">
        <strong>${title}:</strong>
        <div style="font-size:.9em;color:#765b12;margin:4px 0;">${escapeHTML(statusLabel)}</div>
        ${escapeHTML(item.description || "विवरण उपलब्ध छैन।")}
        ${item.limitation ? `<div style="font-size:.88em;color:#666;margin-top:5px;">${escapeHTML(item.limitation)}</div>` : ""}
      </div>
    `;
  }).join("");

  content.innerHTML = html || "<p>योग–दोषको विवरण उपलब्ध छैन।</p>";
}

/* ----------------------- VIMSHOTTARI DASHA ----------------------- */

function createDashaSection() {
  let section = $("dashaSection");
  if (section) return section;

  section = document.createElement("section");
  section.id = "dashaSection";
  section.className = "result-card";
  section.innerHTML = `
    <h3>🪐 विम्शोत्तरी दशा</h3>
    <div id="dashaLoading" class="status-message info">दशा गणना हुँदैछ...</div>
    <div id="dashaContent" hidden>
      <div id="dashaBirthSummary"></div>
      <h4 style="margin-top:18px;color:#54258a;">जन्म समयमा चलिरहेको दशा</h4>
      <div id="currentDashaResult"></div>
      <div id="dashaPhalaResult"></div>
      <h4 style="margin-top:20px;color:#54258a;">जन्म महादशाको बाँकी अवधि</h4>
      <div id="dashaBalanceResult"></div>
      <h4 style="margin-top:20px;color:#54258a;">महादशा तालिका</h4>
      <div id="mahadashaResult"></div>
      <p style="font-size:12px;color:#766d82;margin-top:15px;">
        गणना आधार: 120 वर्षको विम्शोत्तरी चक्र, 365.2425 दिनको वर्ष र लाहिरी अयनांश।
        यो ज्योतिषीय गणना हो।
      </p>
    </div>
  `;
  $("resultSection")?.appendChild(section);
  return section;
}

const dashaUiLabels = {
  ne: {
    unavailable: "अवधि उपलब्ध छैन।", planet: "ग्रह", start: "सुरु",
    end: "समाप्त", days: "दिन", viewPratyantara: "को प्रत्यन्तरदशा हेर्नुहोस्",
    birthNakshatra: "जन्म नक्षत्र", nakshatraLord: "नक्षत्र स्वामी",
    nakshatraNumber: "नक्षत्र नम्बर", maha: "महादशा",
    antara: "अन्तर्दशा", pratyantara: "प्रत्यन्तर्दशा",
    balanceYears: "बाँकी वर्ष", balanceDays: "बाँकी दिन",
    elapsedYears: "बितिसकेको वर्ष", from: "देखि", duration: "अवधि",
    mahaDetailsUnavailable: "महादशा विवरण उपलब्ध भएन।",
    interpretationUnavailable: "दशा फलादेश उपलब्ध छैन।",
    calculationFailed: "दशा गणना असफल भयो।",
    calculating: "विम्शोत्तरी दशा गणना हुँदैछ।",
    heading: "दशा फलादेश", conditions: "विशेष अवस्था",
    favorable: "अनुकूल पक्ष", challenges: "चुनौती तथा सावधानी",
    remedy: "परम्परागत उपाय", mantra: "मन्त्र", meaning: "अर्थ",
    method: "विधि", weekday: "सम्बन्धित बार", caution: "सावधानी"
  },
  hi: {
    unavailable: "अवधि उपलब्ध नहीं है।", planet: "ग्रह", start: "आरंभ",
    end: "समाप्ति", days: "दिन", viewPratyantara: "की प्रत्यंतरदशा देखें",
    birthNakshatra: "जन्म नक्षत्र", nakshatraLord: "नक्षत्र स्वामी",
    nakshatraNumber: "नक्षत्र संख्या", maha: "महादशा",
    antara: "अंतर्दशा", pratyantara: "प्रत्यंतरदशा",
    balanceYears: "शेष वर्ष", balanceDays: "शेष दिन",
    elapsedYears: "बीते हुए वर्ष", from: "से", duration: "अवधि",
    mahaDetailsUnavailable: "महादशा का विवरण उपलब्ध नहीं है।",
    interpretationUnavailable: "दशा फलादेश उपलब्ध नहीं है।",
    calculationFailed: "दशा गणना असफल हुई।",
    calculating: "विंशोत्तरी दशा की गणना हो रही है।",
    heading: "दशा फलादेश", conditions: "विशेष स्थिति",
    favorable: "अनुकूल पक्ष", challenges: "चुनौतियाँ और सावधानियाँ",
    remedy: "पारंपरिक उपाय", mantra: "मंत्र", meaning: "अर्थ",
    method: "विधि", weekday: "संबंधित वार", caution: "सावधानी"
  },
  en: {
    unavailable: "No period data is available.", planet: "Planet",
    start: "Start", end: "End", days: "Days",
    viewPratyantara: "View Pratyantardasha",
    birthNakshatra: "Birth Nakshatra", nakshatraLord: "Nakshatra Lord",
    nakshatraNumber: "Nakshatra Number", maha: "Mahadasha",
    antara: "Antardasha", pratyantara: "Pratyantardasha",
    balanceYears: "Balance (years)", balanceDays: "Balance (days)",
    elapsedYears: "Elapsed years", from: "to", duration: "Duration",
    mahaDetailsUnavailable: "Mahadasha details are unavailable.",
    interpretationUnavailable: "Dasha interpretation is unavailable.",
    calculationFailed: "Dasha calculation failed.",
    calculating: "Calculating Vimshottari Dasha...",
    heading: "Dasha Interpretation", conditions: "Special Conditions",
    favorable: "Favorable Indications", challenges: "Challenges and Cautions",
    remedy: "Traditional Remedies", mantra: "Mantra", meaning: "Meaning",
    method: "Method", weekday: "Associated Weekday", caution: "Caution"
  },
  sa: {
    unavailable: "कालावधिविवरणम् उपलब्धं नास्ति।", planet: "ग्रहः",
    start: "आरम्भः", end: "समाप्तिः", days: "दिनानि",
    viewPratyantara: "प्रत्यन्तरदशां पश्यतु",
    birthNakshatra: "जन्मनक्षत्रम्", nakshatraLord: "नक्षत्रस्वामी",
    nakshatraNumber: "नक्षत्रसङ्ख्या", maha: "महादशा",
    antara: "अन्तर्दशा", pratyantara: "प्रत्यन्तर्दशा",
    balanceYears: "अवशिष्टवर्षाणि", balanceDays: "अवशिष्टदिनानि",
    elapsedYears: "व्यतीतवर्षाणि", from: "आरभ्य", duration: "अवधिः",
    mahaDetailsUnavailable: "महादशाविवरणम् उपलब्धं नास्ति।",
    interpretationUnavailable: "दशाफलविचारः उपलब्धः नास्ति।",
    calculationFailed: "दशागणना विफला अभवत्।",
    calculating: "विंशोत्तरीदशायाः गणना प्रचलति...",
    heading: "दशाफलविचारः", conditions: "विशेषस्थितयः",
    favorable: "अनुकूलफलानि", challenges: "आव्हानानि सावधानताश्च",
    remedy: "पारम्परिकोपायाः", mantra: "मन्त्रः", meaning: "अर्थः",
    method: "विधिः", weekday: "सम्बद्धवासरः", caution: "सावधानी"
  }
};

const dashaPhalaLabels = {
  ne: {
    heading:"दशा ग्रहस्थिति", planet:"दशा स्वामी", conditions:"देखिएका अवस्था",
    favorable:"प्रमाणित अनुकूल फल", challenges:"प्रमाणित चुनौती",
    remedy:"उपाय", mantra:"मन्त्र", meaning:"अर्थ", method:"विधि",
    weekday:"सम्बन्धित बार", caution:"प्रमाणीकरण स्थिति",
    unavailable:"दशा ग्रहस्थिति उपलब्ध छैन।",
    periodLords:"तीन तहका दशा स्वामी", maha:"महादशा", antara:"अन्तर्दशा",
    pratyantara:"प्रत्यन्तर्दशा", house:"भाव", sign:"राशि सूचकाङ्क",
    longitude:"दीर्घांश", dignity:"ग्रहको अवस्था", facts:"ग्रहगत तथ्य",
    noPrediction:"प्रमाणित नियम नभएकाले फलादेश दिइएको छैन।"
  },
  hi: {
    heading:"दशा ग्रहस्थिति", planet:"दशा स्वामी", conditions:"दर्ज स्थितियाँ",
    favorable:"प्रमाणित अनुकूल फल", challenges:"प्रमाणित चुनौतियाँ",
    remedy:"उपाय", mantra:"मंत्र", meaning:"अर्थ", method:"विधि",
    weekday:"संबंधित वार", caution:"सत्यापन स्थिति",
    unavailable:"दशा ग्रहस्थिति उपलब्ध नहीं है।",
    periodLords:"तीन स्तरों के दशा स्वामी", maha:"महादशा", antara:"अंतर्दशा",
    pratyantara:"प्रत्यंतरदशा", house:"भाव", sign:"राशि सूचकांक",
    longitude:"दीर्घांश", dignity:"ग्रह की स्थिति", facts:"ग्रह संबंधी तथ्य",
    noPrediction:"प्रमाणित नियम उपलब्ध न होने से फलादेश नहीं दिया गया है।"
  },
  en: {
    heading:"Dasha Planetary Facts", planet:"Dasha Lord", conditions:"Recorded Conditions",
    favorable:"Verified Favorable Results", challenges:"Verified Challenges",
    remedy:"Remedies", mantra:"Mantra", meaning:"Meaning", method:"Method",
    weekday:"Associated Weekday", caution:"Verification Status",
    unavailable:"Dasha planetary facts are unavailable.",
    periodLords:"Three Dasha Levels", maha:"Mahadasha", antara:"Antardasha",
    pratyantara:"Pratyantardasha", house:"House", sign:"Sign Index",
    longitude:"Longitude", dignity:"Dignity", facts:"Planetary Facts",
    noPrediction:"No prediction is provided without verified rules."
  },
  sa: {
    heading:"दशाग्रहस्थितयः", planet:"दशेशः", conditions:"अभिलिखितस्थितयः",
    favorable:"प्रमाणितानुकूलफलानि", challenges:"प्रमाणिताः समस्याः",
    remedy:"उपायाः", mantra:"मन्त्रम्", meaning:"अर्थः", method:"विधिः",
    weekday:"सम्बद्धवासरः", caution:"प्रमाणीकरणस्थितिः",
    unavailable:"दशाग्रहस्थितयः अनुपलब्धाः।",
    periodLords:"दशानां त्रयः स्तराः", maha:"महादशा", antara:"अन्तर्दशा",
    pratyantara:"प्रत्यन्तर्दशा", house:"भावः", sign:"राशिसूचकाङ्कः",
    longitude:"दीर्घांशः", dignity:"ग्रहावस्था", facts:"ग्रहविषयकानि तथ्यानि",
    noPrediction:"प्रमाणितनियमाभावात् फलादेशः न दीयते।"
  }
};

function dashaLanguage() {
  const lang = currentKundaliLanguage();
  return dashaUiLabels[lang] ? lang : "ne";
}

function dashaText(key) {
  return dashaUiLabels[dashaLanguage()][key] || dashaUiLabels.ne[key] || key;
}

function dashaDigits(value) {
  const text = String(value ?? "");
  return window.JyotishLanguage?.digits
    ? window.JyotishLanguage.digits(text, dashaLanguage())
    : text;
}

function formatDashaDate(value) {
  if (!value) return "—";
  const text = String(value).replace("T", " ").replace(/\+00:00$/, " UTC").slice(0, 19);
  return dashaDigits(text);
}

function formatDashaNumber(value, decimals = 2) {
  const number = Number(value);
  return dashaDigits(Number.isFinite(number) ? number.toFixed(decimals) : "—");
}

function dashaLordName(lord) {
  const raw = dashaNames[lord] || lord || "—";
  return translateText(raw, dashaLanguage());
}

function dashaPeriodTable(periods, level) {
  if (!Array.isArray(periods) || !periods.length) {
    return `<p>${escapeHTML(dashaText("unavailable"))}</p>`;
  }

  return `
    <div class="table-wrap">
      <table>
        <thead><tr>
          <th>${escapeHTML(dashaText("planet"))}</th>
          <th>${escapeHTML(dashaText("start"))}</th>
          <th>${escapeHTML(dashaText("end"))}</th>
          <th>${escapeHTML(dashaText("days"))}</th>
        </tr></thead>
        <tbody>
          ${periods.map((period) => `
            <tr>
              <td>${escapeHTML(dashaLordName(period.lord))}</td>
              <td>${escapeHTML(formatDashaDate(period.start))}</td>
              <td>${escapeHTML(formatDashaDate(period.end))}</td>
              <td>${escapeHTML(formatDashaNumber(period.duration_days))}</td>
            </tr>
            ${level === "antardasha" && Array.isArray(period.pratyantardasha) ? `
              <tr>
                <td colspan="4" style="white-space:normal;text-align:left;">
                  <details>
                    <summary>${escapeHTML(dashaLordName(period.lord))} ${escapeHTML(dashaText("viewPratyantara"))}</summary>
                    ${dashaPeriodTable(period.pratyantardasha, "pratyantardasha")}
                  </details>
                </td>
              </tr>
            ` : ""}
          `).join("")}
        </tbody>
      </table>
    </div>
  `;
}


function renderDashaPhala(data) {
  const lang = dashaLanguage();
  const L = dashaPhalaLabels[lang] || dashaPhalaLabels.ne;
  const f = data?.phala_i18n?.[lang];

  if (!f || !f.success) {
    return `<p>${escapeHTML(L.unavailable)}</p>`;
  }

  const esc = v => escapeHTML(String(v ?? "—"));
  const planets = Array.isArray(f.period_planets) ? f.period_planets : [];
  const levelLabels = {
    mahadasha: L.maha,
    antardasha: L.antara,
    pratyantardasha: L.pratyantara
  };

  const planetRows = planets.map(item => {
    const facts = Array.isArray(item.facts) ? item.facts.join(", ") : "";
    const details = item.available
      ? `<small>${esc(L.house)}: ${esc(item.house)}</small>
         <small>${esc(L.sign)}: ${esc(item.sign_index)}</small>
         <small>${esc(L.longitude)}: ${esc(item.longitude)}</small>
         <small>${esc(L.dignity)}: ${esc(item.dignity)}</small>
         ${facts ? `<small>${esc(L.facts)}: ${esc(facts)}</small>` : ""}`
      : `<small>${esc(item.message)}</small>`;

    return `<div class="panchang-item">
      <span>${esc(levelLabels[item.level] || item.level_name || item.level)}</span>
      <strong>${esc(item.name || item.key)}</strong>
      ${details}
    </div>`;
  }).join("");

  return `
    <section class="result-card" style="margin-top:18px;">
      <h4>${esc(f.title || L.heading)}</h4>
      <h4>${esc(L.periodLords)}</h4>
      <div class="panchang-grid">${planetRows}</div>
      ${f.interpretation_message
        ? `<p class="status-message info">${esc(f.interpretation_message)}</p>` : ""}
      ${f.caution
        ? `<p class="status-message info"><strong>${esc(L.caution)}:</strong> ${esc(f.caution)}</p>` : ""}
    </section>
  `;
}

function displayDasha(data) {
  if (!data || data.error) {
    throw new Error(data?.error || dashaText("calculationFailed"));
  }

  const loading = $("dashaLoading");
  const content = $("dashaContent");
  if (loading) loading.hidden = true;
  if (content) content.hidden = false;

  setHTML("dashaBirthSummary", `
    <div class="panchang-grid">
      <div class="panchang-item"><span>${escapeHTML(dashaText("birthNakshatra"))}</span><strong>${escapeHTML(data.nakshatra || "—")}</strong></div>
      <div class="panchang-item"><span>${escapeHTML(dashaText("nakshatraLord"))}</span><strong>${escapeHTML(dashaLordName(data.birth_dasha_lord))}</strong></div>
      <div class="panchang-item"><span>${escapeHTML(dashaText("nakshatraNumber"))}</span><strong>${escapeHTML(dashaDigits(data.nakshatra_number ?? "—"))}</strong></div>
    </div>
  `);

  const current = data.current_at_birth || {};
  const currentItems = [
    [dashaText("maha"), current.mahadasha],
    [dashaText("antara"), current.antardasha],
    [dashaText("pratyantara"), current.pratyantardasha]
  ];

  setHTML("currentDashaResult", `
    <div class="panchang-grid">
      ${currentItems.map(([label, item]) => `
        <div class="panchang-item">
          <span>${escapeHTML(label)}</span>
          <strong>${escapeHTML(dashaLordName(item?.lord))}</strong>
          <small>${escapeHTML(formatDashaDate(item?.start))}</small>
          <small>${escapeHTML(dashaText("from"))} ${escapeHTML(formatDashaDate(item?.end))}</small>
        </div>
      `).join("")}
    </div>
  `);

  const balance = [
    [dashaText("balanceYears"), data.mahadasha_balance_at_birth_years, 4],
    [dashaText("balanceDays"), data.mahadasha_balance_at_birth_days, 2],
    [dashaText("elapsedYears"), data.mahadasha_elapsed_at_birth_years, 4]
  ];

  setHTML("dashaBalanceResult", `
    <div class="panchang-grid">
      ${balance.map(([label, value, decimals]) => `
        <div class="panchang-item">
          <span>${escapeHTML(label)}</span>
          <strong>${escapeHTML(formatDashaNumber(value, decimals))}</strong>
        </div>
      `).join("")}
    </div>
  `);

  const mahadashas = Array.isArray(data.mahadashas) ? data.mahadashas : [];
  setHTML("mahadashaResult", mahadashas.map((md) => `
    <details>
      <summary>
        ${escapeHTML(dashaLordName(md.lord))} ${escapeHTML(dashaText("maha"))} |
        ${escapeHTML(formatDashaDate(md.start))} ${escapeHTML(dashaText("from"))}
        ${escapeHTML(formatDashaDate(md.end))}
      </summary>
      <p style="font-size:12px;margin:10px 0;">
        ${escapeHTML(dashaText("duration"))}: ${escapeHTML(formatDashaNumber(md.duration_days))} ${escapeHTML(dashaText("days"))}
      </p>
      ${dashaPeriodTable(md.antardasha || [], "antardasha")}
    </details>
  `).join("") || escapeHTML(dashaText("mahaDetailsUnavailable")));

  setHTML("dashaPhalaResult", renderDashaPhala(data));
}

async function loadAndDisplayDasha(payload) {
  createDashaSection();

  const loading = $("dashaLoading");
  const content = $("dashaContent");

  if (loading) {
    loading.hidden = false;
    loading.className = "status-message info";
    loading.textContent = dashaText("calculating");
  }
  if (content) content.hidden = true;

  try {
    const response = await fetch(`${API_BASE}/api/dasha`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    });

    const result = await response.json();

    if (!response.ok || !result.success) {
      throw new Error(
        result.detail || result.error || result.dasha?.error ||
        dashaText("calculationFailed")
      );
    }

    dashaData = result.dasha || result;
    displayDasha(dashaData);

    // Some backends may return yoga/dosha with the dasha response.
    if (result.yogas_doshas) renderYogaDosha(result.yogas_doshas);

  } catch (error) {
    console.error("Dasha error:", error);

    if (loading) {
      loading.hidden = false;
      loading.className = "status-message error";
      loading.textContent = dashaText("calculationFailed");
    }

    if (content) content.hidden = true;
  }
}

/* ----------------------- ASHTAKAVARGA ----------------------- */

function createAshtakavargaSection() {
  let section = $("ashtakavargaSection");
  if (section) return section;

  section = document.createElement("section");
  section.id = "ashtakavargaSection";
  section.className = "result-card";
  section.innerHTML = `
    <h3>🔱 अष्टकवर्ग विश्लेषण</h3>
    <div id="ashtakavargaLoading" class="status-message info">अष्टकवर्ग गणना हुँदैछ...</div>
    <div id="ashtakavargaContent" hidden>
      <h4>१. मूल सर्वाष्टकवर्ग (SAV)</h4>
      <div id="savSummary"></div><div id="savTable"></div>
      <h4 style="margin-top:22px;">मूल सर्वाष्टकवर्ग विश्लेषण</h4>
      <div id="savAnalysis"></div>
      <h4 style="margin-top:25px;">२. भिन्नाष्टकवर्ग (BAV)</h4>
      <p>सात ग्रहको छुट्टाछुट्टै बिन्दु विवरण।</p><div id="bavResult"></div>
      <h4 style="margin-top:28px;">३. त्रिकोण शोधन</h4>
      <p>प्रत्येक ग्रहको BAV मा त्रिकोण शोधनपछिको परिणाम।</p>
      <div id="trikonaSummary"></div><div id="trikonaBavResult"></div><div id="trikonaSavResult"></div>
      <h4 style="margin-top:28px;">४. एकाधिपत्य शोधन</h4>
      <p>त्रिकोण शोधनपछि एकाधिपत्य शोधन गरिएको परिणाम।</p>
      <div id="ekadhipatyaBavResult"></div><div id="ekadhipatyaSavResult"></div>
      <h4 style="margin-top:28px;">५. शोधन पिण्ड (Shodhya Pinda)</h4>
      <p>एकाधिपत्य शोधनपछिको BAV बाट राशि पिण्ड, ग्रह पिण्ड र शोधन पिण्डको गणना।</p>
      <div id="shodhyaPindaResult"></div><div id="ashtakavargaNotes" style="margin-top:20px;"></div>
    </div>
  `;
  $("resultSection")?.appendChild(section);
  return section;
}


const ashtakavargaTranslations = {
  "कुल बिन्दु": ["कुल बिंदु", "Total points", "कुलबिन्दवः"],
  "बिन्दु": ["बिंदु", "Points", "बिन्दवः"],
  "राशि": ["राशि", "Sign", "राशिः"],
  "कुल": ["कुल", "Total", "कुलम्"],
  "ग्रह": ["ग्रह", "Planet", "ग्रहः"],
  "राशि पिण्ड": ["राशि पिंड", "Sign Pinda", "राशिपिण्डः"],
  "ग्रह पिण्ड": ["ग्रह पिंड", "Planet Pinda", "ग्रहपिण्डः"],
  "शोधन पिण्ड": ["शोधन पिंड", "Shodhya Pinda", "शोध्यपिण्डः"],
  "कुल सर्वाष्टकवर्ग बिन्दु": ["कुल सर्वाष्टकवर्ग बिंदु", "Total Sarvashtakavarga points", "सर्वाष्टकवर्गस्य कुलबिन्दवः"],
  "राशिको संख्या": ["राशियों की संख्या", "Number of signs", "राशीनां संख्या"],
  "योगदान गर्ने ग्रह": ["योगदान देने वाले ग्रह", "Contributing planets", "योगदायकाः ग्रहाः"],
  "मूल सर्वाष्टकवर्ग": ["मूल सर्वाष्टकवर्ग", "Original Sarvashtakavarga", "मूलसर्वाष्टकवर्गः"],
  "मूल सर्वाष्टकवर्ग विश्लेषण": ["मूल सर्वाष्टकवर्ग विश्लेषण", "Original Sarvashtakavarga Analysis", "मूलसर्वाष्टकवर्गविश्लेषणम्"],
  "ग्रहगत मूल भिन्नाष्टकवर्ग": ["ग्रहगत मूल भिन्नाष्टकवर्ग", "Planet-wise Original Bhinnashtakavarga", "ग्रहानुसारं मूलभिन्नाष्टकवर्गः"],
  "त्रिकोण शोधन": ["त्रिकोण शोधन", "Trikona Shodhana", "त्रिकोणशोधनम्"],
  "त्रिकोण शोधनपछिको BAV": ["त्रिकोण शोधन के बाद BAV", "BAV after Trikona Shodhana", "त्रिकोणशोधनानन्तरं BAV"],
  "त्रिकोण शोधनपछिको SAV": ["त्रिकोण शोधन के बाद SAV", "SAV after Trikona Shodhana", "त्रिकोणशोधनानन्तरं SAV"],
  "एकाधिपत्य शोधनपछिको BAV": ["एकाधिपत्य शोधन के बाद BAV", "BAV after Ekadhipatya Shodhana", "एकाधिपत्यशोधनानन्तरं BAV"],
  "एकाधिपत्य शोधनपछिको SAV": ["एकाधिपत्य शोधन के बाद SAV", "SAV after Ekadhipatya Shodhana", "एकाधिपत्यशोधनानन्तरं SAV"],
  "गणना उपलब्ध": ["गणना उपलब्ध", "Calculation available", "गणना उपलब्धा"],
  "गणना सम्बन्धी जानकारी": ["गणना संबंधी जानकारी", "Calculation notes", "गणनासम्बद्धाः सूचनाः"],
  "तालिकाको जोड": ["तालिका का योग", "Table sum", "सारण्याः योगः"],
  "कुल बिन्दुसँग मिल्यो": ["कुल बिंदुओं से मेल खाता है", "Matches total points", "कुलबिन्दुभिः समानम्"],
  "कुल बिन्दुसँग मिलेन": ["कुल बिंदुओं से मेल नहीं खाता", "Does not match total points", "कुलबिन्दुभिः न समानम्"],
  "शोधन पिण्ड = राशि पिण्ड + ग्रह पिण्ड।": ["शोधन पिंड = राशि पिंड + ग्रह पिंड।", "Shodhya Pinda = Sign Pinda + Planet Pinda.", "शोध्यपिण्डः = राशिपिण्डः + ग्रहपिण्डः।"],
  "विवरण उपलब्ध छैन।": ["विवरण उपलब्ध नहीं है।", "Details are unavailable.", "विवरणं उपलब्धं नास्ति।"],
  "शोधन पिण्डको विवरण उपलब्ध छैन।": ["शोधन पिंड का विवरण उपलब्ध नहीं है।", "Shodhya Pinda details are unavailable.", "शोध्यपिण्डस्य विवरणं उपलब्धं नास्ति।"],
  "शोधन पिण्डको गणना परिणाम उपलब्ध छैन।": ["शोधन पिंड की गणना का परिणाम उपलब्ध नहीं है।", "Shodhya Pinda calculation result is unavailable.", "शोध्यपिण्डगणनाफलं उपलब्धं नास्ति।"],
  "त्रिकोण शोधनको विवरण उपलब्ध छैन।": ["त्रिकोण शोधन का विवरण उपलब्ध नहीं है।", "Trikona Shodhana details are unavailable.", "त्रिकोणशोधनस्य विवरणं उपलब्धं नास्ति।"],
  "एकाधिपत्य शोधनको विवरण उपलब्ध छैन।": ["एकाधिपत्य शोधन का विवरण उपलब्ध नहीं है।", "Ekadhipatya Shodhana details are unavailable.", "एकाधिपत्यशोधनस्य विवरणं उपलब्धं नास्ति।"],
  "अष्टकवर्ग विवरण उपलब्ध भएन।": ["अष्टकवर्ग का विवरण उपलब्ध नहीं हुआ।", "Ashtakavarga details are unavailable.", "अष्टकवर्गविवरणं उपलब्धं नाभवत्।"],
  "अष्टकवर्गको नतिजा अपूर्ण छ।": ["अष्टकवर्ग का परिणाम अधूरा है।", "Ashtakavarga result is incomplete.", "अष्टकवर्गस्य फलम् अपूर्णम् अस्ति।"],
  "बिन्दु": ["बिंदु", "Points", "बिन्दवः"]
};

const ashtakavargaPlanetNames = {
  Sun: ["सूर्य", "सूर्य", "Sun", "सूर्यः"],
  Moon: ["चन्द्र", "चंद्र", "Moon", "चन्द्रः"],
  Mars: ["मङ्गल", "मंगल", "Mars", "मङ्गलः"],
  Mercury: ["बुध", "बुध", "Mercury", "बुधः"],
  Jupiter: ["बृहस्पति", "बृहस्पति", "Jupiter", "बृहस्पतिः"],
  Venus: ["शुक्र", "शुक्र", "Venus", "शुक्रः"],
  Saturn: ["शनि", "शनि", "Saturn", "शनिः"]
};

const ashtakavargaSignNames = [
  ["मेष", "मेष", "Aries", "मेषः"],
  ["वृष", "वृषभ", "Taurus", "वृषभः"],
  ["मिथुन", "मिथुन", "Gemini", "मिथुनम्"],
  ["कर्कट", "कर्क", "Cancer", "कर्कटः"],
  ["सिंह", "सिंह", "Leo", "सिंहः"],
  ["कन्या", "कन्या", "Virgo", "कन्या"],
  ["तुला", "तुला", "Libra", "तुला"],
  ["वृश्चिक", "वृश्चिक", "Scorpio", "वृश्चिकः"],
  ["धनु", "धनु", "Sagittarius", "धनुः"],
  ["मकर", "मकर", "Capricorn", "मकरः"],
  ["कुम्भ", "कुंभ", "Aquarius", "कुम्भः"],
  ["मीन", "मीन", "Pisces", "मीनः"]
];

function avLanguage() {
  return currentKundaliLanguage();
}

function avText(text) {
  const language = avLanguage();
  const index = { ne: 0, hi: 0, en: 1, sa: 2 }[language];
  const explicit = ashtakavargaTranslations[text];

  if (explicit) {
    return language === "ne" ? text : explicit[
      language === "hi" ? 0 : language === "en" ? 1 : 2
    ];
  }
  return translateText(text, language);
}

function avNumber(value) {
  const language = avLanguage();
  const text = String(value);
  return window.JyotishLanguage?.digits
    ? window.JyotishLanguage.digits(text, language)
    : text;
}

function avPlanet(planet) {
  const language = avLanguage();
  const index = { ne: 0, hi: 1, en: 2, sa: 3 }[language] ?? 0;
  return ashtakavargaPlanetNames[planet]?.[index] || planet;
}

function avSign(index) {
  const language = avLanguage();
  const languageIndex = { ne: 0, hi: 1, en: 2, sa: 3 }[language] ?? 0;
  return ashtakavargaSignNames[index]?.[languageIndex]
    || `${avText("राशि")} ${avNumber(index + 1)}`;
}

function renderSavTable(sav, containerId, title) {
  const box = $(containerId);
  if (!box) return;

  if (!sav || !Array.isArray(sav.bindus)) {
    box.innerHTML = `<p>${escapeHTML(avText("विवरण उपलब्ध छैन।"))}</p>`;
    return;
  }

  box.innerHTML = `
    <h5 style="margin:12px 0;">${escapeHTML(avText(title))}</h5>
    <div class="panchang-grid">
      <div class="panchang-item">
        <span>${escapeHTML(avText("कुल बिन्दु"))}</span>
        <strong>${avNumber(Number(sav.total))}</strong>
      </div>
    </div>
    <div class="table-wrap">
      <table>
        <thead><tr>
          <th>${escapeHTML(avText("राशि"))}</th>
          <th>${escapeHTML(avText("बिन्दु"))}</th>
        </tr></thead>
        <tbody>
          ${sav.bindus.map((value, index) => `
            <tr>
              <td>${escapeHTML(avSign(index))}</td>
              <td><strong>${avNumber(Number(value))}</strong></td>
            </tr>
          `).join("")}
        </tbody>
      </table>
    </div>
  `;
}

function renderBavTables(bav, containerId, title) {
  const box = $(containerId);
  if (!box) return;
  box.innerHTML = "";

  if (!bav) {
    box.innerHTML = `<p>${escapeHTML(avText("विवरण उपलब्ध छैन।"))}</p>`;
    return;
  }

  const heading = document.createElement("h5");
  heading.textContent = avText(title);
  heading.style.margin = "15px 0";
  box.appendChild(heading);

  ashtakavargaPlanetOrder.forEach((planet) => {
    const item = bav[planet];
    if (!item || !Array.isArray(item.bindus)) return;

    const total = item.bindus.reduce(
      (sum, value) => sum + Number(value), 0
    );

    const section = document.createElement("div");
    section.style.marginBottom = "22px";
    section.innerHTML = `
      <h5 style="margin:12px 0;">
        ${escapeHTML(avPlanet(planet))} — ${escapeHTML(avText("कुल"))}
        ${avNumber(Number(item.total))} ${escapeHTML(avText("बिन्दु"))}
      </h5>
      <div class="table-wrap">
        <table>
          <thead><tr>
            <th>${escapeHTML(avText("राशि"))}</th>
            <th>${escapeHTML(avText("बिन्दु"))}</th>
          </tr></thead>
          <tbody>
            ${item.bindus.map((value, index) => `
              <tr>
                <td>${escapeHTML(avSign(index))}</td>
                <td>${avNumber(Number(value))}</td>
              </tr>
            `).join("")}
          </tbody>
        </table>
      </div>
      <p style="font-size:12px;margin-top:6px;">
        ${escapeHTML(avText("तालिकाको जोड"))}: ${avNumber(total)}
        ${total === Number(item.total)
          ? "✓ " + escapeHTML(avText("कुल बिन्दुसँग मिल्यो"))
          : "⚠ " + escapeHTML(avText("कुल बिन्दुसँग मिलेन"))}
      </p>
    `;
    box.appendChild(section);
  });
}

function renderSavAnalysis(sav, analysis) {
  const box = $("savAnalysis");
  if (!box) return;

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
            <span>${escapeHTML(avSign(index))}</span>
            <strong>${avNumber(Number(value))} ${escapeHTML(avText("बिन्दु"))}</strong>
            <small>${escapeHTML(item.level || "")}</small>
            <small>${escapeHTML(item.meaning || "")}</small>
          </div>
        `;
      }).join("")}
    </div>
  `;
}

function renderShodhyaPinda(data) {
  const box = $("shodhyaPindaResult");
  if (!box) return;

  if (!data || typeof data !== "object") {
    box.innerHTML = `<p>${escapeHTML(avText("शोधन पिण्डको विवरण उपलब्ध छैन।"))}</p>`;
    return;
  }

  const rows = ashtakavargaPlanetOrder.map((planet) => {
    const item = data[planet];
    if (!item) return "";

    const rashi = Number(item.rashi_pinda);
    const graha = Number(item.graha_pinda);
    const total = Number(item.shodhya_pinda);
    if (![rashi, graha, total].every(Number.isFinite)) return "";

    return `
      <tr>
        <td>${escapeHTML(avPlanet(planet))}</td>
        <td>${avNumber(rashi)}</td>
        <td>${avNumber(graha)}</td>
        <td><strong>${avNumber(total)}</strong></td>
      </tr>
    `;
  }).join("");

  if (!rows) {
    box.innerHTML = `<p>${escapeHTML(avText("शोधन पिण्डको गणना परिणाम उपलब्ध छैन।"))}</p>`;
    return;
  }

  box.innerHTML = `
    <div class="table-wrap">
      <table>
        <thead><tr>
          <th>${escapeHTML(avText("ग्रह"))}</th>
          <th>${escapeHTML(avText("राशि पिण्ड"))}</th>
          <th>${escapeHTML(avText("ग्रह पिण्ड"))}</th>
          <th>${escapeHTML(avText("शोधन पिण्ड"))}</th>
        </tr></thead>
        <tbody>${rows}</tbody>
      </table>
    </div>
    <p style="font-size:12px;margin-top:10px;">
      ${escapeHTML(avText("शोधन पिण्ड = राशि पिण्ड + ग्रह पिण्ड।"))}
    </p>
  `;
}

function displayAshtakavarga(result) {
  if (!result || result.error) {
    throw new Error(result?.error || avText("अष्टकवर्ग विवरण उपलब्ध भएन।"));
  }

  const language = avLanguage();
  const bav = result.bhinnashtakavarga;
  const sav = result.sarvashtakavarga;

  if (!bav || !sav || !Array.isArray(sav.bindus)) {
    throw new Error(avText("अष्टकवर्गको नतिजा अपूर्ण छ।"));
  }

  if ($("ashtakavargaLoading")) $("ashtakavargaLoading").hidden = true;
  if ($("ashtakavargaContent")) $("ashtakavargaContent").hidden = false;

  setHTML("savSummary", `
    <div class="panchang-grid">
      <div class="panchang-item">
        <span>${escapeHTML(avText("कुल सर्वाष्टकवर्ग बिन्दु"))}</span>
        <strong>${avNumber(Number(sav.total))}</strong>
      </div>
      <div class="panchang-item">
        <span>${escapeHTML(avText("राशिको संख्या"))}</span>
        <strong>${avNumber(12)}</strong>
      </div>
      <div class="panchang-item">
        <span>${escapeHTML(avText("योगदान गर्ने ग्रह"))}</span>
        <strong>${avNumber(7)}</strong>
      </div>
    </div>
  `);

  renderSavTable(sav, "savTable", "मूल सर्वाष्टकवर्ग");

  const localizedAnalysis =
    result.analysis_i18n?.[language] || result.analysis || {};
  renderSavAnalysis(sav, localizedAnalysis);

  renderBavTables(bav, "bavResult", "ग्रहगत मूल भिन्नाष्टकवर्ग");

  const trikona = result.trikona_shodhana;
  if (trikona) {
    setHTML("trikonaSummary", `
      <div class="panchang-item">
        <span>${escapeHTML(avText("त्रिकोण शोधन"))}</span>
        <strong>${escapeHTML(avText("गणना उपलब्ध"))}</strong>
      </div>
    `);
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
    setText("trikonaSummary", avText("त्रिकोण शोधनको विवरण उपलब्ध छैन।"));
    setHTML("trikonaBavResult", "");
    setHTML("trikonaSavResult", "");
  }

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
    setText(
      "ekadhipatyaBavResult",
      avText("एकाधिपत्य शोधनको विवरण उपलब्ध छैन।")
    );
    setHTML("ekadhipatyaSavResult", "");
  }

  renderShodhyaPinda(result.shodhya_pinda);

  const notes = result.notes_i18n?.[language]
    || result.notes
    || [];

  setHTML("ashtakavargaNotes", `
    <h5>${escapeHTML(avText("गणना सम्बन्धी जानकारी"))}</h5>
    <ul style="padding-left:20px;">
      ${notes.map((note) => `<li>${escapeHTML(note)}</li>`).join("")}
    </ul>
  `);
}

async function loadAndDisplayAshtakavarga(payload) {
  createAshtakavargaSection();
  const loading = $("ashtakavargaLoading");
  const content = $("ashtakavargaContent");
  if (loading) {
    loading.hidden = false;
    loading.className = "status-message info";
    loading.textContent = "अष्टकवर्ग गणना हुँदैछ...";
  }
  if (content) content.hidden = true;

  try {
    const response = await fetch(`${API_BASE}/api/strength`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    });
    const result = await response.json();
    if (!response.ok || !result.success) {
      throw new Error(result.detail || result.error || "अष्टकवर्ग गणना असफल भयो।");
    }
    ashtakavargaData = result.ashtakavarga || result;
    displayAshtakavarga(ashtakavargaData);
  } catch (error) {
    console.error("Ashtakavarga error:", error);
    if (loading) {
      loading.hidden = false;
      loading.className = "status-message error";
      loading.textContent = `अष्टकवर्ग गणना गर्न समस्या भयो: ${error.message}`;
    }
    if (content) content.hidden = true;
  }
}

/* ----------------------- UNIFIED LANGUAGE ENGINE ----------------------- */

const languageDictionary = {
  "नेपाली पात्रो": ["नेपाली पंचांग", "Nepali Calendar", "नेपाली पञ्चाङ्गम्"],
  "ज्योतिष / जन्मकुण्डली": ["ज्योतिष / जन्मकुंडली", "Astrology / Birth Chart", "ज्योतिषम् / जन्मकुण्डली"],
  "जन्मकुण्डली निर्माण": ["जन्मकुंडली निर्माण", "Birth Chart Generation", "जन्मकुण्डली निर्माणम्"],
  "जन्म विवरण": ["जन्म विवरण", "Birth Details", "जन्मविवरणम्"],
  "जन्म विवरण राखेर वैदिक ज्योतिषीय गणना गर्नुहोस्।": ["जन्म विवरण भरकर वैदिक ज्योतिषीय गणना करें।", "Enter your birth details for Vedic astrology calculations.", "जन्मविवरणं दत्त्वा वैदिकज्योतिषगणनां कुर्वन्तु।"],
  "सही जन्म मिति, समय र स्थान राख्नुहोस्।": ["सही जन्म तिथि, समय और स्थान दर्ज करें।", "Enter your correct birth date, time and place.", "सम्यक् जन्मतिथिं समयं स्थानं च लिखन्तु।"],
  "जन्म मिति": ["जन्म तिथि", "Date of Birth", "जन्मतिथिः"],
  "जन्ममिति": ["जन्मतिथि", "Birth Date", "जन्मतिथिः"],
  "जन्म समय": ["जन्म समय", "Time of Birth", "जन्मसमयः"],
  "जन्मस्थान": ["जन्मस्थान", "Birth Place", "जन्मस्थानम्"],
  "जन्मस्थान खोज्नुहोस्": ["जन्म स्थान खोजें", "Search Birth Place", "जन्मस्थानम् अन्विष्यताम्"],
  "जन्मकुण्डली गणना गर्नुहोस्": ["जन्मकुंडली की गणना करें", "Calculate Birth Chart", "जन्मकुण्डलीं गणयन्तु"],
  "तपाईंको जन्मकुण्डली": ["आपकी जन्मकुंडली", "Your Birth Chart", "भवतः जन्मकुण्डली"],
  "लग्न": ["लग्न", "Ascendant", "लग्नम्"],
  "चन्द्र राशि": ["चंद्र राशि", "Moon Sign", "चन्द्रराशिः"],
  "नक्षत्र": ["नक्षत्र", "Nakshatra", "नक्षत्रम्"],
  "चरण": ["चरण", "Pada", "पादः"],
  "ग्रहस्थिति": ["ग्रह स्थिति", "Planetary Positions", "ग्रहस्थितिः"],
  "ग्रह स्थिति": ["ग्रह स्थिति", "Planetary Positions", "ग्रहस्थितिः"],
  "ग्रह": ["ग्रह", "Planet", "ग्रहः"],
  "राशि": ["राशि", "Zodiac Sign", "राशिः"],
  "अंश": ["अंश", "Degree", "अंशः"],
  "भाव": ["भाव", "House", "भावः"],
  "स्थिति": ["स्थिति", "Status", "स्थितिः"],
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
  "पञ्चाङ्ग": ["पंचांग", "Panchanga", "पञ्चाङ्गम्"],
  "तिथि": ["तिथि", "Tithi", "तिथिः"],
  "पक्ष": ["पक्ष", "Paksha", "पक्षः"],
  "योग": ["योग", "Yoga", "योगः"],
  "करण": ["करण", "Karana", "करणम्"],
  "वर्ग कुण्डली": ["वर्ग कुंडली", "Divisional Chart", "वर्गकुण्डली"],
  "यो कुण्डली उपलब्ध छैन।": ["यह कुंडली उपलब्ध नहीं है।", "This chart is not available.", "एषा कुण्डली उपलब्धा नास्ति।"],
  "ग्रह दृष्टि": ["ग्रह दृष्टि", "Planetary Aspects", "ग्रहदृष्टिः"],
  "गणना प्रणाली:": ["गणना प्रणाली:", "Calculation System:", "गणनापद्धतिः:"],
  "अयनांश:": ["अयनांश:", "Ayanamsa:", "अयनांशः:"],
  "अयनांश मान:": ["अयनांश मान:", "Ayanamsa Value:", "अयनांशमानम्:"],
  "सूर्य": ["सूर्य", "Sun", "सूर्यः"],
  "चन्द्र": ["चंद्र", "Moon", "चन्द्रः"],
  "मंगल": ["मंगल", "Mars", "मङ्गलः"],
  "बुध": ["बुध", "Mercury", "बुधः"],
  "बृहस्पति": ["बृहस्पति", "Jupiter", "बृहस्पतिः"],
  "शुक्र": ["शुक्र", "Venus", "शुक्रः"],
  "शनि": ["शनि", "Saturn", "शनिः"],
  "राहु": ["राहु", "Rahu", "राहुः"],
  "केतु": ["केतु", "Ketu", "केतुः"],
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
  "वक्री": ["वक्री", "Retrograde", "वक्री"],
  "अस्त": ["अस्त", "Combust", "अस्त"],
  "सामान्य": ["सामान्य", "Normal", "सामान्यम्"],
  "उच्च": ["उच्च", "Exalted", "उच्चः"],
  "नीच": ["नीच", "Debilitated", "नीचः"],
  "स्वगृही": ["स्वगृही", "Own Sign", "स्वक्षेत्री"],
  "विम्शोत्तरी दशा": ["विंशोत्तरी दशा", "Vimshottari Dasha", "विंशोत्तरीदशा"],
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
  "बाँकी वर्ष": ["शेष वर्ष", "Remaining Years", "अवशिष्टवर्षाणि"],
  "बाँकी दिन": ["शेष दिन", "Remaining Days", "अवशिष्टदिनानि"],
  "बितिसकेको वर्ष": ["बीत चुके वर्ष", "Elapsed Years", "व्यतीतवर्षाणि"],
  "अष्टकवर्ग विश्लेषण": ["अष्टकवर्ग विश्लेषण", "Ashtakavarga Analysis", "अष्टकवर्गविश्लेषणम्"],
  "मूल सर्वाष्टकवर्ग": ["मूल सर्वाष्टकवर्ग", "Original Sarvashtakavarga", "मूलसर्वाष्टकवर्गः"],
  "भिन्नाष्टकवर्ग": ["भिन्नाष्टकवर्ग", "Bhinnashtakavarga", "भिन्नाष्टकवर्गः"],
  "त्रिकोण शोधन": ["त्रिकोण शोधन", "Trikona Shodhana", "त्रिकोणशोधनम्"],
  "एकाधिपत्य शोधन": ["एकाधिपत्य शोधन", "Ekadhipatya Shodhana", "एकाधिपत्यशोधनम्"],
  "कुल बिन्दु": ["कुल बिंदु", "Total Points", "कुलबिन्दवः"],
  "राशिको संख्या": ["राशियों की संख्या", "Number of Signs", "राशिसङ्ख्या"],
  "योगदान गर्ने ग्रह": ["योगदान देने वाले ग्रह", "Contributing Planets", "योगदानकर्तारः ग्रहाः"],
  "गणना सम्बन्धी जानकारी": ["गणना संबंधी जानकारी", "Calculation Notes", "गणनासम्बद्धविवरणम्"],
  "चयन गरिएको स्थानको निर्देशांक अमान्य छ।": ["चुने गए स्थान के निर्देशांक अमान्य हैं।", "The selected location has invalid coordinates.", "चयनितस्थानस्य निर्देशाङ्काः अमान्याः सन्ति।"],
  "नेपालको स्थानीय तह र निर्देशांक चयन भयो।": ["नेपाल का स्थानीय तह और निर्देशांक चुने गए।", "Nepal local level and coordinates selected.", "नेपालस्य स्थानीयप्रशासनिकक्षेत्रस्य निर्देशाङ्काश्च चयनिताः।"],
  "जन्ममिति र जन्मसमय भर्नुहोस्।": ["जन्मतिथि और जन्मसमय भरें।", "Enter the birth date and birth time.", "जन्मतिथिं जन्मसमयं च प्रविशतु।"],
  "जन्मस्थान लेखेपछि आएको सूचीबाट स्थान छान्नुहोस्।": ["जन्मस्थान लिखने के बाद दिखाई गई सूची से स्थान चुनें।", "Select a location from the list shown after entering the birthplace.", "जन्मस्थानं लिखित्वा प्रदर्शितायाः सूच्याः स्थानं चिनुत।"],
  "जन्मकुण्डली सफल भयो। दशा र अष्टकवर्ग गणना हुँदैछ।": ["जन्मकुंडली तैयार हुई। दशा और अष्टकवर्ग की गणना हो रही है।", "Birth chart completed. Calculating dashas and Ashtakavarga.", "जन्मकुण्डली सिद्धा। दशा अष्टकवर्गगणना च प्रचलति।"],
  "जन्मकुण्डली गणना सफल भयो।": ["जन्मकुंडली की गणना सफल रही।", "Birth chart calculated successfully.", "जन्मकुण्डलीगणना सफला अभवत्।"],
  "कुण्डली गणना गर्न सकिएन: ": ["कुंडली की गणना नहीं हो सकी: ", "Could not calculate the birth chart: ", "कुण्डलीगणना कर्तुं न शक्यते: "],
  "स्थान खोज्दै...": ["स्थान खोजा जा रहा है...", "Searching location...", "स्थानम् अन्विष्यते..."],
  "स्थान भेटिएन। अर्को नाम प्रयास गर्नुहोस्।": ["स्थान नहीं मिला। दूसरा नाम आज़माएँ।", "Location not found. Try another name.", "स्थानं न प्राप्तम्। अन्यं नाम प्रयतन्ताम्।"],
  "कृपया सूचीबाट आफ्नो जन्मस्थान छान्नुहोस्।": ["कृपया सूची से अपना जन्मस्थान चुनें।", "Please select your birthplace from the list.", "कृपया सूचीतः जन्मस्थानं चिनुत।"],
  "जन्मकुण्डली गणना भइरहेको छ। कृपया पर्खनुहोस्।": ["जन्मकुंडली की गणना हो रही है। कृपया प्रतीक्षा करें।", "Your birth chart is being calculated. Please wait.", "जन्मकुण्डलीगणना प्रचलति। कृपया प्रतीक्षध्वम्।"],
  "भावको विषय": ["भाव का विषय", "House Topics", "भावविषयः"],
  "भावेशको स्थिति": ["भावेश की स्थिति", "House Lord Status", "भावेशस्थितिः"],
  "भावस्थित ग्रह": ["भाव में स्थित ग्रह", "Planets in House", "भावस्थग्रहाः"],
  "भावमाथिका दृष्टि": ["भाव पर दृष्टियाँ", "Aspects on House", "भावे दृष्टयः"],
  "भावभित्रका युति": ["भाव के भीतर युति", "Conjunctions in House", "भावे युतयः"],
  "प्राकृतिक कारक": ["प्राकृतिक कारक", "Natural Significators", "नैसर्गिककारकाः"],
  "सम्बन्धित वर्ग": ["संबंधित वर्ग", "Related Divisional Charts", "सम्बद्धवर्गाः"],
  "परम्परागत सन्दर्भ": ["पारंपरिक संदर्भ", "Traditional Context", "पारम्परिकसन्दर्भः"],
  "सीमा": ["सीमा", "Limitations", "सीमा"],
  "भावेशको स्थिति उपलब्ध छैन।": ["भावेश की स्थिति उपलब्ध नहीं है।", "House lord status is unavailable.", "भावेशस्य स्थितिः उपलब्धा नास्ति।"],
  "राशि अज्ञात": ["राशि अज्ञात", "Unknown Sign", "अज्ञातराशिः"],
  "ग्रहविहीन": ["ग्रह रहित", "Unoccupied", "ग्रहरहितः"],
  "ग्रहस्थित": ["ग्रह स्थित", "Planets placed", "ग्रहस्थिताः"],
  "यस भावमा ग्रह छैनन्; यसको अर्थ भाव निष्फल भन्ने होइन।": ["इस भाव में ग्रह नहीं हैं; इसका अर्थ यह नहीं कि भाव निष्फल है।", "No planets occupy this house; this does not mean the house is ineffective.", "अस्मिन् भावे ग्रहाः न सन्ति; इत्यनेन भावः निष्फलः इति नार्थः।"],
  "दिइएको पराशरी दृष्टि नियमअनुसार दृष्टि भेटिएन।": ["दिए गए पाराशरी दृष्टि नियम के अनुसार कोई दृष्टि नहीं मिली।", "No aspect was found under the specified Parashari aspect rules.", "निर्दिष्टपराशरीदृष्टिनियमानुसारं दृष्टिः न प्राप्ता।"],
  "यस भावका ग्रहहरूबीच सूचीबद्ध युति छैन।": ["इस भाव के ग्रहों के बीच कोई सूचीबद्ध युति नहीं है।", "No listed conjunction exists between planets in this house.", "अस्मिन् भावे ग्रहाणां मध्ये सूचीबद्धा युतिः नास्ति।"],
  "पराशरी ग्रह दृष्टि": ["पाराशरी ग्रह दृष्टि", "Parashari Planetary Aspects", "पराशरीग्रहदृष्टिः"],
  "पराशरी दृष्टिको गणना विवरण उपलब्ध छैन।": ["पाराशरी दृष्टि की गणना का विवरण उपलब्ध नहीं है।", "Parashari aspect calculation details are unavailable.", "पराशरीदृष्टिगणनाविवरणं उपलब्धं नास्ति।"],
  "ग्रह दृष्टिको विवरण देखाउन पर्याप्त ग्रह-स्थिति उपलब्ध भएन।": ["ग्रह दृष्टि का विवरण दिखाने के लिए पर्याप्त ग्रह स्थिति उपलब्ध नहीं है।", "Insufficient planetary positions to display aspect details.", "ग्रहदृष्टिविवरणप्रदर्शनाय पर्याप्ता ग्रहस्थितिः उपलब्धा नास्ति।"],
  "ग्रह युति तथा अंश दूरी": ["ग्रह युति और अंश दूरी", "Planetary Conjunctions and Angular Separation", "ग्रहयुतिः अंशान्तरं च"],
  "ग्रह युति गणनाको विवरण उपलब्ध छैन।": ["ग्रह युति गणना का विवरण उपलब्ध नहीं है।", "Planetary conjunction calculation details are unavailable.", "ग्रहयुतिगणनाविवरणं उपलब्धं नास्ति।"],
  "निर्धारित प्रदर्शन सीमाभित्र कुनै ग्रह युति भेटिएन।": ["निर्धारित प्रदर्शन सीमा में कोई ग्रह युति नहीं मिली।", "No planetary conjunction was found within the specified display threshold.", "निर्धारितप्रदर्शनसीमायां ग्रहयुतिः न प्राप्ता।"],
  "योग तथा दोष विश्लेषण": ["योग और दोष विश्लेषण", "Yoga and Dosha Analysis", "योगदोषविश्लेषणम्"],
  "योग–दोषको विवरण उपलब्ध छैन।": ["योग-दोष का विवरण उपलब्ध नहीं है।", "Yoga and Dosha details are unavailable.", "योगदोषविवरणं उपलब्धं नास्ति।"],
  "मांगलिक दोष": ["मांगलिक दोष", "Manglik Dosha", "माङ्गलिकदोषः"],
  "गजकेसरी योग": ["गजकेसरी योग", "Gajakesari Yoga", "गजकेसरीयोगः"],
  "कालसर्प दोष": ["कालसर्प दोष", "Kaal Sarp Dosha", "कालसर्पदोषः"],
  "पितृ दोष": ["पितृ दोष", "Pitru Dosha", "पितृदोषः"],
  "उपस्थित छैन": ["उपस्थित नहीं है", "Not Present", "उपस्थितः नास्ति"],
  "उपस्थित": ["उपस्थित", "Present", "उपस्थितः"],
  "विम्शोत्तरी दशा गणना हुँदैछ...": ["विंशोत्तरी दशा की गणना हो रही है...", "Calculating Vimshottari Dasha...", "विंशोत्तरीदशागणना प्रचलति..."],
  "दशा गणना असफल भयो।": ["दशा गणना विफल हुई।", "Dasha calculation failed.", "दशागणना विफला अभवत्।"],
  "दशा गणना गर्न समस्या भयो: ": ["दशा गणना में समस्या हुई: ", "Error calculating Dasha: ", "दशागणनायां समस्या जाता: "],
  "अष्टकवर्ग गणना हुँदैछ...": ["अष्टकवर्ग की गणना हो रही है...", "Calculating Ashtakavarga...", "अष्टकवर्गगणना प्रचलति..."],
  "अष्टकवर्ग गणना असफल भयो।": ["अष्टकवर्ग गणना विफल हुई।", "Ashtakavarga calculation failed.", "अष्टकवर्गगणना विफला अभवत्।"],
  "अष्टकवर्ग विवरण उपलब्ध भएन।": ["अष्टकवर्ग का विवरण उपलब्ध नहीं हुआ।", "Ashtakavarga details are unavailable.", "अष्टकवर्गविवरणं उपलब्धं नाभवत्।"],
  "अष्टकवर्गको नतिजा अपूर्ण छ।": ["अष्टकवर्ग का परिणाम अधूरा है।", "Ashtakavarga result is incomplete.", "अष्टकवर्गफलम् अपूर्णम् अस्ति।"],
  "विवरण उपलब्ध छैन।": ["विवरण उपलब्ध नहीं है।", "Details are unavailable.", "विवरणम् उपलब्धं नास्ति।"],
  "कुल सर्वाष्टकवर्ग बिन्दु": ["कुल सर्वाष्टकवर्ग बिंदु", "Total Sarvashtakavarga Points", "सर्वाष्टकवर्गस्य कुलबिन्दवः"],
  "ग्रहगत मूल भिन्नाष्टकवर्ग": ["ग्रहगत मूल भिन्नाष्टकवर्ग", "Planet-wise Original Bhinnashtakavarga", "ग्रहानुसारं मूलभिन्नाष्टकवर्गः"],
  "गणना उपलब्ध": ["गणना उपलब्ध है", "Calculation Available", "गणना उपलब्धा"],
  "त्रिकोण शोधनको विवरण उपलब्ध छैन।": ["त्रिकोण शोधन का विवरण उपलब्ध नहीं है।", "Trikona Shodhana details are unavailable.", "त्रिकोणशोधनविवरणं उपलब्धं नास्ति।"],
  "एकाधिपत्य शोधनको विवरण उपलब्ध छैन।": ["एकाधिपत्य शोधन का विवरण उपलब्ध नहीं है।", "Ekadhipatya Shodhana details are unavailable.", "एकाधिपत्यशोधनविवरणं उपलब्धं नास्ति।"],
  "शोधन पिण्डको विवरण उपलब्ध छैन।": ["शोधन पिण्ड का विवरण उपलब्ध नहीं है।", "Shodhya Pinda details are unavailable.", "शोध्यपिण्डविवरणं उपलब्धं नास्ति।"],
  "शोधन पिण्डको गणना परिणाम उपलब्ध छैन।": ["शोधन पिण्ड की गणना का परिणाम उपलब्ध नहीं है।", "Shodhya Pinda calculation result is unavailable.", "शोध्यपिण्डगणनाफलं उपलब्धं नास्ति।"],
  "राशि पिण्ड": ["राशि पिंड", "Rashi Pinda", "राशिपिण्डः"],
  "ग्रह पिण्ड": ["ग्रह पिंड", "Graha Pinda", "ग्रहपिण्डः"],
  "शोधन पिण्ड": ["शोधन पिंड", "Shodhya Pinda", "शोध्यपिण्डः"],
};

const originalTextNodes = new WeakMap();
const originalKundaliTitle = document.title;
// Kundali शब्दकोश साझा भाषा engine मा दर्ता।
window.JyotishLanguage?.registerDictionary("kundali", languageDictionary);

const originalAttributes = new WeakMap();
const supportedLanguages = ["ne", "hi", "en", "sa"];

function currentKundaliLanguage() {
  return window.JyotishLanguage?.get?.()
    || $("kundaliLanguage")?.value
    || "ne";
}

function translateText(source, language) {
  let translated = String(source);

  if (window.JyotishLanguage?.translate) {
    translated = window.JyotishLanguage.translate(translated, language);
  } else {
    const index = { hi: 0, en: 1, sa: 2 }[language];
    if (index !== undefined) {
      const entries = Object.entries(languageDictionary)
        .sort((a, b) => b[0].length - a[0].length);
      entries.forEach(([original, translations]) => {
        translated = translated.split(original).join(translations[index]);
      });
    }
  }

  // दृश्य पाठ र विशेषताहरूका अङ्क पनि चयन गरिएको भाषासँग मिलाउने।
  return window.JyotishLanguage?.digits
    ? window.JyotishLanguage.digits(translated, language)
    : translated;
}

function translateSubtree(root, language) {
  if (!root) return;

  const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
  const nodes = [];
  while (walker.nextNode()) nodes.push(walker.currentNode);

  nodes.forEach((node) => {
    // Preserve canonical location selectors and language selectors; translate other dropdown options.
    if (node.parentElement?.closest(
      '#locationResults, #selectedLocation, #nepalProvince, #nepalDistrict, #nepalLocalLevel, #kundaliLanguage, #calendarLanguage, [data-no-translate]'
    )) return;
    if (!originalTextNodes.has(node)) {
      originalTextNodes.set(node, node.nodeValue);
    }
    node.nodeValue = translateText(originalTextNodes.get(node), language);
  });

  const elements = [];
  if (root.nodeType === Node.ELEMENT_NODE) elements.push(root);
  if (root.querySelectorAll) elements.push(...root.querySelectorAll("*"));

  elements.forEach((element) => {
    if (element.closest(
      '#locationResults, #selectedLocation, [data-no-translate]'
    ) || element.tagName === "OPTION") return;
    ["placeholder", "title", "aria-label"].forEach((attribute) => {
      if (!element.hasAttribute(attribute)) return;
      let saved = originalAttributes.get(element);
      if (!saved) {
        saved = {};
        originalAttributes.set(element, saved);
      }
      if (!(attribute in saved)) {
        saved[attribute] = element.getAttribute(attribute);
      }
      element.setAttribute(attribute, translateText(saved[attribute], language));
    });
  });
}

function applyKundaliLanguage() {
  const selector = $("kundaliLanguage");
  if (!selector) return;
  const language = supportedLanguages.includes(selector.value) ? selector.value : "ne";

  document.documentElement.lang = language;
  document.documentElement.dataset.kundaliLanguage = language;
  document.title = translateText(originalKundaliTitle, language);
  const birthDateInput = $("birthDate");
  if (birthDateInput && window.JyotishLanguage?.digits) {
    birthDateInput.value = window.JyotishLanguage.digits(birthDateInput.value, language);
  }
  localStorage.setItem("nepaliJyotish_kundali_language", language);
  translateSubtree(document.body, language);

  // Navigation labels are mapped by URL, not by link order.
  const menuTranslations = {
    ne: {
      "/": "नेपाली पात्रो",
      "/jyotish": "ज्योतिष / जन्मकुण्डली",
      "/matching": "विवाह मिलान",
      "/api/calendar/panchanga/page": "दैनिक पञ्चाङ्ग"
    },
    hi: {
      "/": "नेपाली पंचांग",
      "/jyotish": "ज्योतिष / जन्मकुंडली",
      "/matching": "विवाह मिलान",
      "/api/calendar/panchanga/page": "दैनिक पंचांग"
    },
    en: {
      "/": "Nepali Calendar",
      "/jyotish": "Astrology / Birth Chart",
      "/matching": "Marriage Matching",
      "/api/calendar/panchanga/page": "Daily Panchanga"
    },
    sa: {
      "/": "नेपाली पञ्चाङ्गम्",
      "/jyotish": "ज्योतिषम् / जन्मकुण्डली",
      "/matching": "विवाहमेलनम्",
      "/api/calendar/panchanga/page": "दैनिक पञ्चाङ्गम्"
    }
  };
  document.querySelectorAll(".page-navigation a, .main-navigation a").forEach((item) => {
    const path = new URL(item.href, window.location.origin).pathname;
    const label = menuTranslations[language]?.[path];
    if (label) item.textContent = label;
  });
}

function initializeLanguages() {
  const calendarSelector = $("calendarLanguage");
  const kundaliSelector = $("kundaliLanguage");
  const language = window.JyotishLanguage?.get() || "ne";

  [calendarSelector, kundaliSelector].forEach((selector) => {
    if (!selector) return;

    selector.value = language;
    selector.addEventListener("change", () => {
      if (window.JyotishLanguage) {
        window.JyotishLanguage.set(selector.value);
      }
    });
  });

  if (kundaliSelector) {
    applyKundaliLanguage();

    document.addEventListener("jyotishLanguageChanged", (event) => {
      if (event.detail?.language) {
        applyKundaliLanguage();
        renderSelectedLocation();
        refreshLocationMessages();
      }
    });
  }
}

let languageObserver = null;
function initializeLanguageObserver() {
  if (languageObserver || !$("kundaliLanguage")) return;
  languageObserver = new MutationObserver((records) => {
    const language = currentKundaliLanguage();
    if (language === "ne") return;
    records.forEach((record) => {
      record.addedNodes.forEach((node) => {
        if (node.nodeType === Node.ELEMENT_NODE) {
          translateSubtree(node, language);
        } else if (node.nodeType === Node.TEXT_NODE) {
          if (!originalTextNodes.has(node)) originalTextNodes.set(node, node.nodeValue);
          node.nodeValue = translateText(originalTextNodes.get(node), language);
        }
      });
    });
  });
  languageObserver.observe(document.body, { childList: true, subtree: true });
}
/* ----------------------- MARRIAGE MATCHING DISPLAY ----------------------- */

function displayMarriageMatching(data) {
  const box = $("matchingResult");
  if (!box) {
    console.error("matchingResult element not found.");
    return;
  }

  if (!data || typeof data !== "object") {
    box.textContent = "विवाह मिलानको नतिजा उपलब्ध छैन।";
    return;
  }

  const details = data.details || {};

  const names = {
    varna: "वर्ण",
    vashya: "वश्य",
    tara: "तारा",
    yoni: "योनि",
    graha_maitri: "ग्रह मैत्री",
    gana: "गण",
    bhakoot: "भकूट",
    nadi: "नाडी"
  };

  let rows = "";
  let calculatedTotal = 0;

  Object.entries(names).forEach(([key, label]) => {
    const item = details[key];

    if (!item) return;

    const score = Number(
      typeof item === "object" ? item.score : item
    );

    const maxScore = Number(
      typeof item === "object"
        ? item.max_score
        : ({
            varna: 1,
            vashya: 2,
            tara: 3,
            yoni: 4,
            graha_maitri: 5,
            gana: 6,
            bhakoot: 7,
            nadi: 8
          })[key]
    );

    if (!Number.isFinite(score) || !Number.isFinite(maxScore)) {
      return;
    }

    calculatedTotal += score;

    rows += `
      <tr>
        <td>${escapeHTML(label)}</td>
        <td>${score}</td>
        <td>${maxScore}</td>
      </tr>
    `;
  });

  const total = Number.isFinite(Number(data.total_score))
    ? Number(data.total_score)
    : calculatedTotal;

  const suggestion = data.suggestion || "मिलान विवरण उपलब्ध छैन।";

  box.innerHTML = `
    <div class="matching-summary">
      <h3>विवाह गुण मिलान</h3>

      <div class="panchang-item">
        <span>कुल गुण</span>
        <strong>${total} / 36</strong>
      </div>

      <h4>${escapeHTML(suggestion)}</h4>
    </div>

    <div class="table-wrap">
      <table>
        <thead>
          <tr>
            <th>कूट</th>
            <th>प्राप्त गुण</th>
            <th>पूर्णाङ्क</th>
          </tr>
        </thead>

        <tbody>
          ${rows}
        </tbody>

        <tfoot>
          <tr>
            <th>जम्मा</th>
            <th>${calculatedTotal}</th>
            <th>36</th>
          </tr>
        </tfoot>
      </table>
    </div>

    ${
      Array.isArray(data.notes)
        ? `<ul>${data.notes.map(note =>
            `<li>${escapeHTML(note)}</li>`
          ).join("")}</ul>`
        : ""
    }
  `;
   }

/* ----------------------- INITIALIZATION ----------------------- */

function initializeNepaliJyotish() {
  initializeLocationSearch();
  initializeBirthForm();
  initializeLanguages();
  initializeLanguageObserver();

  // Re-render cached API results after a language change; do not recalculate.
  document.addEventListener("jyotishLanguageChanged", () => {
    if (dashaData) {
      try { displayDasha(dashaData); }
      catch (error) { console.warn("Dasha language refresh failed:", error); }
    }
    if (ashtakavargaData) {
      try { displayAshtakavarga(ashtakavargaData); }
      catch (error) { console.warn("Ashtakavarga language refresh failed:", error); }
    }
  });
}

if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", initializeNepaliJyotish, { once: true });
} else {
  initializeNepaliJyotish();
}
