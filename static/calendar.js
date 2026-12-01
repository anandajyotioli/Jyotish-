"use strict";

/* =====================================
   NEPALI JYOTISH - BS CALENDAR
===================================== */

(() => {

    const API = "/api/calendar";

    const todayBS = document.getElementById("calendarTodayBS");
    const todayAD = document.getElementById("calendarTodayAD");
    const monthTitle = document.getElementById("calendarMonthTitle");
    const calendarBody = document.getElementById("bsCalendarBody");
    const status = document.getElementById("calendarStatus");

    const previousButton = document.getElementById("previousBSMonth");
    const nextButton = document.getElementById("nextBSMonth");

    const adInput = document.getElementById("adDateInput");
    const convertButton = document.getElementById("convertADDate");
    const convertedResult = document.getElementById("convertedBSDate");

    if (!calendarBody) return;

    let currentYear = null;
    let currentMonth = null;

    function showStatus(message, error = false) {
        status.textContent = message;
        status.style.color = error ? "#c62828" : "#287a45";
    }

    async function getJSON(url) {

        const response = await fetch(url);
        const data = await response.json();

        if (!response.ok || !data.success) {
            throw new Error(data.error || "पात्रो लोड गर्न सकिएन।");
        }

        return data;
    }

    async function loadToday() {

        try {

            const data = await getJSON(`${API}/today`);

            const bs = data.bs_date;

            todayBS.textContent = bs.formatted_ne;
            todayAD.textContent =
                `अंग्रेजी मिति: ${data.ad_date} (${bs.weekday_ne})`;

            currentYear = bs.year;
            currentMonth = bs.month;

            await loadMonth();

        } catch (error) {

            todayBS.textContent = "मिति उपलब्ध भएन";
            showStatus(error.message, true);

        }

    }

    async function loadMonth() {

        if (!currentYear || !currentMonth) return;

        calendarBody.innerHTML = "";

        showStatus("पात्रो लोड हुँदैछ...");

        try {

            const data = await getJSON(
                `${API}/month?year=${currentYear}&month=${currentMonth}`
            );

            monthTitle.textContent =
                `${data.month_name_ne} ${data.year}`;

            data.weeks.forEach(week => {

                const row = document.createElement("tr");

                week.forEach(day => {

                    const cell = document.createElement("td");

                    if (!day) {
                        cell.className = "empty-day";
                    } else {

                        cell.textContent = day.day_ne;

                        cell.title =
                            `${day.weekday_ne} | ${day.ad_date}`;

                        if (day.is_saturday) {
                            cell.classList.add("saturday");
                        }

                        const todayDate =
                            new Date().toLocaleDateString("en-CA", {
                                timeZone: "Asia/Kathmandu"
                            });

                        if (day.ad_date === todayDate) {
                            cell.classList.add("today-highlight");
                        }

                    }

                    row.appendChild(cell);

                });

                calendarBody.appendChild(row);

            });

            showStatus(
                `${data.month_name_ne} महिनामा ${data.total_days} दिन छन्।`
            );

        } catch (error) {

            showStatus(error.message, true);

        }

    }

    previousButton.addEventListener("click", async () => {

        currentMonth--;

        if (currentMonth < 1) {
            currentMonth = 12;
            currentYear--;
        }

        await loadMonth();

    });

    nextButton.addEventListener("click", async () => {

        currentMonth++;

        if (currentMonth > 12) {
            currentMonth = 1;
            currentYear++;
        }

        await loadMonth();

    });

    convertButton.addEventListener("click", async () => {

        const adDate = adInput.value;

        if (!adDate) {
            convertedResult.textContent =
                "कृपया अंग्रेजी मिति छान्नुहोस्।";
            return;
        }

        convertedResult.textContent = "रूपान्तरण हुँदैछ...";

        try {

            const data = await getJSON(
                `${API}/convert?ad_date=${encodeURIComponent(adDate)}`
            );

            convertedResult.textContent =
                `${data.bs_date.formatted_ne} (${data.bs_date.weekday_ne})`;

        } catch (error) {

            convertedResult.textContent = error.message;

        }

    });

    loadToday();

})();
