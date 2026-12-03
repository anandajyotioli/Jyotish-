document.getElementById("matchForm").addEventListener("submit", async function (e) {
    e.preventDefault();
    
    const btn = document.getElementById("matchBtn");
    const resultSection = document.getElementById("matchResult");
    const content = document.getElementById("matchContent");
    
    btn.disabled = true;
    btn.textContent = "गणना हुँदैछ...";
    resultSection.style.display = "none";

    const payload = {
        boy: {
            date: document.getElementById("boyDate").value,
            time: document.getElementById("boyTime").value,
            place: document.getElementById("boyPlace").value,
            lat: document.getElementById("boyLat").value,
            lon: document.getElementById("boyLon").value,
            timezone: document.getElementById("boyTz").value
        },
        girl: {
            date: document.getElementById("girlDate").value,
            time: document.getElementById("girlTime").value,
            place: document.getElementById("girlPlace").value,
            lat: document.getElementById("girlLat").value,
            lon: document.getElementById("girlLon").value,
            timezone: document.getElementById("girlTz").value
        }
    };

    try {
        const response = await fetch("/api/match", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload)
        });

        const data = await response.json();

        if (!response.ok || !data.success) {
            throw new Error(data.error || "मिलान असफल भयो।");
        }

        const m = data.matching;
        let html = `<h3 style="text-align:center; font-size:24px; color:#1766a8;">कुल गुण: ${m.total_score} / ${m.max_score}</h3>`;
        html += `<p style="text-align:center; font-weight:bold; color:#333;">${m.suggestion}</p>`;
        
        html += `<div class="table-responsive" style="margin-top:15px;"><table><thead><tr><th>कूट</th><th>प्राप्त गुण</th><th>पूर्णाङ्क</th></tr></thead><tbody>`;
        html += `<tr><td>वर्ण</td><td>${m.details.varna}</td><td>1</td></tr>`;
        html += `<tr><td>वश्य</td><td>${m.details.vashya}</td><td>2</td></tr>`;
        html += `<tr><td>तारा</td><td>${m.details.tara}</td><td>3</td></tr>`;
        html += `<tr><td>योनि</td><td>${m.details.yoni}</td><td>4</td></tr>`;
        html += `<tr><td>ग्रह मैत्री</td><td>${m.details.graha_maitri}</td><td>5</td></tr>`;
        html += `<tr><td>गण</td><td>${m.details.gana}</td><td>6</td></tr>`;
        html += `<tr><td>भकूट</td><td>${m.details.bhakoot}</td><td>7</td></tr>`;
        html += `<tr><td>नाडी</td><td>${m.details.nadi}</td><td>8</td></tr>`;
        html += `</tbody></table></div>`;

        content.innerHTML = html;
        resultSection.style.display = "block";

    } catch (err) {
        alert(err.message);
    } finally {
        btn.disabled = false;
        btn.textContent = "गुण मिलान गर्नुहोस्";
    }
});
