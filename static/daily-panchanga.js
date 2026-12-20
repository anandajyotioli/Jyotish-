(() => {
    "use strict";

    const form = document.getElementById("dailyPanchangaForm");
    const result = document.getElementById("panchangaResult");
    const status = document.getElementById("panchangaStatus");
    const meta = document.getElementById("panchangaMeta");
    const dateInput = document.getElementById("panchangaDate");

    const toNepali = (value) =>
        String(value).replace(/[0-9]/g, d => "०१२३४५६७८९"[Number(d)]);

    function formatTime(value) {
        if (!value) return "—";
        const instant = new Date(value);
        if (Number.isNaN(instant.getTime())) return value;
        try {
            return new Intl.DateTimeFormat("ne-NP", {
                timeZone: document.getElementById("panchangaTimezone").value || undefined,
                hour: "2-digit", minute: "2-digit", second: "2-digit",
                hourCycle: "h23"
            }).format(instant);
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
        result.replaceChildren();
        const limbs = [
            ["वार", data.weekday, "स्थानीय सूर्योदयको वार"],
            ["तिथि", data.tithi.name, `${data.tithi.paksha} · तिथि ${data.tithi.index}`],
            ["नक्षत्र", data.nakshatra.name, `पाद ${data.nakshatra.pada} · नक्षत्र ${data.nakshatra.index}`],
            ["योग", data.yoga.name, `योग ${data.yoga.index}`],
            ["करण", data.karana.name, `करण ${data.karana.index}`]
        ];
        for (const [title, value, detail] of limbs) {
            const card = document.createElement("article");
            card.className = "panchanga-limb";
            addText(card, "h3", title);
            addText(card, "p", value);
            addText(card, "small", detail);
            const limb = title === "तिथि" ? data.tithi
                : title === "नक्षत्र" ? data.nakshatra
                : title === "योग" ? data.yoga
                : title === "करण" ? data.karana : null;
            if (limb?.ends_at) addText(card, "p", `समाप्ति: ${formatTime(limb.ends_at)}`);
            result.appendChild(card);
        }
        addText(result, "article", `सूर्योदय: ${formatTime(data.sunrise)}`, "panchanga-limb");
        if (data.sunset) addText(result, "article", `सूर्यास्त: ${formatTime(data.sunset)}`, "panchanga-limb");
        meta.textContent = `मिति ${toNepali(dateInput.value)} · समय क्षेत्र ${data.timezone} · गणना ${data.calculation.ephemeris}, ${data.calculation.ayanamsa} अयनांश`;
    }

    form.addEventListener("submit", async (event) => {
        event.preventDefault();
        status.textContent = "पञ्चाङ्ग गणना हुँदैछ…";
        result.replaceChildren();
        meta.textContent = "";
        const params = new URLSearchParams({
            bs_date: dateInput.value,
            lat: document.getElementById("panchangaLatitude").value,
            lon: document.getElementById("panchangaLongitude").value
        });
        const timezone = document.getElementById("panchangaTimezone").value.trim();
        if (timezone) params.set("timezone", timezone);
        try {
            const response = await fetch(`/api/calendar/panchanga?${params}`,
                { headers: { Accept: "application/json" }, cache: "no-store" });
            const payload = await response.json();
            if (!response.ok || !payload.success) {
                throw new Error(payload.error || "पञ्चाङ्ग गणना गर्न सकिएन।");
            }
            render(payload.panchanga);
            status.textContent = "पञ्चाङ्ग तयार भयो।";
        } catch (error) {
            status.textContent = error.message || "सर्भरमा समस्या आयो।";
        }
    });

    document.getElementById("useMyLocation").addEventListener("click", () => {
        if (!navigator.geolocation) {
            status.textContent = "यो ब्राउजरले स्थान सेवा समर्थन गर्दैन।";
            return;
        }
        status.textContent = "तपाईंको स्थान अनुमति पर्खँदैछ…";
        navigator.geolocation.getCurrentPosition((position) => {
            document.getElementById("panchangaLatitude").value = position.coords.latitude.toFixed(6);
            document.getElementById("panchangaLongitude").value = position.coords.longitude.toFixed(6);
            document.getElementById("panchangaTimezone").value = Intl.DateTimeFormat().resolvedOptions().timeZone || "";
            status.textContent = "स्थान भरियो। अब पञ्चाङ्ग निकाल्नुहोस्।";
        }, (error) => {
            status.textContent = error.code === error.PERMISSION_DENIED
                ? "स्थान अनुमति दिइएन; अक्षांश र देशान्तर आफैं भर्नुहोस्।"
                : "स्थान पत्ता लगाउन सकिएन; अक्षांश र देशान्तर आफैं भर्नुहोस्।";
        }, { enableHighAccuracy: false, timeout: 10000, maximumAge: 300000 });
    });

    fetch("/api/calendar/today", { cache: "no-store" })
        .then(response => response.json())
        .then(payload => {
            if (!payload.success || !payload.bs_date_iso) {
                throw new Error("आजको विक्रम संवत् मिति प्राप्त भएन।");
            }
            dateInput.value = toNepali(payload.bs_date_iso);
            form.requestSubmit();
        })
        .catch(error => {
            status.textContent = error.message || "आजको नेपाली मिति प्राप्त भएन।";
        });
})();
