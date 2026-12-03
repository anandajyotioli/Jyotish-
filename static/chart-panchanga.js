(() => {
    "use strict";

    const resultSection = document.getElementById("resultSection");
    const output = document.getElementById("birthDailyPanchanga");
    if (!resultSection || !output) return;

    let lastBirthKey = "";

    function addLine(parent, label, value) {
        const item = document.createElement("div");
        item.className = "panchang-item";
        const heading = document.createElement("span");
        heading.textContent = label;
        const content = document.createElement("strong");
        content.textContent = value || "—";
        item.append(heading, content);
        parent.appendChild(item);
    }

    function formatLocalTimestamp(value, timezoneName) {
        if (!value) return "—";

        const instant = new Date(value);
        if (Number.isNaN(instant.getTime())) return String(value);

        const language = document.documentElement.lang || "ne";
        const locale = {
            ne: "ne-NP-u-ca-gregory",
            hi: "hi-IN-u-ca-gregory",
            en: "en-GB-u-ca-gregory",
            sa: "sa-IN-u-ca-gregory"
        }[language] || "ne-NP-u-ca-gregory";

        try {
            return new Intl.DateTimeFormat(locale, {
                timeZone: timezoneName || undefined,
                year: "numeric",
                month: "short",
                day: "numeric",
                hour: "2-digit",
                minute: "2-digit",
                second: "2-digit",
                hourCycle: "h23"
            }).format(instant);
        } catch (_error) {
            // Preserve the server's timezone-bearing ISO value if the browser
            // does not recognize the supplied IANA timezone or locale.
            return String(value).replace("T", " ").replace(/([+-]\d{2}:\d{2})$/, " (UTC$1)");
        }
    }

    async function loadBirthPanchanga() {
        // chartData is a top-level lexical binding from static/script.js.
        if (typeof chartData === "undefined" || !chartData?.birth) return;
        const birth = chartData.birth;
        const key = `${birth.date}|${birth.latitude}|${birth.longitude}|${birth.timezone}`;
        if (key === lastBirthKey) return;
        lastBirthKey = key;
        output.textContent = "जन्मदिनको सूर्योदय पञ्चाङ्ग निकालिँदैछ...";

        const query = new URLSearchParams({
            date: birth.date,
            lat: String(birth.latitude),
            lon: String(birth.longitude),
            timezone: birth.timezone || ""
        });
        try {
            const response = await fetch(`/api/calendar/panchanga?${query}`, {
                headers: { Accept: "application/json" }, cache: "no-store"
            });
            const payload = await response.json();
            if (!response.ok || !payload.success) {
                throw new Error(payload.error || "पञ्चाङ्ग उपलब्ध भएन।");
            }
            const data = payload.panchanga;
            const formatTime = value => formatLocalTimestamp(value, data.timezone);
            const grid = document.createElement("div");
            grid.className = "panchang-grid";
            addLine(grid, "वार", data.weekday);
            addLine(grid, "सूर्योदय", formatTime(data.sunrise));
            addLine(grid, "सूर्यास्त", formatTime(data.sunset));
            addLine(grid, "तिथि", `${data.tithi.name} · ${data.tithi.paksha}${data.tithi.ends_at ? ` · समाप्ति ${formatTime(data.tithi.ends_at)}` : ""}`);
            addLine(grid, "नक्षत्र", `${data.nakshatra.name} · पाद ${data.nakshatra.pada}${data.nakshatra.ends_at ? ` · समाप्ति ${formatTime(data.nakshatra.ends_at)}` : ""}`);
            addLine(grid, "योग", `${data.yoga.name}${data.yoga.ends_at ? ` · समाप्ति ${formatTime(data.yoga.ends_at)}` : ""}`);
            addLine(grid, "करण", `${data.karana.name}${data.karana.ends_at ? ` · समाप्ति ${formatTime(data.karana.ends_at)}` : ""}`);
            output.replaceChildren(grid);
        } catch (error) {
            output.textContent = `सूर्योदय पञ्चाङ्ग निकाल्न सकिएन: ${error.message}`;
            lastBirthKey = "";
        }
    }

    const observer = new MutationObserver(() => {
        if (!resultSection.hidden) loadBirthPanchanga();
    });
    observer.observe(resultSection, { attributes: true, attributeFilter: ["hidden"] });
})();
