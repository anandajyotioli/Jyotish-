/* ==========================================
   NEPALI JYOTISH
   CALENDAR ENGINE
   API STRUCTURE MATCHED
   Languages: NE / HI / EN / SA
========================================== */

(function () {
    "use strict";

    const API = "/api/calendar";

    let currentYear = 2083;
    let currentMonth = 8;
    let currentLanguage = "ne";
    let todayAD = "";

    const MONTHS = {
        ne: [
            "बैशाख", "जेठ", "असार", "साउन",
            "भदौ", "असोज", "कार्तिक", "मंसिर",
            "पुष", "माघ", "फागुन", "चैत"
        ],
        hi: [
            "बैशाख", "जेठ", "आषाढ़", "श्रावण",
            "भाद्र", "आश्विन", "कार्तिक", "मार्गशीर्ष",
            "पौष", "माघ", "फाल्गुन", "चैत्र"
        ],
        en: [
            "Baisakh", "Jestha", "Ashadh", "Shrawan",
            "Bhadra", "Ashwin", "Kartik", "Mangsir",
            "Poush", "Magh", "Falgun", "Chaitra"
        ],
        sa: [
            "वैशाखः", "ज्येष्ठः", "आषाढः", "श्रावणः",
            "भाद्रपदः", "आश्विनः", "कार्तिकः", "मार्गशीर्षः",
            "पौषः", "माघः", "फाल्गुनः", "चैत्रः"
        ]
    };

    const WEEKDAYS = {
        ne: ["आइत", "सोम", "मङ्गल", "बुध", "बिही", "शुक्र", "शनि"],
        hi: ["रवि", "सोम", "मंगल", "बुध", "गुरु", "शुक्र", "शनि"],
        en: ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"],
        sa: ["रविः", "सोमः", "मङ्गलः", "बुधः", "गुरुः", "शुक्रः", "शनिः"]
    };

    const WEEKDAY_FULL = {
        ne: {
            Sunday: "आइतबार",
            Monday: "सोमबार",
            Tuesday: "मङ्गलबार",
            Wednesday: "बुधबार",
            Thursday: "बिहीबार",
            Friday: "शुक्रबार",
            Saturday: "शनिबार"
        },
        hi: {
            Sunday: "रविवार",
            Monday: "सोमवार",
            Tuesday: "मंगलवार",
            Wednesday: "बुधवार",
            Thursday: "गुरुवार",
            Friday: "शुक्रवार",
            Saturday: "शनिवार"
        },
        en: {
            Sunday: "Sunday",
            Monday: "Monday",
            Tuesday: "Tuesday",
            Wednesday: "Wednesday",
            Thursday: "Thursday",
            Friday: "Friday",
            Saturday: "Saturday"
        },
        sa: {
            Sunday: "रविवासरः",
            Monday: "सोमवासरः",
            Tuesday: "मङ्गलवासरः",
            Wednesday: "बुधवासरः",
            Thursday: "गुरुवासरः",
            Friday: "शुक्रवासरः",
            Saturday: "शनिवासरः"
        }
    };

    const TEXT = {
        ne: {
            title: "नेपाली पात्रो",
            today: "आजको नेपाली मिति",
            previous: "‹ अघिल्लो",
            next: "अर्को ›",
            converter: "अंग्रेजी मितिबाट नेपाली मिति",
            dateLabel: "अंग्रेजी मिति छान्नुहोस्",
            convert: "नेपाली मिति निकाल्नुहोस्",
            loading: "लोड हुँदैछ...",
            error: "पात्रो लोड गर्न समस्या भयो।",
            selectDate: "कृपया मिति छान्नुहोस्।",
            converting: "मिति रूपान्तरण हुँदैछ..."
        },
        hi: {
            title: "नेपाली पंचांग",
            today: "आज की नेपाली तिथि",
            previous: "‹ पिछला",
            next: "अगला ›",
            converter: "अंग्रेजी तिथि से नेपाली तिथि",
            dateLabel: "अंग्रेजी तिथि चुनें",
            convert: "नेपाली तिथि निकालें",
            loading: "लोड हो रहा है...",
            error: "पंचांग लोड करने में समस्या हुई।",
            selectDate: "कृपया तिथि चुनें।",
            converting: "तिथि परिवर्तित हो रही है..."
        },
        en: {
            title: "Nepali Calendar",
            today: "Today's Nepali Date",
            previous: "‹ Previous",
            next: "Next ›",
            converter: "Convert English Date to Nepali Date",
            dateLabel: "Select English Date",
            convert: "Convert to Nepali Date",
            loading: "Loading...",
            error: "Unable to load calendar.",
            selectDate: "Please select a date.",
            converting: "Converting date..."
        },
        sa: {
            title: "नेपाली पञ्चाङ्गम्",
            today: "अद्यतन नेपाली तिथिः",
            previous: "‹ पूर्वमासः",
            next: "अग्रिममासः ›",
            converter: "आङ्ग्लतिथेः नेपालीतिथौ परिवर्तनम्",
            dateLabel: "आङ्ग्लतिथिं चिनुत",
            convert: "नेपालीतिथिं ज्ञातुम्",
            loading: "अधुना लोड् भवति...",
            error: "पञ्चाङ्गं लोड् कर्तुं समस्या जाता।",
            selectDate: "कृपया तिथिं चिनुत।",
            converting: "तिथिपरिवर्तनं क्रियते..."
        }
    };

    const NE_DIGITS = "०१२३४५६७८९";
    const EN_DIGITS = "0123456789";


    /* ======================================
       HELPERS
    ====================================== */

    function el(id) {
        return document.getElementById(id);
    }

    function digits(value) {
        let text = String(value ?? "");

        if (currentLanguage === "ne" ||
            currentLanguage === "sa") {

            return text.replace(/[0-9]/g, d =>
                NE_DIGITS[Number(d)]
            );
        }

        return text.replace(/[०-९]/g, d =>
            EN_DIGITS[NE_DIGITS.indexOf(d)]
        );
    }

    function monthName(month) {
        const index = Number(month) - 1;

        return MONTHS[currentLanguage][index] || "";
    }

    function getDateText(date) {
        if (!date) return "";

        if (currentLanguage === "ne") {
            return date.formatted_ne ||
                `${digits(date.year)} ${date.month_name_ne} ${digits(date.day)} गते`;
        }

        if (currentLanguage === "en") {
            return date.formatted_en ||
                `${date.year}/${String(date.month).padStart(2, "0")}/${String(date.day).padStart(2, "0")}`;
        }

        const month = monthName(date.month);

        if (currentLanguage === "hi") {
            return `${digits(date.year)} ${month} ${digits(date.day)}`;
        }

        return `${digits(date.year)} ${month} ${digits(date.day)}`;
    }

    function getWeekday(englishName, nepaliName) {
        if (currentLanguage === "ne") {
            return nepaliName || "";
        }

        return WEEKDAY_FULL[currentLanguage][englishName] ||
            englishName || "";
    }

    async function fetchAPI(url) {
        const response = await fetch(url, {
            headers: {
                "Accept": "application/json"
            },
            cache: "no-store"
        });

        if (!response.ok) {
            throw new Error("API HTTP " + response.status);
        }

        const data = await response.json();

        if (data.success === false) {
            throw new Error(data.error || "API error");
        }

        return data;
    }


    /* ======================================
       LANGUAGE
    ====================================== */

    function applyLanguage(language) {

        if (!TEXT[language]) return;

        currentLanguage = language;

        const t = TEXT[language];

        const title = document.querySelector(
            "#nepaliCalendar > h2"
        );

        const todayLabel = document.querySelector(
            ".calendar-today > p:first-child"
        );

        const converterTitle = document.querySelector(
            ".ad-converter h3"
        );

        const dateLabel = document.querySelector(
            'label[for="adDateInput"]'
        );

        if (title) title.textContent = t.title;
        if (todayLabel) todayLabel.textContent = t.today;

        if (converterTitle) {
            converterTitle.textContent = t.converter;
        }

        if (dateLabel) dateLabel.textContent = t.dateLabel;

        if (el("previousBSMonth")) {
            el("previousBSMonth").textContent = t.previous;
        }

        if (el("nextBSMonth")) {
            el("nextBSMonth").textContent = t.next;
        }

        if (el("convertADDate")) {
            el("convertADDate").textContent = t.convert;
        }

        const headers = document.querySelectorAll(
            ".bs-calendar-table thead th"
        );

        headers.forEach((header, index) => {
            header.textContent =
                WEEKDAYS[currentLanguage][index];
        });

        loadToday();
    }


    /* ======================================
       TODAY API
       REAL RESPONSE:
       bs_date: {year, month, day,
                 formatted_ne, formatted_en}
    ====================================== */

    async function loadToday() {

        if (!el("calendarTodayBS")) return;

        el("calendarTodayBS").textContent =
            TEXT[currentLanguage].loading;

        try {

            const data = await fetchAPI(API + "/today");

            const bs = data.bs_date;

            if (!bs || typeof bs !== "object") {
                throw new Error("Invalid BS date object");
            }

            currentYear = Number(bs.year);
            currentMonth = Number(bs.month);

            todayAD = data.ad_date || "";

            el("calendarTodayBS").textContent =
                getDateText(bs);

            if (el("calendarTodayAD")) {
                el("calendarTodayAD").textContent =
                    todayAD;
            }

            await loadMonth(currentYear, currentMonth);

        } catch (error) {

            console.error("Today API:", error);

            el("calendarTodayBS").textContent =
                TEXT[currentLanguage].error;
        }
    }


    /* ======================================
       MONTH API
       REAL RESPONSE:
       month_name_ne
       month_name_en
       weeks: [[day objects]]
    ====================================== */

    async function loadMonth(year, month) {

        const body = el("bsCalendarBody");
        const title = el("calendarMonthTitle");
        const status = el("calendarStatus");

        if (!body || !title) return;

        body.innerHTML = "";

        if (status) {
            status.textContent =
                TEXT[currentLanguage].loading;
        }

        try {

            const url =
                API + "/month?year=" +
                encodeURIComponent(year) +
                "&month=" +
                encodeURIComponent(month);

            const data = await fetchAPI(url);

            if (!Array.isArray(data.weeks)) {
                throw new Error("Invalid weeks data");
            }

            let name = data.month_name_ne || "";

            if (currentLanguage === "en") {
                name = data.month_name_en || name;
            } else {
                name = monthName(data.month) || name;
            }

            title.textContent =
                name + " " + digits(data.year);

            data.weeks.forEach(week => {

                const row = document.createElement("tr");

                week.forEach(day => {

                    const cell = document.createElement("td");

                    if (!day) {
                        cell.className = "empty-day";
                        row.appendChild(cell);
                        return;
                    }

                    const number = Number(day.day);

                    if (!Number.isFinite(number)) {
                        row.appendChild(cell);
                        return;
                    }

                    if (
                        currentLanguage === "ne" ||
                        currentLanguage === "sa"
                    ) {
                        cell.textContent =
                            day.day_ne || digits(number);
                    } else {
                        cell.textContent = digits(number);
                    }

                    if (day.is_saturday) {
                        cell.classList.add("saturday");
                    }

                    if (
                        day.ad_date &&
                        day.ad_date === todayAD
                    ) {
                        cell.classList.add("today");
                    }

                    const weekday = getWeekday(
                        day.weekday_en,
                        day.weekday_ne
                    );

                    cell.title =
                        weekday + " | " + day.ad_date;

                    row.appendChild(cell);

                });

                body.appendChild(row);

            });

            if (status) {
                status.textContent = "";
            }

        } catch (error) {

            console.error("Month API:", error);

            body.innerHTML = "";

            if (status) {
                status.textContent =
                    TEXT[currentLanguage].error;
            }
        }
    }


    /* ======================================
       PREVIOUS / NEXT MONTH
    ====================================== */

    function changeMonth(amount) {

        if (!currentYear || !currentMonth) return;

        currentMonth += amount;

        if (currentMonth > 12) {
            currentMonth = 1;
            currentYear++;
        }

        if (currentMonth < 1) {
            currentMonth = 12;
            currentYear--;
        }

        loadMonth(currentYear, currentMonth);
    }


    /* ======================================
       AD TO BS CONVERTER
    ====================================== */

    async function convertDate() {

        const input = el("adDateInput");
        const output = el("convertedBSDate");

        if (!input || !output) return;

        if (!input.value) {
            output.textContent =
                TEXT[currentLanguage].selectDate;
            return;
        }

        output.textContent =
            TEXT[currentLanguage].converting;

        try {

            const url =
                API + "/convert?ad_date=" +
                encodeURIComponent(input.value);

            const data = await fetchAPI(url);

            const bs = data.bs_date;

            if (bs && typeof bs === "object") {

                output.textContent = getDateText(bs);

            } else if (
                data.year &&
                data.month &&
                data.day
            ) {

                output.textContent =
                    digits(data.year) + " " +
                    monthName(data.month) + " " +
                    digits(data.day);

            } else if (typeof data.bs_date === "string") {

                output.textContent = data.bs_date;

            } else {

                throw new Error("Unknown conversion response");
            }

        } catch (error) {

            console.error("Conversion API:", error);

            output.textContent =
                TEXT[currentLanguage].error;
        }
    }


    /* ======================================
       INITIALIZE
    ====================================== */

    function initialize() {

    if (!el("nepaliCalendar")) return;

    const selector = el("calendarLanguage");

    const savedLanguage =
        localStorage.getItem(
            "nepaliJyotish_calendar_language"
        ) || "ne";

    if (selector) {

        selector.value = savedLanguage;

        // भाषा परिवर्तन गर्ने मुख्य व्यवस्था
        selector.addEventListener("change", function () {

            const selectedLanguage = selector.value;

            if (!TEXT[selectedLanguage]) return;

            localStorage.setItem(
                "nepaliJyotish_calendar_language",
                selectedLanguage
            );

            applyLanguage(selectedLanguage);

            document.dispatchEvent(
                new CustomEvent("jyotishLanguageChanged", {
                    detail: {
                        type: "calendar",
                        language: selectedLanguage
                    }
                })
            );

        });
    }

    if (el("previousBSMonth")) {
        el("previousBSMonth").addEventListener(
            "click",
            () => changeMonth(-1)
        );
    }

    if (el("nextBSMonth")) {
        el("nextBSMonth").addEventListener(
            "click",
            () => changeMonth(1)
        );
    }

    if (el("convertADDate")) {
        el("convertADDate").addEventListener(
            "click",
            convertDate
        );
    }

    document.addEventListener(
        "jyotishLanguageChanged",
        function (event) {

            if (
                event.detail &&
                event.detail.type === "calendar" &&
                event.detail.language !== currentLanguage
            ) {
                applyLanguage(event.detail.language);
            }

        }
    );

    applyLanguage(savedLanguage);
    }
