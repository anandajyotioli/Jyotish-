"use strict";

document.addEventListener("DOMContentLoaded", () => {
    const form = document.getElementById("matchForm");
    const button = document.getElementById("matchBtn");
    const resultSection = document.getElementById("matchResult");
    const resultContent = document.getElementById("matchContent");

    if (!form || !button || !resultSection || !resultContent) {
        console.error("Marriage matching HTML elements not found.");
        return;
    }

    const API_URL = "/api/match";

    const KUTA_NAMES = {
        varna: "वर्ण",
        vashya: "वश्य",
        tara: "तारा",
        yoni: "योनि",
        graha_maitri: "ग्रह मैत्री",
        gana: "गण",
        bhakoot: "भकूट",
        nadi: "नाडी"
    };

    function escapeHTML(value) {
        return String(value ?? "").replace(/[&<>"']/g, char => ({
            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#39;"
        })[char]);
    }

    function getValue(id) {
        const element = document.getElementById(id);
        return element ? element.value.trim() : "";
    }

    function makePerson(prefix) {
        const date = getValue(prefix + "Date");
        const time = getValue(prefix + "Time");
        const place = getValue(prefix + "Place");

        const lat = Number(getValue(prefix + "Lat"));
        const lon = Number(getValue(prefix + "Lon"));
        const timezone = getValue(prefix + "Tz");

        if (!date || !time || !place) {
            throw new Error("जन्म मिति, समय र स्थान सबै भर्नुहोस्।");
        }

        if (!Number.isFinite(lat) || !Number.isFinite(lon)) {
            throw new Error("जन्मस्थानको अक्षांश र देशान्तर सही छैन।");
        }

        if (!timezone) {
            throw new Error("जन्मस्थानको समयक्षेत्र उपलब्ध छैन।");
        }

        return {
            date: date,
            time: time,
            place: place,
            lat: lat,
            lon: lon,
            timezone: timezone
        };
    }

    function displayResult(result) {
        const matching = result.matching || result;

        if (!matching || typeof matching !== "object") {
            throw new Error("मिलानको नतिजा प्राप्त भएन।");
        }

        const details = matching.details || {};
        const total = Number(
            matching.total_score ??
            matching.total ??
            matching.score ??
            0
        );

        const maximum = Number(
            matching.max_score ??
            matching.maximum_score ??
            36
        );

        let rows = "";

        for (const [key, label] of Object.entries(KUTA_NAMES)) {
            const item = details[key];

            if (item === undefined || item === null) {
                continue;
            }

            let score;
            let maxScore;
            let description = "";

            if (typeof item === "object") {
                score = item.score ?? item.points ?? 0;
                maxScore = item.max_score ?? item.maximum ?? "";
                description =
                    item.description ??
                    item.result ??
                    item.note ??
                    "";
            } else {
                score = item;
                maxScore = "";
            }

            rows += `
                <tr>
                    <td>${label}</td>
                    <td>${escapeHTML(score)}</td>
                    <td>${escapeHTML(maxScore)}</td>
                    <td>${escapeHTML(description)}</td>
                </tr>
            `;
        }

        const suggestion =
            matching.suggestion ||
            matching.interpretation ||
            matching.analysis ||
            "";

        const notes = Array.isArray(matching.notes)
            ? matching.notes
            : [];

        resultContent.innerHTML = `
            <div class="matching-summary">
                <h3>कुल गुण</h3>
                <div class="matching-score">
                    ${escapeHTML(total)} / ${escapeHTML(maximum)}
                </div>
                <p>${escapeHTML(suggestion)}</p>
            </div>

            <h3>अष्टकूट गुण मिलान</h3>

            <div class="table-responsive">
                <table class="matching-table">
                    <thead>
                        <tr>
                            <th>कूट</th>
                            <th>प्राप्त गुण</th>
                            <th>पूर्णाङ्क</th>
                            <th>विवरण</th>
                        </tr>
                    </thead>
                    <tbody>
                        ${rows || `
                            <tr>
                                <td colspan="4">
                                    कूट विवरण उपलब्ध भएन।
                                </td>
                            </tr>
                        `}
                    </tbody>
                </table>
            </div>

            ${
                notes.length
                    ? `
                        <h3>महत्त्वपूर्ण टिप्पणी</h3>
                        <ul>
                            ${notes.map(note =>
                                `<li>${escapeHTML(note)}</li>`
                            ).join("")}
                        </ul>
                    `
                    : ""
            }
        `;

        resultSection.style.display = "block";
        resultSection.scrollIntoView({
            behavior: "smooth",
            block: "start"
        });
    }

    form.addEventListener("submit", async event => {
        event.preventDefault();

        resultSection.style.display = "block";
        resultContent.innerHTML = `
            <p role="status">गुण मिलान गणना हुँदैछ...</p>
        `;

        button.disabled = true;
        button.textContent = "गणना हुँदैछ...";

        try {
            const payload = {
                boy: makePerson("boy"),
                girl: makePerson("girl")
            };

            const response = await fetch(API_URL, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(payload)
            });

            const data = await response.json();

            if (!response.ok || data.error || data.success === false) {
                throw new Error(
                    data.error ||
                    "विवाह मिलान गणना गर्न सकिएन।"
                );
            }

            displayResult(data);

        } catch (error) {
            console.error("Marriage matching error:", error);

            resultContent.innerHTML = `
                <div class="error-message" role="alert">
                    <h3>गणना गर्न समस्या भयो</h3>
                    <p>${escapeHTML(error.message)}</p>
                </div>
            `;

            resultSection.style.display = "block";

        } finally {
            button.disabled = false;
            button.textContent = "गुण मिलान गर्नुहोस्";
        }
    });
});
