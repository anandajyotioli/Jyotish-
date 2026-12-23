(() => {
  "use strict";

  const form = document.getElementById("dailyPanchangaForm");
  if (!form) return;

  const result = document.getElementById("panchangaResult");
  const status = document.getElementById("panchangaStatus");
  const meta = document.getElementById("panchangaMeta");
  const dateInput = document.getElementById("panchangaDate");
  const timezoneInput = document.getElementById("panchangaTimezone");
  let lastData = null;

  let statusMessage = "";

  function setStatus(message) {
    statusMessage = String(message ?? "");
    status.textContent = statusMessage ? tr(statusMessage) : "";
  }

  const language = () => window.JyotishLanguage?.get() || "ne";
  const tr = value => window.JyotishLanguage?.translate(value, language()) || value;
  const digits = value => {
    if (window.JyotishLanguage?.digits) {
      return window.JyotishLanguage.digits(value, language());
    }

    const code = language();
    if (code === "en") return String(value);
    const set = "०१२३४५६७८९";
    return String(value).replace(/[0-9]/g, d => set[Number(d)]);
  };
  const asciiDigits = value =>
    String(value ?? "").replace(/[०-९]/g, d => String("०१२३४५६७८९".indexOf(d)));

  function formatTime(value) {
    if (!value) return "—";
    const instant = new Date(value);
    if (Number.isNaN(instant.getTime())) return value;
    try {
      return new Intl.DateTimeFormat(
        window.JyotishLanguage?.locale() || "ne-NP",
        {
          timeZone: timezoneInput.value || undefined,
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

  function addText(parent, tag, text, className) {
    const node = document.createElement(tag);
    node.textContent = text;
    if (className) node.className = className;
    parent.appendChild(node);
    return node;
  }

  function render(data) {
    if (!data) return;
    result.replaceChildren();

    const limbs = [
      ["वार", data.weekday, "स्थानीय सूर्योदयको वार", null],
      ["तिथि", data.tithi.name, `${data.tithi.paksha} · तिथि ${data.tithi.index}`, data.tithi],
      ["नक्षत्र", data.nakshatra.name, `पाद ${data.nakshatra.pada} · नक्षत्र ${data.nakshatra.index}`, data.nakshatra],
      ["योग", data.yoga.name, `योग ${data.yoga.index}`, data.yoga],
      ["करण", data.karana.name, `करण ${data.karana.index}`, data.karana]
    ];

    for (const [title, value, detail, limb] of limbs) {
      const card = document.createElement("article");
      card.className = "panchanga-limb";
      addText(card, "h3", tr(title));
      addText(card, "p", tr(value));
      addText(card, "small", digits(tr(detail)));
      if (limb?.ends_at) {
        addText(card, "p", `${tr("समाप्ति")}: ${formatTime(limb.ends_at)}`);
      }
      result.appendChild(card);
    }

    addText(
      result, "article",
      `${tr("सूर्योदय")}: ${formatTime(data.sunrise)}`,
      "panchanga-limb"
    );

    if (data.sunset) {
      addText(
        result, "article",
        `${tr("सूर्यास्त")}: ${formatTime(data.sunset)}`,
        "panchanga-limb"
      );
    }

    meta.textContent =
      `${tr("मिति")} ${digits(dateInput.value)} · ` +
      `${tr("समय क्षेत्र")} ${data.timezone} · ` +
      `${tr("गणना")} ${data.calculation.ephemeris}, ` +
      `${data.calculation.ayanamsa} ${tr("अयनांश")}`;
  }

  form.addEventListener("submit", async event => {
    event.preventDefault();
    setStatus("पञ्चाङ्ग गणना हुँदैछ…");
    result.replaceChildren();
    meta.textContent = "";

    const params = new URLSearchParams({
      bs_date: asciiDigits(dateInput.value),
      lat: document.getElementById("panchangaLatitude").value,
      lon: document.getElementById("panchangaLongitude").value
    });

    const timezone = timezoneInput.value.trim();
    if (timezone) params.set("timezone", timezone);

    try {
      const response = await fetch(`/api/calendar/panchanga?${params}`, {
        headers: { Accept: "application/json" },
        cache: "no-store"
      });
      const payload = await response.json();

      if (!response.ok || !payload.success) {
        throw new Error(payload.error || "पञ्चाङ्ग गणना गर्न सकिएन।");
      }

      lastData = payload.panchanga;
      render(lastData);
      setStatus("पञ्चाङ्ग तयार भयो।");
    } catch (error) {
      setStatus(error.message || "सर्भरमा समस्या आयो।");
    }
  });

  document.getElementById("useMyLocation")?.addEventListener("click", () => {
    if (!navigator.geolocation) {
      setStatus("यो ब्राउजरले स्थान सेवा समर्थन गर्दैन।");
      return;
    }

    setStatus("तपाईंको स्थान अनुमति पर्खँदैछ…");
    navigator.geolocation.getCurrentPosition(position => {
      document.getElementById("panchangaLatitude").value =
        position.coords.latitude.toFixed(6);
      document.getElementById("panchangaLongitude").value =
        position.coords.longitude.toFixed(6);
      timezoneInput.value =
        Intl.DateTimeFormat().resolvedOptions().timeZone || "";
      setStatus("स्थान भरियो। अब पञ्चाङ्ग निकाल्नुहोस्।");
    }, error => {
      setStatus(error.code === error.PERMISSION_DENIED
        ? "स्थान अनुमति दिइएन; अक्षांश र देशान्तर आफैं भर्नुहोस्।"
        : "स्थान पत्ता लगाउन सकिएन; अक्षांश र देशान्तर आफैं भर्नुहोस्।");
    }, {
      enableHighAccuracy: false,
      timeout: 10000,
      maximumAge: 300000
    });
  });

  document.addEventListener("jyotishLanguageChanged", () => {
    if (lastData) render(lastData);
    if (statusMessage) setStatus(statusMessage);
  });

  fetch("/api/calendar/today", { cache: "no-store" })
    .then(response => response.json())
    .then(payload => {
      if (!payload.success || !payload.bs_date_iso) {
        throw new Error("आजको विक्रम संवत् मिति प्राप्त भएन।");
      }
      dateInput.value = digits(payload.bs_date_iso);
      form.requestSubmit();
    })
    .catch(error => {
      setStatus(error.message || "आजको नेपाली मिति प्राप्त भएन।");
    });
})();
