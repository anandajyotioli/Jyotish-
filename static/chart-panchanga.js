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
            const grid = document.createElement("div");
            grid.className = "panchang-grid";
            addLine(grid, "वार", data.weekday);
            addLine(grid, "सूर्योदय", data.sunrise);
            addLine(grid, "सूर्यास्त", data.sunset);
            addLine(grid, "तिथि", `${data.tithi.name} · ${data.tithi.paksha}${data.tithi.ends_at ? ` · समाप्ति ${data.tithi.ends_at}` : ""}`);
            addLine(grid, "नक्षत्र", `${data.nakshatra.name} · पाद ${data.nakshatra.pada}${data.nakshatra.ends_at ? ` · समाप्ति ${data.nakshatra.ends_at}` : ""}`);
            addLine(grid, "योग", `${data.yoga.name}${data.yoga.ends_at ? ` · समाप्ति ${data.yoga.ends_at}` : ""}`);
            addLine(grid, "करण", `${data.karana.name}${data.karana.ends_at ? ` · समाप्ति ${data.karana.ends_at}` : ""}`);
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
