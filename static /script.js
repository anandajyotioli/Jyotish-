const $ = (id) => document.getElementById(id);
let chosen = null;
let searchTimer = null;

function showMessage(text, error = false) {
  $("message").textContent = text;
  $("message").className = error ? "error" : "info";
}
function clearChoice() {
  chosen = null;
  $("latitude").value = "";
  $("longitude").value = "";
  $("timezone").value = "";
  $("selectedPlace").textContent = "अहिलेसम्म जन्मस्थान छानिएको छैन।";
}
$("place").addEventListener("input", () => {
  clearChoice();
  clearTimeout(searchTimer);
  const q = $("place").value.trim();
  $("suggestions").innerHTML = "";
  if (q.length < 3) return;
  searchTimer = setTimeout(async () => {
    try {
      const response = await fetch(`/api/geocode?q=${encodeURIComponent(q)}`);
      const data = await response.json();
      if (!response.ok) throw new Error(data.error || "स्थान खोज्न सकिएन।");
      $("suggestions").innerHTML = "";
      (data.results || []).forEach(item => {
        const button = document.createElement("button");
        button.type = "button";
        button.className = "suggestion";
        button.textContent = item.name;
        button.addEventListener("click", () => {
          chosen = item;
          $("place").value = item.name;
          $("latitude").value = item.lat;
          $("longitude").value = item.lon;
          $("timezone").value = item.timezone || "";
          $("selectedPlace").textContent = `छानिएको स्थान: ${item.name} · समय क्षेत्र: ${item.timezone || "स्वतः पहिचान भएन"}`;
          $("suggestions").innerHTML = "";
        });
        $("suggestions").appendChild(button);
      });
      if (!(data.results || []).length) {
        $("suggestions").textContent = "स्थान भेटिएन। अर्को नामले खोज्नुहोस्।";
      }
    } catch (error) {
      $("suggestions").textContent = error.message;
    }
  }, 500);
});

function renderHouses(target, houses) {
  const el = $(target);
  el.innerHTML = "";
  for (let i = 1; i <= 12; i++) {
    const box = document.createElement("div");
    box.className = "house";
    const title = document.createElement("strong");
    title.textContent = `${i} भाव`;
    const body = document.createElement("span");
    body.textContent = (houses[String(i)] || []).join(" · ") || "—";
    box.append(title, body);
    el.appendChild(box);
  }
}
$("birthForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  if (!chosen) {
    showMessage("पहिले सुझावबाट सही जन्मस्थान छान्नुहोस्।", true);
    return;
  }
  const payload = {
    birth_date: $("birth_date").value,
    birth_time: $("birth_time").value,
    latitude: chosen.lat,
    longitude: chosen.lon,
    timezone: chosen.timezone || ""
  };
  $("submitBtn").disabled = true;
  showMessage("गणना हुँदैछ…");
  try {
    const response = await fetch("/api/chart", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify(payload)
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || "गणना असफल भयो।");
    $("results").classList.remove("hidden");
    $("summary").innerHTML = "";
    const items = [
      ["लग्न", data.lagna.rashi], ["चन्द्र राशि", data.moon_rashi],
      ["वार", data.vaar], ["तिथि", data.tithi],
      ["नक्षत्र", data.nakshatra], ["योग", data.yoga],
      ["समय क्षेत्र", data.birth.timezone], ["अयनांश", data.ayanamsa + "°"]
    ];
    items.forEach(([label, value]) => {
      const div = document.createElement("div");
      div.className = "summary-item";
      const b = document.createElement("b"); b.textContent = label;
      const span = document.createElement("span"); span.textContent = value;
      div.append(b, span); $("summary").appendChild(div);
    });
    $("planetRows").innerHTML = "";
    data.planets.forEach(p => {
      const tr = document.createElement("tr");
      [p.name, p.rashi, p.degree, p.nakshatra, p.retrograde ? "वक्री" : "मार्गी"].forEach(v => {
        const td = document.createElement("td"); td.textContent = v; tr.appendChild(td);
      });
      $("planetRows").appendChild(tr);
    });
    renderHouses("d1", data.d1_houses);
    renderHouses("d9", data.d9_houses);
    $("note").textContent = data.note || "";
    showMessage("कुण्डली सफलतापूर्वक गणना भयो।");
    $("results").scrollIntoView({behavior: "smooth"});
  } catch (error) {
    showMessage(error.message, true);
  } finally {
    $("submitBtn").disabled = false;
  }
});
