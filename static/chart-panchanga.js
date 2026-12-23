(() => {
  "use strict";

  const resultSection = document.getElementById("resultSection");
  const output = document.getElementById("birthDailyPanchanga");
  if (!resultSection || !output) return;

  let lastBirthKey = "";
  let lastData = null;
  let loading = false;

  const lang = () => window.JyotishLanguage?.get() || "ne";
  const tr = value => window.JyotishLanguage?.translate(value, lang()) || value;
  const digits = value => window.JyotishLanguage?.digits
    ? window.JyotishLanguage.digits(value, lang())
    : String(value ?? "");

  let transientState = "";
  let transientError = "";

  function formatTime(value, timezoneName) {
    if (!value) return "—";
    const instant = new Date(value);
    if (Number.isNaN(instant.getTime())) return value;

    try {
      return new Intl.DateTimeFormat(
        window.JyotishLanguage?.locale() || "ne-NP",
        {
          timeZone: timezoneName || undefined,
          hour: "2-digit",
          minute: "2-digit",
          second: "2-digit",
          hourCycle: "h23"
        }
      ).format(instant);
    } catch (_) {
      return "—";
    }
  }

  function addLine(parent, label, value) {
    const row = document.createElement("div");
    row.className = "panchanga-detail-row";

    const title = document.createElement("strong");
    title.textContent = digits(tr(label));

    const content = document.createElement("span");
    content.textContent = digits(value ?? "—");

    row.append(title, content);
    parent.appendChild(row);
  }

  function render(data) {
    if (!data) return;

    const birth = window.chartData?.birth || {};
    const timezone = birth.timezone || "";

    const grid = document.createElement("div");
    grid.className = "birth-panchanga-grid";

    addLine(grid, "वार", tr(data.weekday));
    addLine(grid, "सूर्योदय", formatTime(data.sunrise, timezone));
    addLine(grid, "सूर्यास्त", formatTime(data.sunset, timezone));

    addLine(
      grid,
      "तिथि",
      `${tr(data.tithi.name)} · ${tr(data.tithi.paksha)}`
    );

    addLine(
      grid,
      "नक्षत्र",
      `${tr(data.nakshatra.name)} · ${tr("पाद")} ${data.nakshatra.pada}`
    );

    addLine(grid, "योग", tr(data.yoga.name));
    addLine(grid, "करण", tr(data.karana.name));

    output.replaceChildren(grid);
  }

  async function loadBirthPanchanga() {
    if (typeof chartData === "undefined" || !chartData?.birth || loading) return;

    const birth = chartData.birth;
    const key =
      `${birth.bs_date}|${birth.latitude}|${birth.longitude}|${birth.timezone}`;

    if (key === lastBirthKey && lastData) {
      render(lastData);
      return;
    }

    loading = true;
    lastBirthKey = key;
    lastData = null;
    transientState = "loading";
    transientError = "";
    output.textContent = digits(tr("जन्मदिनको सूर्योदय पञ्चाङ्ग निकालिँदैछ..."));

    try {
      const query = new URLSearchParams({
        bs_date: String(birth.bs_date).replace(/[०-९]/g,
          d => String("०१२३४५६७८९".indexOf(d))),
        lat: birth.latitude,
        lon: birth.longitude,
        timezone: birth.timezone || ""
      });

      const response = await fetch(`/api/calendar/panchanga?${query}`);
      const payload = await response.json();

      if (!response.ok || !payload.success || !payload.panchanga) {
        throw new Error(payload.error || "पञ्चाङ्ग उपलब्ध भएन।");
      }

      lastData = payload.panchanga;
      transientState = "ready";
      transientError = "";
      render(lastData);
    } catch (error) {
      transientState = "error";
      transientError = String(error.message || "");
      output.textContent = digits(
        `${tr("सूर्योदय पञ्चाङ्ग निकाल्न सकिएन")}: ${tr(transientError)}`
      );
      lastBirthKey = "";
      lastData = null;
    } finally {
      loading = false;
    }
  }

  const observer = new MutationObserver(() => {
    if (!resultSection.hidden) loadBirthPanchanga();
  });

  observer.observe(resultSection, {
    attributes: true,
    attributeFilter: ["hidden"]
  });

  document.addEventListener("jyotishLanguageChanged", () => {
    if (lastData) {
      render(lastData);
    } else if (transientState === "loading") {
      output.textContent = digits(tr("जन्मदिनको सूर्योदय पञ्चाङ्ग निकालिँदैछ..."));
    } else if (transientState === "error") {
      output.textContent = digits(
        `${tr("सूर्योदय पञ्चाङ्ग निकाल्न सकिएन")}: ${tr(transientError)}`
      );
    }
  });

  if (!resultSection.hidden) loadBirthPanchanga();
})();
