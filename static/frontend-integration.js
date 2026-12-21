(() => {
  "use strict";

  const planetHeaders = [
    "ग्रह", "राशि", "अंश", "नक्षत्र", "पाद", "भाव", "स्थिति"
  ];

  const houseHeaders = [
    "भाव", "राशि", "भाव आरम्भ अंश"
  ];

  const headerTranslations = {
    "ग्रह": ["ग्रह", "Planet", "ग्रहः"],
    "राशि": ["राशि", "Sign", "राशिः"],
    "अंश": ["अंश", "Degree", "अंशः"],
    "नक्षत्र": ["नक्षत्र", "Nakshatra", "नक्षत्रम्"],
    "पाद": ["चरण", "Pada", "पादः"],
    "भाव": ["भाव", "House", "भावः"],
    "स्थिति": ["स्थिति", "Status", "स्थितिः"],
    "भाव आरम्भ अंश": [
      "भाव आरंभ अंश",
      "House Cusp Degree",
      "भावारम्भांशः"
    ]
  };

  function translateHeader(value) {
    const language = window.JyotishLanguage?.get() || "ne";
    const index = { hi: 0, en: 1, sa: 2 }[language];
    return index === undefined
      ? value
      : (headerTranslations[value]?.[index] || value);
  }

  function setHeaders(tableBodyId, labels) {
    const body = document.getElementById(tableBodyId);
    const table = body?.closest("table");
    const row = table?.querySelector("thead tr");
    if (!row) return;

    row.replaceChildren();

    labels.forEach(label => {
      const cell = document.createElement("th");
      cell.textContent = translateHeader(label);
      row.appendChild(cell);
    });
  }

  function refreshHeaders() {
    setHeaders("planetTable", planetHeaders);
    setHeaders("houseTable", houseHeaders);
  }

  window.formatDashaDate = function formatDashaDate(value) {
    if (!value) return "—";

    const text = String(value);
    const match = text.match(/^(.*?)(Z|[+-]\d{2}:\d{2})$/);

    if (!match) return text.replace("T", " ").slice(0, 19);

    const localWallTime = match[1].replace("T", " ").slice(0, 19);
    const offset = match[2] === "Z" ? "UTC" : `UTC${match[2]}`;

    return `${localWallTime} (${offset})`;
  };

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", refreshHeaders, { once: true });
  } else {
    refreshHeaders();
  }

  document.addEventListener("jyotishLanguageChanged", refreshHeaders);
})();
