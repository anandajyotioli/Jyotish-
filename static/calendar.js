/* ==========================================
   NEPALI JYOTISH
   NEPALI CALENDAR ENGINE
   Four Language Support
   Nepali / Hindi / English / Sanskrit
========================================== */

(function () {
    "use strict";

    const API = "/api/calendar";

    let currentYear = null;
    let currentMonth = null;
    let currentLanguage = "ne";
    let todayAD = null;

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

    const TEXT = {
        ne: {
            title: "नेपाली पात्रो",
            today: "आजको नेपाली मिति",
            previous: "‹ अघिल्लो",
            next: "अर्को ›",
            convertTitle: "अंग्रेजी मितिबाट नेपाली मिति",
            dateLabel: "अंग्रेजी मिति छान्नुहोस्",
            convert: "नेपाली मिति निकाल्नुहोस्",
            loading: "लोड हुँदैछ...",
            error: "पात्रो लोड गर्न समस्या भयो। फेरि प्रयास गर्नुहोस्।",
            selectDate: "कृपया अंग्रेजी मिति छान्नुहोस्।",
            converting: "मिति रूपान्तरण हुँदैछ..."
        },
        hi: {
            title: "नेपाली पंचांग",
            today: "आज की नेपाली तिथि",
            previous: "‹ पिछला",
            next: "अगला ›",
            convertTitle: "अंग्रेजी तिथि से नेपाली तिथि",
            dateLabel: "अंग्रेजी तिथि चुनें",
            convert: "नेपाली तिथि निकालें",
            loading: "लोड हो रहा है...",
            error: "पंचांग लोड करने में समस्या हुई। पुनः प्रयास करें।",
            selectDate: "कृपया अंग्रेजी तिथि चुनें।",
            converting: "तिथि परिवर्तित हो रही है..."
        },
        en: {
            title: "Nepali Calendar",
            today: "Today's Nepali Date",
            previous: "‹ Previous",
            next: "Next ›",
            convertTitle: "Convert English Date to Nepali Date",
            dateLabel: "Select English Date",
            convert: "Convert to Nepali Date",
            loading: "Loading...",
            error: "Unable to load calendar. Please try again.",
            selectDate: "Please select an English date.",
            converting: "Converting date..."
        },
        sa: {
            title: "नेपाली पञ्चाङ्गम्",
            today: "अद्यतन नेपाली तिथिः",
            previous: "‹ पूर्वमासः",
            next: "अग्रिममासः ›",
            convertTitle: "आङ्ग्लतिथेः नेपालीतिथौ परिवर्तनम्",
            dateLabel: "आङ्ग्लतिथिं चिनुत",
            convert: "नेपालीतिथिं ज्ञातुम्",
            loading: "अधुना लोड् भवति...",
            error: "पञ्चाङ्गं लोड् कर्तुं समस्या जाता।",
            selectDate: "कृपया आङ्ग्लतिथिं चिनुत।",
            converting: "तिथिपरिवर्तनं क्रियते..."
        }
    };

    const NE_DIGITS = "०१२३४५६७८९";
    const EN_DIGITS = "0123456789";


    /* ======================================
       BASIC HELPERS
    ====================================== */

    function getElement(id) {
        return document.getElementById(id);
    }

    function getValue(obj, keys) {
        if (!obj || typeof obj !== "object") return null;

        for (const key of keys) {
            if (
                obj[key] !== undefined &&
                obj[key] !== null &&
                obj[key] !== ""
            ) {
                return obj[key];
            }
        }

        return null;
    }

    function convertDigits(value) {
        let text = String(value ?? "");

        if (currentLanguage === "ne" ||
            currentLanguage === "sa") {

            return text.replace(/[0-9]/g, digit =>
                NE_DIGITS[Number(digit)]
            );
        }

        return text.replace(/[०-९]/g, digit =>
            EN_DIGITS[NE_DIGITS.indexOf(digit)]
        );
    }

    function formatMonth(monthNumber) {
        const index = Number(monthNumber) - 1;

        if (index < 0 || index > 11) return "";

        return MONTHS[currentLanguage][index];
    }

    function getMonthName(data) {
        const month = getValue(data, [
            "month",
            "bs_month",
            "month_number"
        ]);

        if (month !== null) {
            const name = formatMonth(month);
            if (name) return name;
        }

        return getValue(data, [
            "month_name",
            "month_name_ne",
            "bs_month_name"
        ]) || "";
    }

    function translateMonthText(value) {
        let text = String(value ?? "");

        const original = MONTHS.ne;
        const english = MONTHS.en;

        for (let i = 0; i < 12; i++) {

            const names = [
                original[i],
                english[i]
            ];

            names.forEach(name => {

                if (!name) return;

                text = text.replace(
                    new RegExp(name, "gi"),
                    MONTHS[currentLanguage][i]
                );

            });
        }

        return convertDigits(text);
    }

    async function getJSON(url) {
        const response = await fetch(url, {
            method: "GET",
            headers: {
                "Accept": "application/json"
            },
            cache: "no-store"
        });

        if (!response.ok) {
            throw new Error("HTTP " + response.status);
        }

        const data = await response.json();

        if (data.success === false) {
            throw new Error(data.error || "API error");
        }

        return data;
    }


    /* ======================================
       LANGUAGE SYSTEM
    ====================================== */

    function applyCalendarLanguage(language) {

        if (!TEXT[language]) return;

        currentLanguage = language;

        const words = TEXT[language];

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

        if (title) title.textContent = words.title;

        if (todayLabel) {
            todayLabel.textContent = words.today;
        }

        if (converterTitle) {
            converterTitle.textContent = words.convertTitle;
        }

        if (dateLabel) {
            dateLabel.textContent = words.dateLabel;
        }

        if (getElement("previousBSMonth")) {
            getElement("previousBSMonth").textContent =
                words.previous;
        }

        if (getElement("nextBSMonth")) {
            getElement("nextBSMonth").textContent =
                words.next;
        }

        if (getElement("convertADDate")) {
            getElement("convertADDate").textContent =
                words.convert;
        }

        const weekdayCells = document.querySelectorAll(
            ".bs-calendar-table thead th"
        );

        weekdayCells.forEach((cell, index) => {
            if (WEEKDAYS[language][index]) {
                cell.textContent =
                    WEEKDAYS[language][index];
            }
        });

        if (currentYear && currentMonth) {
            loadMonth(currentYear, currentMonth);
        }

        if (getElement("calendarTodayBS")) {
            loadToday();
        }
    }


    /* ======================================
       TODAY'S DATE
    ====================================== */

    async function loadToday() {

        const bsElement = getElement("calendarTodayBS");
        const adElement = getElement("calendarTodayAD");

        if (!bsElement || !adElement) return;

        bsElement.textContent = TEXT[currentLanguage].loading;

        try {

            const data = await getJSON(API + "/today");

            const bsDate = getValue(data, [
                "bs_date",
                "today_bs",
                "nepali_date"
            ]);

            const adDate = getValue(data, [
                "ad_date",
                "today_ad",
                "english_date"
            ]);

            const year = getValue(data, [
                "year",
                "bs_year"
            ]);

            const month = getValue(data, [
                "month",
                "bs_month"
            ]);

            const day = getValue(data, [
                "day",
                "bs_day"
            ]);

            if (year && month) {
                currentYear = Number(year);
                currentMonth = Number(month);
            }

            todayAD = adDate || null;

            if (bsDate) {
                bsElement.textContent =
                    translateMonthText(bsDate);
            } else if (year && month && day) {
                bsElement.textContent =
                    convertDigits(year) + " / " +
                    formatMonth(month) + " / " +
                    convertDigits(day);
            } else {
                bsElement.textContent =
                    "BS date unavailable";
            }

            adElement.textContent = adDate
                ? translateMonthText(adDate)
                : "";

            if (currentYear && currentMonth) {
                await loadMonth(currentYear, currentMonth);
            }

        } catch (error) {

            console.error("Calendar today error:", error);

            bsElement.textContent =
                TEXT[currentLanguage].error;

        }
    }


    /* ======================================
       MONTH CALENDAR
    ====================================== */

    async function loadMonth(year, month) {

        const body = getElement("bsCalendarBody");
        const title = getElement("calendarMonthTitle");
        const status = getElement("calendarStatus");

        if (!body || !title) return;

        body.innerHTML = "";

        if (status) {
            status.textContent = TEXT[currentLanguage].loading;
        }

        try {

            const url =
                API + "/month?year=" +
                encodeURIComponent(year) +
                "&month=" +
                encodeURIComponent(month);

            const data = await getJSON(url);

            const monthName = getMonthName(data);

            const responseYear = getValue(data, [
                "year",
                "bs_year"
            ]) || year;

            title.textContent =
                (monthName || formatMonth(month)) +
                " " + convertDigits(responseYear);

            const weeks = data.weeks;

            if (!Array.isArray(weeks)) {
                throw new Error("Invalid calendar weeks");
            }

            weeks.forEach(week => {

                const row = document.createElement("tr");

                week.forEach(day => {

                    const cell = document.createElement("td");

                    if (!day) {
                        cell.className = "empty-day";
                        row.appendChild(cell);
                        return;
                    }

                    const dayNumber = getValue(day, [
                        "day",
                        "bs_day",
                        "date"
                    ]);

                    if (dayNumber === null) {
                        row.appendChild(cell);
                        return;
                    }

                    cell.textContent =
                        convertDigits(dayNumber);

                    const adDate = getValue(day, [
                        "ad_date",
                        "english_date"
                    ]);

                    if (adDate) {
                        cell.title = translateMonthText(adDate);
                    }

                    const isSaturday =
                        day.is_saturday === true ||
                        day.isSaturday === true;

                    if (isSaturday) {
                        cell.classList.add("saturday");
                    }

                    if (
                        todayAD &&
                        adDate &&
                        String(adDate) === String(todayAD)
                    ) {
                        cell.classList.add("today");
                    }

                    row.appendChild(cell);

                });

                body.appendChild(row);

            });

            if (status) {
                status.textContent = "";
            }

        } catch (error) {

            console.error("Calendar month error:", error);

            body.innerHTML = "";

            if (status) {
                status.textContent =
                    TEXT[currentLanguage].error;
            }

        }
    }


    /* ======================================
       MONTH NAVIGATION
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
       AD TO BS CONVERSION
    ====================================== */

    async function convertADDate() {

        const input = getElement("adDateInput");
        const result = getElement("convertedBSDate");

        if (!input || !result) return;

        const date = input.value;

        if (!date) {
            result.textContent =
                TEXT[currentLanguage].selectDate;
            return;
        }

        result.textContent =
            TEXT[currentLanguage].converting;

        try {

            const url =
                API + "/convert?ad_date=" +
                encodeURIComponent(date);

            const data = await getJSON(url);

            const bsDate = getValue(data, [
                "bs_date",
                "nepali_date",
                "result"
            ]);

            const year = getValue(data, [
                "year",
                "bs_year"
            ]);

            const month = getValue(data, [
                "month",
                "bs_month"
            ]);

            const day = getValue(data, [
                "day",
                "bs_day"
            ]);

            if (bsDate) {

                result.textContent =
                    translateMonthText(bsDate);

            } else if (year && month && day) {

                result.textContent =
                    convertDigits(year) + " / " +
                    formatMonth(month) + " / " +
                    convertDigits(day);

            } else {

                result.textContent =
                    TEXT[currentLanguage].error;

            }

        } catch (error) {

            console.error("Date conversion error:", error);

            result.textContent =
                TEXT[currentLanguage].error;

        }
    }


    /* ======================================
       INITIALIZATION
    ====================================== */

    function initializeCalendar() {

        const calendar = getElement("nepaliCalendar");

        if (!calendar) return;

        const languageSelector =
            getElement("calendarLanguage");

        const savedLanguage =
            localStorage.getItem(
                "nepaliJyotish_calendar_language"
            ) || "ne";

        if (languageSelector) {

            languageSelector.value = savedLanguage;

            languageSelector.addEventListener(
                "change",
                function () {
                    applyCalendarLanguage(this.value);
                }
            );

        }

        const previousButton =
            getElement("previousBSMonth");

        const nextButton =
            getElement("nextBSMonth");

        const convertButton =
            getElement("convertADDate");

        if (previousButton) {
            previousButton.addEventListener(
                "click",
                () => changeMonth(-1)
            );
        }

        if (nextButton) {
            nextButton.addEventListener(
                "click",
                () => changeMonth(1)
            );
        }

        if (convertButton) {
            convertButton.addEventListener(
                "click",
                convertADDate
            );
        }

        document.addEventListener(
            "jyotishLanguageChanged",
            function (event) {

                if (
                    event.detail &&
                    event.detail.type === "calendar"
                ) {
                    applyCalendarLanguage(
                        event.detail.language
                    );
                }

            }
        );

        applyCalendarLanguage(savedLanguage);

        loadToday();
    }


    if (document.readyState === "loading") {

        document.addEventListener(
            "DOMContentLoaded",
            initializeCalendar
        );

    } else {

        initializeCalendar();

    }

})();
