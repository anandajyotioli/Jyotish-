// Small compatibility layer for the existing Jyotish page UI.
// Loaded after script.js to align table labels with rendered columns and
// preserve the birth-zone offset when presenting Dasha period timestamps.

(() => {
    "use strict";

    const planetHeaders = ["ग्रह", "राशि", "अंश", "नक्षत्र", "पाद", "भाव", "स्थिति"];
    const houseHeaders = ["भाव", "राशि", "भाव आरम्भ अंश"];

    function setHeaders(tableBodyId, labels) {
        const body = document.getElementById(tableBodyId);
        const header = body?.closest("table")?.querySelector("thead tr");
        if (!header) return;

        header.replaceChildren(...labels.map(label => {
            const cell = document.createElement("th");
            cell.scope = "col";
            cell.textContent = label;
            return cell;
        }));
    }

    setHeaders("planetTable", planetHeaders);
    setHeaders("houseTable", houseHeaders);

    // API timestamps already carry the birth timezone's offset. Display their
    // wall time and offset without converting to the viewer's local timezone.
    window.formatDashaDate = function formatDashaDate(value) {
        if (!value) return "—";
        const text = String(value);
        const match = text.match(/^(.*?)(Z|[+-]\d{2}:\d{2})$/);
        if (!match) return text.replace("T", " ").slice(0, 19);
        const localWallTime = match[1].replace("T", " ").slice(0, 19);
        const offset = match[2] === "Z" ? "UTC" : `UTC${match[2]}`;
        return `${localWallTime} (${offset})`;
    };
})();
