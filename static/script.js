const form = document.getElementById("chartForm");
const message = document.getElementById("message");
const results = document.getElementById("results");
const button = document.getElementById("submitBtn");

form.addEventListener("submit", async function(event) {
    event.preventDefault();

    message.textContent = "कुण्डली गणना हुँदैछ...";
    results.hidden = true;
    button.disabled = true;

    const payload = {
        date: document.getElementById("date").value,
        time: document.getElementById("time").value,
        latitude: document.getElementById("latitude").value,
        longitude: document.getElementById("longitude").value,
        utc_offset: document.getElementById("utc_offset").value
    };

    try {
        const response = await fetch("/api/chart", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(payload)
        });

        const data = await response.json();

        if (!response.ok || !data.ok) {
            throw new Error(data.error || "गणना सफल भएन।");
        }

        showResults(data.chart);
        results.hidden = false;
        message.textContent = "कुण्डली सफलतापूर्वक तयार भयो।";

    } catch (error) {
        message.textContent = "त्रुटि: " + error.message;
    } finally {
        button.disabled = false;
    }
});

function showResults(chart) {
    const summary = document.getElementById("summaryGrid");
    summary.innerHTML = "";

    const details = [
        ["लग्न", chart.lagna.sign],
        ["लग्न डिग्री", chart.lagna.degree],
        ["नक्षत्र", chart.lagna.nakshatra],
        ["नक्षत्र पाद", chart.lagna.pada],
        ["नवांश लग्न", chart.lagna.navamsa_sign],
        ["अयनांश", chart.ayanamsha + "°"]
    ];

    details.forEach(([name, value]) => {
        const div = document.createElement("div");
        div.className = "summary-item";

        const small = document.createElement("small");
        small.textContent = name;

        const strong = document.createElement("strong");
        strong.textContent = value;

        div.append(small, strong);
        summary.appendChild(div);
    });

    const planetRows = document.getElementById("planetRows");
    const navamsaRows = document.getElementById("navamsaRows");

    planetRows.innerHTML = "";
    navamsaRows.innerHTML = "";

    chart.planets.forEach(planet => {
        const row = document.createElement("tr");

        [
            planet.name,
            planet.sign,
            planet.degree,
            planet.nakshatra,
            planet.pada,
            planet.d1_house
        ].forEach(value => {
            const cell = document.createElement("td");
            cell.textContent = value;
            row.appendChild(cell);
        });

        planetRows.appendChild(row);

        const d9 = document.createElement("tr");

        [
            planet.name,
            planet.navamsa_sign,
            planet.d9_house
        ].forEach(value => {
            const cell = document.createElement("td");
            cell.textContent = value;
            d9.appendChild(cell);
        });

        navamsaRows.appendChild(d9);
    });
}
