/* ==========================================
   NEPALI JYOTISH
   COMPLETE MULTILINGUAL CALENDAR ENGINE

   Languages:
   NE - Nepali
   HI - Hindi
   EN - English
   SA - Sanskrit

   API:
   /api/calendar/today
   /api/calendar/month
   /api/calendar/convert

   Verified calendar limit: BS 2083
========================================== */

(function () {
    "use strict";

    const API = "/api/calendar";
    const MAX_YEAR = 2083;

    let currentYear = 0;
    let currentMonth = 0;
    let currentLanguage = "ne";
    let todayAD = "";
    let calendarPlace = null;
    let currentPanchangaDate = "";

    const STORAGE_KEY =
        "nepaliJyotish_calendar_language";

    const NE_DIGITS = "०१२३४५६७८९";
    const EN_DIGITS = "0123456789";


    /* ======================================
       MONTH NAMES
    ====================================== */

    const MONTHS = {

        ne: [
            "बैशाख", "जेठ", "असार", "साउन",
            "भदौ", "असोज", "कात्तिक", "मंसिर",
            "पुस", "माघ", "फागुन", "चैत"
        ],

        hi: [
            "बैशाख", "ज्येष्ठ", "आषाढ़", "श्रावण",
            "भाद्रपद", "आश्विन", "कार्तिक", "मार्गशीर्ष",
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


    /* ======================================
       WEEKDAYS
    ====================================== */

    const WEEKDAYS = {

        ne: [
            "आइत", "सोम", "मङ्गल", "बुध",
            "बिही", "शुक्र", "शनि"
        ],

        hi: [
            "रवि", "सोम", "मंगल", "बुध",
            "गुरु", "शुक्र", "शनि"
        ],

        en: [
            "Sun", "Mon", "Tue", "Wed",
            "Thu", "Fri", "Sat"
        ],

        sa: [
            "रविः", "सोमः", "मङ्गलः", "बुधः",
            "गुरुः", "शुक्रः", "शनिः"
        ]

    };


    const WEEKDAY_FULL = {

        ne: [
            "आइतबार", "सोमबार", "मङ्गलबार",
            "बुधबार", "बिहीबार", "शुक्रबार", "शनिबार"
        ],

        hi: [
            "रविवार", "सोमवार", "मंगलवार",
            "बुधवार", "गुरुवार", "शुक्रवार", "शनिवार"
        ],

        en: [
            "Sunday", "Monday", "Tuesday",
            "Wednesday", "Thursday", "Friday", "Saturday"
        ],

        sa: [
            "रविवासरः", "सोमवासरः", "मङ्गलवासरः",
            "बुधवासरः", "गुरुवासरः", "शुक्रवासरः", "शनिवासरः"
        ]

    };


    /* ======================================
       ALL PAGE TRANSLATIONS
    ====================================== */

    const TEXT = {

        ne: {
            pageTitle: "नेपाली पात्रो | नेपाली ज्योतिष",
            brand: "नेपाली ज्योतिष",
            brandSubtitle: "नेपाली पात्रो तथा वैदिक ज्योतिष",
            navCalendar: "नेपाली पात्रो",
            navJyotish: "ज्योतिष / जन्मकुण्डली",
            languageLabel: "भाषा",

            welcomeTitle: "नेपाली पात्रो",
            welcomeDescription:
                "विक्रम संवत् अनुसार नेपाली मिति र मासिक पात्रो।",

            calendarTitle: "नेपाली पात्रो",
            todayLabel: "आजको नेपाली मिति",

            previousMonth: "अघिल्लो महिना",
            nextMonth: "अर्को महिना",

            converterTitle:
                "अङ्ग्रेजी मितिलाई नेपाली मितिमा बदल्नुहोस्",

            dateLabel: "अङ्ग्रेजी मिति छान्नुहोस्",
            convertButton: "नेपाली मिति निकाल्नुहोस्",

            informationTitle: "नेपाली पात्रोबारे",

            informationText1:
                "यो पात्रो विक्रम संवत् र उपलब्ध पात्रो तथ्याङ्कमा आधारित छ। हाल प्रमाणित गरिएको मिति दायरा वि.सं. २०८३ सम्म हो।",

            informationText2:
                "भविष्यका वर्षका अप्रमाणित मितिलाई सही पात्रो भनेर प्रस्तुत गरिने छैन।",

            footerTitle: "नेपाली ज्योतिष © 2026",
            footerDescription: "नेपाली पात्रो तथा ज्योतिषीय जानकारी।",

            loading: "लोड हुँदैछ...",
            monthLoading: "महिना लोड हुँदैछ...",
            calendarError: "पात्रो लोड गर्न समस्या भयो।",
            dateError: "मिति रूपान्तरण गर्न सकिएन।",
            selectDate: "कृपया मिति छान्नुहोस्।",
            converting: "मिति रूपान्तरण हुँदैछ...",
            adPrefix: "अङ्ग्रेजी मिति: ",
            futureLimit: "२०८४ साल वा त्यसपछिको प्रमाणित पात्रो उपलब्ध छैन।",
            previousLimit: "यसअघि देखाउन उपलब्ध पात्रो छैन।"
        },


        hi: {
            pageTitle: "नेपाली पंचांग | नेपाली ज्योतिष",
            brand: "नेपाली ज्योतिष",
            brandSubtitle: "नेपाली पंचांग तथा वैदिक ज्योतिष",
            navCalendar: "नेपाली पंचांग",
            navJyotish: "ज्योतिष / जन्मकुंडली",
            languageLabel: "भाषा",

            welcomeTitle: "नेपाली पंचांग",
            welcomeDescription:
                "विक्रम संवत के अनुसार नेपाली तिथि और मासिक पंचांग।",

            calendarTitle: "नेपाली पंचांग",
            todayLabel: "आज की नेपाली तिथि",

            previousMonth: "पिछला महीना",
            nextMonth: "अगला महीना",

            converterTitle:
                "अंग्रेजी तिथि को नेपाली तिथि में बदलें",

            dateLabel: "अंग्रेजी तिथि चुनें",
            convertButton: "नेपाली तिथि प्राप्त करें",

            informationTitle: "नेपाली पंचांग के बारे में",

            informationText1:
                "यह पंचांग विक्रम संवत और उपलब्ध पंचांग आंकड़ों पर आधारित है। वर्तमान में प्रमाणित तिथि सीमा विक्रम संवत 2083 तक है।",

            informationText2:
                "भविष्य के अप्रमाणित वर्षों की तिथियों को सही पंचांग के रूप में प्रस्तुत नहीं किया जाएगा।",

            footerTitle: "नेपाली ज्योतिष © 2026",
            footerDescription: "नेपाली पंचांग और ज्योतिषीय जानकारी।",

            loading: "लोड हो रहा है...",
            monthLoading: "महीना लोड हो रहा है...",
            calendarError: "पंचांग लोड करने में समस्या हुई।",
            dateError: "तिथि परिवर्तित नहीं हो सकी।",
            selectDate: "कृपया तिथि चुनें।",
            converting: "तिथि परिवर्तित हो रही है...",
            adPrefix: "अंग्रेजी तिथि: ",
            futureLimit: "विक्रम संवत 2084 या उसके बाद का प्रमाणित पंचांग उपलब्ध नहीं है।",
            previousLimit: "इससे पहले का पंचांग उपलब्ध नहीं है।"
        },


        en: {
            pageTitle: "Nepali Calendar | Nepali Jyotish",
            brand: "Nepali Jyotish",
            brandSubtitle: "Nepali Calendar and Vedic Astrology",
            navCalendar: "Nepali Calendar",
            navJyotish: "Astrology / Birth Chart",
            languageLabel: "Language",

            welcomeTitle: "Nepali Calendar",
            welcomeDescription:
                "Nepali dates and monthly calendar according to Bikram Sambat.",

            calendarTitle: "Nepali Calendar",
            todayLabel: "Today's Nepali Date",

            previousMonth: "Previous Month",
            nextMonth: "Next Month",

            converterTitle:
                "Convert English Date to Nepali Date",

            dateLabel: "Select English Date",
            convertButton: "Convert to Nepali Date",

            informationTitle: "About Nepali Calendar",

            informationText1:
                "This calendar is based on Bikram Sambat and available calendar data. The currently verified date range extends through BS 2083.",

            informationText2:
                "Unverified future dates will not be presented as accurate calendar data.",

            footerTitle: "Nepali Jyotish © 2026",
            footerDescription: "Nepali calendar and astrological information.",

            loading: "Loading...",
            monthLoading: "Loading month...",
            calendarError: "Unable to load calendar.",
            dateError: "Unable to convert date.",
            selectDate: "Please select a date.",
            converting: "Converting date...",
            adPrefix: "AD Date: ",
            futureLimit: "Verified calendar data for BS 2084 and later is not available.",
            previousLimit: "No earlier calendar data is available."
        },


        sa: {
            pageTitle: "नेपाली पञ्चाङ्गम् | नेपाली ज्योतिषम्",
            brand: "नेपाली ज्योतिषम्",
            brandSubtitle: "नेपाली पञ्चाङ्गम् तथा वैदिकज्योतिषम्",
            navCalendar: "नेपाली पञ्चाङ्गम्",
            navJyotish: "ज्योतिषम् / जन्मकुण्डली",
            languageLabel: "भाषा",

            welcomeTitle: "नेपाली पञ्चाङ्गम्",
            welcomeDescription:
                "विक्रमसंवत् अनुसारं नेपालीतिथिः मासिकपञ्चाङ्गं च।",

            calendarTitle: "नेपाली पञ्चाङ्गम्",
            todayLabel: "अद्यतननेपालीतिथिः",

            previousMonth: "पूर्वमासः",
            nextMonth: "अग्रिममासः",

            converterTitle:
                "आङ्ग्लतिथेः नेपालीतिथौ परिवर्तनम्",

            dateLabel: "आङ्ग्लतिथिं चिनुत",
            convertButton: "नेपालीतिथिं ज्ञातुम्",

            informationTitle: "नेपालीपञ्चाङ्गविषये",

            informationText1:
                "इदं पञ्चाङ्गं विक्रमसंवत् तथा उपलब्धपञ्चाङ्गदत्तांशाधारितम् अस्ति। सम्प्रति प्रमाणिततिथिसीमा विक्रमसंवत् २०८३ पर्यन्तम् अस्ति।",

            informationText2:
                "अप्रमाणितभविष्यत्कालीनतिथयः प्रमाणिताः इति न प्रदर्श्यन्ते।",

            footerTitle: "नेपाली ज्योतिषम् © 2026",
            footerDescription: "नेपालीपञ्चाङ्गम् तथा ज्योतिषीयज्ञानम्।",

            loading: "लोड् भवति...",
            monthLoading: "मासः लोड् भवति...",
            calendarError: "पञ्चाङ्गं लोड् कर्तुं समस्या जाता।",
            dateError: "तिथिपरिवर्तनं कर्तुं न शक्यते।",
            selectDate: "कृपया तिथिं चिनुत।",
            converting: "तिथिपरिवर्तनं क्रियते...",
            adPrefix: "आङ्ग्लतिथिः: ",
            futureLimit: "विक्रमसंवत् २०८४ ततः परस्य प्रमाणितं पञ्चाङ्गं उपलब्धं नास्ति।",
            previousLimit: "पूर्वतनं पञ्चाङ्गं उपलब्धं नास्ति।"
        }

    };


    /* ======================================
       HELPERS
    ====================================== */

    function el(id) {
        return document.getElementById(id);
    }


    function translateDigits(value) {

        let text = String(value ?? "");

        if (
            currentLanguage === "ne" ||
            currentLanguage === "sa"
        ) {
            return text.replace(/[0-9]/g, function (digit) {
                return NE_DIGITS[Number(digit)];
            });
        }

        if (currentLanguage === "hi") {
            return text.replace(/[0-9]/g, function (digit) {
                return NE_DIGITS[Number(digit)];
            });
        }

        return text.replace(/[०-९]/g, function (digit) {
            return EN_DIGITS[NE_DIGITS.indexOf(digit)];
        });
    }


    function getMonthName(month) {

        const index = Number(month) - 1;

        return MONTHS[currentLanguage][index] || "";
    }


    function getWeekday(englishName) {

        const englishDays = [
            "Sunday", "Monday", "Tuesday",
            "Wednesday", "Thursday", "Friday", "Saturday"
        ];

        const index = englishDays.indexOf(englishName);

        if (index < 0) return englishName || "";

        return WEEKDAY_FULL[currentLanguage][index];
    }


    function getDateText(date) {

        if (!date) return "";

        const year = translateDigits(date.year);
        const day = translateDigits(date.day);
        const month = getMonthName(date.month);

        if (currentLanguage === "en") {
            return (
                year + "/" +
                String(date.month).padStart(2, "0") + "/" +
                String(date.day).padStart(2, "0")
            );
        }

        if (currentLanguage === "ne") {
            return year + " " + month + " " + day + " गते";
        }

        if (currentLanguage === "hi") {
            return year + " " + month + " " + day;
        }

        return year + " " + month + " " + day;
    }


    async function fetchAPI(url) {

        const response = await fetch(url, {
            headers: {
                "Accept": "application/json"
            },
            cache: "no-store"
        });

        const data = await response.json();

        if (!response.ok || data.success === false) {
            throw new Error(
                data.error || "API request failed"
            );
        }

        return data;
    }


    /* ======================================
       TRANSLATE ALL STATIC HTML
    ====================================== */

    function translatePage() {

        const t = TEXT[currentLanguage];

        document.documentElement.lang = currentLanguage;

        document.title = t.pageTitle;

        document.querySelectorAll("[data-i18n]").forEach(function (node) {

            const key = node.getAttribute("data-i18n");

            if (t[key] !== undefined) {
                node.textContent = t[key];
            }

        });


        document.querySelectorAll("[data-i18n-aria]").forEach(function (node) {

            const key = node.getAttribute("data-i18n-aria");

            if (t[key] !== undefined) {
                node.setAttribute("aria-label", t[key]);
            }

        });


        const weekdayContainer = el("calendarWeekdays");

        if (weekdayContainer) {

            weekdayContainer.innerHTML = "";

            WEEKDAYS[currentLanguage].forEach(function (day) {

                const th = document.createElement("th");

                th.textContent = day;

                weekdayContainer.appendChild(th);

            });

        }


        if (el("calendarTodayBS")) {
            el("calendarTodayBS").textContent = t.loading;
        }

        if (el("calendarStatus")) {
            el("calendarStatus").textContent = "";
        }

    }


    /* ======================================
       LANGUAGE CHANGE
    ====================================== */

    function changeLanguage(language) {

        if (!TEXT[language]) {
            language = "ne";
        }

        currentLanguage = language;

        localStorage.setItem(STORAGE_KEY, language);

        translatePage();

        // Re-render dynamic API content in selected language
        if (currentYear && currentMonth) {
            loadMonth(currentYear, currentMonth);
        }

        if (todayAD && currentYear) {
            updateTodayDisplay();
        }

        if (el("convertedBSDate")) {
            el("convertedBSDate").textContent = "";
        }

        document.dispatchEvent(
            new CustomEvent("jyotishLanguageChanged", {
                detail: {
                    type: "calendar",
                    language: language
                }
            })
        );

    }


    /* ======================================
       TODAY DISPLAY
    ====================================== */

    let todayBS = null;


    function updateTodayDisplay() {

        if (!todayBS) return;

        if (el("calendarTodayBS")) {
            el("calendarTodayBS").textContent =
                getDateText(todayBS);
        }

        if (el("calendarTodayAD")) {
            el("calendarTodayAD").textContent =
                TEXT[currentLanguage].adPrefix +
                todayAD;
        }

    }


    async function loadToday() {

        try {

            const data = await fetchAPI(API + "/today");

            todayBS = data.bs_date;

            if (!todayBS || !todayBS.year || !todayBS.month) {
                throw new Error("Invalid BS date response");
            }

            currentYear = Number(todayBS.year);
            currentMonth = Number(todayBS.month);

            todayAD = data.ad_date || "";

            updateTodayDisplay();

            updateNavigation();

            await loadMonth(currentYear, currentMonth);

        // आजको पञ्चाङ्ग स्वतः देखाउने
        if (todayAD) {
            await showCalendarPanchanga(todayAD, true);
        }

        } catch (error) {

            console.error("Today API error:", error);

            if (el("calendarTodayBS")) {
                el("calendarTodayBS").textContent =
                    TEXT[currentLanguage].calendarError;
            }

        }

    }


    /* ======================================
       MONTH NAVIGATION BUTTONS
    ====================================== */

    function updateNavigation() {

        const previous = el("previousBSMonth");
        const next = el("nextBSMonth");

        if (next) {
            next.disabled = (
                currentYear >= MAX_YEAR &&
                currentMonth >= 12
            );
        }

        if (previous) {
            previous.disabled = false;
        }

    }


    /* ======================================
       LOAD MONTH
    ====================================== */



    async function calendarLocationJSON(url) {
        const response = await fetch(url);
        const payload = await response.json();
        if (!response.ok || !payload.success || !Array.isArray(payload.results)) {
            throw new Error(payload.error || "स्थानको सूची प्राप्त भएन।");
        }
        return payload.results;
    }

    async function initCalendarLocation() {
        const province = el("calendarProvince");
        const district = el("calendarDistrict");
        const local = el("calendarLocalLevel");
        const status = el("calendarLocationStatus");

    async function refreshCalendarLocationView() {
        if (currentYear && currentMonth) {
            await loadMonth(currentYear, currentMonth);
        }
        if (currentPanchangaDate) {
            await showCalendarPanchanga(currentPanchangaDate, true);
        }
    }

    if (!province || !district || !local) return;

        function fill(select, placeholder, items) {
            select.innerHTML = "";
            const first = document.createElement("option");
            first.value = "";
            first.textContent = placeholder;
            select.appendChild(first);
            items.forEach(item => {
                const option = document.createElement("option");
                option.value = item.code;
                option.textContent = item.name_ne || item.name_en || item.code;
                select.appendChild(option);
            });
            select.disabled = items.length === 0;
        }

        try {
            fill(province, "प्रदेश छान्नुहोस्",
                await calendarLocationJSON("/api/nepal/provinces"));

            province.addEventListener("change", async function () {
                calendarPlace = null;
            refreshCalendarLocationView();
                district.disabled = true;
                local.disabled = true;
                fill(district, "जिल्ला छान्नुहोस्", []);
                fill(local, "पहिले जिल्ला छान्नुहोस्", []);
                if (!this.value) return;

                try {
                    const rows = await calendarLocationJSON(
                        "/api/nepal/districts?province_code=" +
                        encodeURIComponent(this.value)
                    );
                    fill(district, "जिल्ला छान्नुहोस्", rows);
                } catch (error) {
                    status.textContent = error.message;
                }
            });

            district.addEventListener("change", async function () {
                calendarPlace = null;
            refreshCalendarLocationView();
                local.disabled = true;
                fill(local, "स्थानीय तह छान्नुहोस्", []);
                if (!this.value) return;

                try {
                    const rows = await calendarLocationJSON(
                        "/api/nepal/local-levels?province_code=" +
                        encodeURIComponent(province.value) +
                        "&district_code=" + encodeURIComponent(this.value)
                    );

                    local.innerHTML = "";
                    const first = document.createElement("option");
                    first.value = "";
                    first.textContent = "स्थानीय तह छान्नुहोस्";
                    local.appendChild(first);

                    rows.forEach(item => {
                        const option = document.createElement("option");
                        option.value = item.code;
                        option.textContent =
                            (item.name_ne || item.name_en || item.code) +
                            (item.type_ne ? " (" + item.type_ne + ")" : "");
                        option.dataset.lat = item.latitude == null ? "" : item.latitude;
                        option.dataset.lon = item.longitude == null ? "" : item.longitude;
                        option.dataset.available = item.coordinates_available ? "yes" : "no";
                        option.dataset.name = item.name_ne || item.name_en || "";
                        option.dataset.district = item.district_name_ne || item.district_name_en || "";
                        option.dataset.districtCode = item.district_code || "";
                        option.dataset.province = item.province_ne || "";
                        local.appendChild(option);
                    });
                    local.disabled = rows.length === 0;
                } catch (error) {
                    status.textContent = error.message;
                }
            });

            local.addEventListener("change", function () {
                const option = this.options[this.selectedIndex];
                if (!option || !option.value) {
                    calendarPlace = null;
                refreshCalendarLocationView();
                    return;
                }

                const lat = Number(option.dataset.lat);
                const lon = Number(option.dataset.lon);
                const available = option.dataset.available === "yes" &&
                    Number.isFinite(lat) && Number.isFinite(lon);

                calendarPlace = {
                    name: option.dataset.name,
                    district: option.dataset.district,
                    districtCode: option.dataset.districtCode,
                    province: option.dataset.province,
                    lat: lat,
                    lon: lon,
                    timezone: "Asia/Kathmandu",
                    coordinatesAvailable: available
                };

                status.textContent = available
                    ? "स्थान चयन भयो: " + calendarPlace.name +
                      " — स्थानीय तहको प्रतिनिधि निर्देशाङ्क प्रयोग हुनेछ।"
                    : "यस स्थानीय तहको निर्देशाङ्क उपलब्ध छैन; पञ्चाङ्ग गणना गर्न सकिँदैन।";

                refreshCalendarLocationView();
            });
        } catch (error) {
            status.textContent = "स्थान सूची लोड भएन: " + error.message;
        }
    }

    function syncCalendarSelectedDate(date) {
    document.querySelectorAll(
        "#bsCalendarBody .calendar-day-button.selected, #bsCalendarBody td.selected"
    ).forEach(function (node) {
        node.classList.remove("selected");
    });

    document.querySelectorAll(
        "#bsCalendarBody .calendar-day-button[data-calendar-date]"
    ).forEach(function (button) {
        if (button.dataset.calendarDate === date) {
            button.classList.add("selected");
            const cell = button.closest("td");
            if (cell) cell.classList.add("selected");
        }
    });
}

async function showCalendarPanchanga(date, autoLoad = false) {
        const panel = el("calendarPanchangaPanel");
        const title = el("calendarPanchangaTitle");
        const status = el("calendarPanchangaStatus");
        const result = el("calendarPanchangaResult");

        if (!panel || !status || !result) return;

        panel.hidden = false;
        currentPanchangaDate = date;
    syncCalendarSelectedDate(date);
        title.textContent = "दैनिक पञ्चाङ्ग: " + date;
        status.textContent = "पञ्चाङ्ग गणना हुँदैछ...";
        result.textContent = "";

        if (!autoLoad) {
            panel.scrollIntoView({ behavior: "smooth", block: "start" });
        }

        try {
            const place = calendarPlace || {
                name: "काठमाडौं",
                lat: 27.7172,
                lon: 85.3240,
                timezone: "Asia/Kathmandu",
                coordinatesAvailable: true
            };

            if (!place.coordinatesAvailable ||
                !Number.isFinite(place.lat) ||
                !Number.isFinite(place.lon)) {
                throw new Error("चयन गरिएको स्थानीय तहको निर्देशाङ्क उपलब्ध छैन।");
            }

            const locationLabel = el("calendarPanchangaLocation");
            if (locationLabel) {
                locationLabel.textContent = calendarPlace
                    ? "स्थान: " + [place.name, place.district, place.province]
                        .filter(Boolean).join(", ") +
                      " (स्थानीय तहको प्रतिनिधि निर्देशाङ्क)"
                    : "स्थान: काठमाडौं (प्रतिनिधि निर्देशाङ्क)";
            }

            const params = new URLSearchParams({
                date: date,
                lat: String(place.lat),
                lon: String(place.lon),
                timezone: place.timezone || "Asia/Kathmandu"
            });

            const response = await fetch(
                "/api/calendar/panchanga?" + params.toString()
            );
            const payload = await response.json();

            if (!response.ok || !payload.success || !payload.panchanga) {
                throw new Error(payload.error || "पञ्चाङ्ग उपलब्ध भएन");
            }

            const data = payload.panchanga;
            const rows = [
                ["बार", data.weekday],
                ["तिथि", data.tithi && data.tithi.name],
                ["पक्ष", data.tithi && data.tithi.paksha],
                ["नक्षत्र", data.nakshatra && data.nakshatra.name],
                ["पाद", data.nakshatra && data.nakshatra.pada],
                ["योग", data.yoga && data.yoga.name],
                ["करण", data.karana && data.karana.name],
                ["सूर्योदय", data.sunrise],
                ["सूर्यास्त", data.sunset]
            ];

            rows.forEach(function (item) {
                if (item[1] === undefined || item[1] === null) return;
                const p = document.createElement("p");
                p.textContent = item[0] + ": " + item[1];
                result.appendChild(p);
            });

            // सोही दिनका पर्व तथा बिदा पञ्चाङ्गमै देखाउने
            const dateButton = Array.from(
                document.querySelectorAll(".calendar-day-button")
            ).find(function (button) {
                return button.dataset.calendarDate === date;
            });

            if (dateButton) {
                const year = dateButton.dataset.bsYear;
                const month = dateButton.dataset.bsMonth;
                const day = Number(dateButton.dataset.bsDay);

                const eventData = await fetchAPI(
                    "/api/calendar-events/?year=" +
                    encodeURIComponent(year) +
                    "&month=" + encodeURIComponent(month) +
                    (calendarPlace && calendarPlace.districtCode
                        ? "&district_code=" + encodeURIComponent(calendarPlace.districtCode)
                        : "")
                );

                const events = (eventData.events || []).filter(function (event) {
                    const sm = Number(event.month);
                    const sd = Number(event.day);
                    const em = Number(event.end_month || event.month);
                    const ed = Number(event.end_day || event.day);
                    const cm = Number(month);

                    return (cm > sm || (cm === sm && day >= sd)) &&
                           (cm < em || (cm === em && day <= ed));
                });

                const heading = document.createElement("h4");
                heading.textContent = "यस दिनका पर्व तथा विशेष दिन";
                result.appendChild(heading);

                if (events.length) {
                    events.forEach(function (event) {
                        const line = document.createElement("p");
                        const name = event.name_ne || event.name_en || "कार्यक्रम";
                        let type = event.type || "";
                        let label = "विशेष दिवस";
                        let colorClass = "observance";

                        if (type === "public_holiday") {
                            label = "सार्वजनिक बिदा";
                            colorClass = "holiday";
                        } else if (type === "festival") {
                            label = "मुख्य पर्व";
                            colorClass = "festival";
                        } else if (type === "regional_holiday") {
                            label = "क्षेत्रीय बिदा";
                            colorClass = "regional";
                        } else if (type === "employee_only") {
                            label = "कर्मचारी विशेष";
                            colorClass = "special";
                        } else if (type === "education_only") {
                            label = "शैक्षिक संस्था विशेष";
                            colorClass = "special";
                        } else if (type === "national_observance") {
                            label = "राष्ट्रिय दिवस (कार्यालय खुला)";
                            colorClass = "observance";
                        }

                        if (name.includes("व्रत")) {
                            label = "व्रत";
                            colorClass = "vrat";
                        }

                        line.className = "calendar-event-item " + colorClass;
                        const scope = Array.isArray(event.scope)
                ? event.scope.join(" / ")
                : (typeof event.scope === "string" ? event.scope.trim() : "");
            line.textContent = label + ": " + name +
                (scope ? " — लागू हुने क्षेत्र: " + scope : "");
                        result.appendChild(line);
                    });
                } else {
                    const empty = document.createElement("p");
                    empty.textContent = "आजका लागि सूचीकृत पर्व वा सार्वजनिक बिदा छैन।";
                    result.appendChild(empty);
                }
            }

            status.textContent = "गणना सफल भयो।";
        } catch (error) {
            status.textContent = error.message || "पञ्चाङ्ग निकाल्न सकिएन।";
        }
    }

    async function loadMonth(year, month) {
    const body = el("bsCalendarBody");
    const title = el("calendarMonthTitle");
    const status = el("calendarStatus");

    if (!body || !title) return;

    body.innerHTML = "";

    if (status) {
        status.textContent = TEXT[currentLanguage].monthLoading;
    }

    title.textContent = TEXT[currentLanguage].monthLoading;

    try {
        const url =
            API + "/month?year=" +
            encodeURIComponent(year) +
            "&month=" +
            encodeURIComponent(month);

        const data = await fetchAPI(url);

        if (!Array.isArray(data.weeks)) {
            throw new Error("Invalid calendar weeks");
        }

        const eventResponse = await fetchAPI(
            "/api/calendar-events/?year=" +
            encodeURIComponent(year) +
            "&month=" +
            encodeURIComponent(month) +
            (calendarPlace && calendarPlace.districtCode
                ? "&district_code=" + encodeURIComponent(calendarPlace.districtCode)
                : "")
        );

        const events = eventResponse.success
            ? eventResponse.events || []
            : [];

        function isEventOnDay(event, currentMonth, currentDay) {
            const start = [
                Number(event.month),
                Number(event.day)
            ];

            const end = [
                Number(event.end_month || event.month),
                Number(event.end_day || event.day)
            ];

            const current = [
                Number(currentMonth),
                Number(currentDay)
            ];

            const afterStart =
                current[0] > start[0] ||
                (current[0] === start[0] && current[1] >= start[1]);

            const beforeEnd =
                current[0] < end[0] ||
                (current[0] === end[0] && current[1] <= end[1]);

            return afterStart && beforeEnd;
        }

        title.textContent =
            getMonthName(data.month) + " " +
            translateDigits(data.year);

        data.weeks.forEach(function (week) {
            const row = document.createElement("tr");

            week.forEach(function (day) {
                const cell = document.createElement("td");

                if (!day) {
                    cell.className = "empty-day";
                    row.appendChild(cell);
                    return;
                }

                const number = Number(day.day);
                const dayButton = document.createElement("button");

                dayButton.type = "button";
                dayButton.className = "calendar-day-button";
                dayButton.textContent = translateDigits(number);
                dayButton.dataset.calendarDate = day.ad_date || "";
                dayButton.dataset.bsYear = String(year);
                dayButton.dataset.bsMonth = String(month);
                dayButton.dataset.bsDay = String(number);

                cell.appendChild(dayButton);

                if (day.is_saturday) {
                    cell.classList.add("saturday");
                }

                if (day.ad_date && day.ad_date === todayAD) {
                    cell.classList.add("today");
                }

                const dayEvents = events.filter(function (event) {
                    return isEventOnDay(event, month, number);
                });

                dayEvents.forEach(function (event) {
                    const name = event.name_ne || event.name_en || "";
                    const type = event.type || "";

                    if (type === "public_holiday") {
                        cell.classList.add("holiday");
                    } else if (type === "festival") {
                        cell.classList.add("festival");
                    } else if (type === "regional_holiday") {
                        cell.classList.add("regional");
                    } else if (
                        type === "employee_only" ||
                        type === "education_only"
                    ) {
                        cell.classList.add("special");
                    } else if (type === "national_observance") {
                        cell.classList.add("observance");
                    }

                    if (name.includes("व्रत")) {
                        cell.classList.add("vrat");
                    }
                });

                // Display every event category on the same date.
                const eventTypes = new Set();

                dayEvents.forEach(function (event) {
                    const type = event.type || "";
                    if (type === "public_holiday") eventTypes.add("holiday");
                    else if (type === "festival") eventTypes.add("festival");
                    else if (type === "regional_holiday") eventTypes.add("regional");
                    else if (type === "employee_only" || type === "education_only") {
                        eventTypes.add("special");
                    } else if (type === "national_observance") {
                        eventTypes.add("observance");
                    }

                    const name = event.name_ne || event.name_en || "";
                    if (name.includes("व्रत")) eventTypes.add("vrat");
                });

                if (eventTypes.size) {
                    const markers = document.createElement("div");
                    markers.className = "calendar-event-markers";
                    markers.setAttribute("aria-hidden", "true");

                    eventTypes.forEach(function (type) {
                        const dot = document.createElement("span");
                        dot.className = "calendar-event-dot " + type;
                        markers.appendChild(dot);
                    });

                    cell.appendChild(markers);
                }

                const weekday = getWeekday(day.weekday_en);
                const eventNames = dayEvents.map(function (event) {
                    return (event.name_ne || event.name_en) +
                        (event.scope ? " (" + event.scope + ")" : "");
                });

                cell.title =
                    weekday + " | " + day.ad_date +
                    (eventNames.length ? "\n" + eventNames.join("\n") : "");

                row.appendChild(cell);
            });

            body.appendChild(row);
        });

        if (status) {
            status.textContent = "";
        }

        updateNavigation();

    } catch (error) {
        console.error("Month API error:", error);

        body.innerHTML = "";

        if (status) {
            status.textContent =
                error.message && error.message.includes("२०८४")
                    ? TEXT[currentLanguage].futureLimit
                    : TEXT[currentLanguage].calendarError;
        }

        title.textContent = "";
    }
}

/* ======================================
       PREVIOUS / NEXT MONTH
    ====================================== */

    async function changeMonth(amount) {
    if (!currentYear || !currentMonth) return;

    let selectedDay = 1;

    if (currentPanchangaDate) {
        const selectedButton = Array.from(
            document.querySelectorAll(
                "#bsCalendarBody .calendar-day-button[data-calendar-date]"
            )
        ).find(function (button) {
            return button.dataset.calendarDate === currentPanchangaDate;
        });

        if (selectedButton && Number(selectedButton.dataset.bsDay) > 0) {
            selectedDay = Number(selectedButton.dataset.bsDay);
        }
    } else if (
        todayBS &&
        Number(todayBS.year) === currentYear &&
        Number(todayBS.month) === currentMonth
    ) {
        selectedDay = Number(todayBS.day) || 1;
    }

    let newMonth = currentMonth + amount;
    let newYear = currentYear;

    if (newMonth > 12) {
        newMonth = 1;
        newYear++;
    }
    if (newMonth < 1) {
        newMonth = 12;
        newYear--;
    }

    if (newYear > MAX_YEAR) {
        if (el("calendarStatus")) {
            el("calendarStatus").textContent = TEXT[currentLanguage].futureLimit;
        }
        return;
    }

    if (newYear < 1) {
        if (el("calendarStatus")) {
            el("calendarStatus").textContent = TEXT[currentLanguage].previousLimit;
        }
        return;
    }

    currentYear = newYear;
    currentMonth = newMonth;
    updateNavigation();

    const panel = el("calendarPanchangaPanel");
    if (panel) panel.hidden = true;
    currentPanchangaDate = "";

    await loadMonth(currentYear, currentMonth);

    const buttons = Array.from(
        document.querySelectorAll(
            "#bsCalendarBody .calendar-day-button[data-calendar-date]"
        )
    );

    const datedButtons = buttons
        .map(function (button) {
            return {
                button: button,
                day: Number(button.dataset.bsDay)
            };
        })
        .filter(function (item) {
            return Number.isFinite(item.day) && item.day > 0;
        })
        .sort(function (a, b) {
            return a.day - b.day;
        });

    if (!datedButtons.length) return;

    const exact = datedButtons.find(function (item) {
        return item.day === selectedDay;
    });

    const previous = datedButtons.filter(function (item) {
        return item.day <= selectedDay;
    }).pop();

    const target = exact || previous || datedButtons[0];
    const targetDate = target.button.dataset.calendarDate;

    if (targetDate) {
        await showCalendarPanchanga(targetDate, true);
    }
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

            if (!data.bs_date) {
                throw new Error("Invalid conversion response");
            }

            output.textContent =
                getDateText(data.bs_date);

        } catch (error) {

            console.error("Date conversion error:", error);

            if (
                error.message &&
                error.message.includes("२०८४")
            ) {
                output.textContent =
                    TEXT[currentLanguage].futureLimit;
            } else {
                output.textContent =
                    TEXT[currentLanguage].dateError;
            }

        }

    }


    /* ======================================
       INITIALIZE
    ====================================== */

    function initialize() {

        if (!el("nepaliCalendar")) return;

        const selector = el("calendarLanguage");

        let savedLanguage =
            localStorage.getItem(STORAGE_KEY) || "ne";

        if (!TEXT[savedLanguage]) {
            savedLanguage = "ne";
        }

        currentLanguage = savedLanguage;

        if (selector) {

            selector.value = savedLanguage;

            selector.addEventListener("change", function () {

                changeLanguage(selector.value);

            });

        }


        if (el("previousBSMonth")) {

            el("previousBSMonth").addEventListener(
                "click",
                function () {
                    changeMonth(-1);
                }
            );

        }


        if (el("nextBSMonth")) {

            el("nextBSMonth").addEventListener(
                "click",
                function () {
                    changeMonth(1);
                }
            );

        }


        if (el("convertADDate")) {

            el("convertADDate").addEventListener(
                "click",
                convertDate
            );

        }



        const calendarBody = el("bsCalendarBody");
        if (calendarBody) {
            calendarBody.addEventListener("click", function (event) {
                const button = event.target.closest("[data-calendar-date]");
                if (!button || !button.dataset.calendarDate) return;
                showCalendarPanchanga(button.dataset.calendarDate);
            });
        }

        initCalendarLocation();
        translatePage();

        loadToday();

    }


    if (document.readyState === "loading") {

        document.addEventListener(
            "DOMContentLoaded",
            initialize
        );

    } else {

        initialize();

    }

})();
