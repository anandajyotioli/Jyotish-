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
    let panchangaRequestId = 0;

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
            previousLimit: "यसअघि देखाउन उपलब्ध पात्रो छैन।",

            navMatching: 'विवाह मिलान',
            legendTitle: 'पात्रोका रङहरूको अर्थ',
            legendPublicHoliday: 'सार्वजनिक बिदा',
            legendFestival: 'मुख्य पर्व',
            legendRegionalHoliday: 'क्षेत्रीय बिदा',
            legendVrat: 'व्रत',
            legendSpecial: 'कर्मचारी/शैक्षिक विशेष',
            legendObservance: 'राष्ट्रिय दिवस (कार्यालय खुला)',
            locationTitle: 'पञ्चाङ्ग गणनाको स्थान',
            provinceLabel: 'प्रदेश',
            districtLabel: 'जिल्ला',
            localLevelLabel: 'स्थानीय तह',
            provincePlaceholder: 'प्रदेश छान्नुहोस्',
            districtPlaceholder: 'जिल्ला छान्नुहोस्',
            provinceFirstPlaceholder: 'पहिले प्रदेश छान्नुहोस्',
            districtFirstPlaceholder: 'पहिले जिल्ला छान्नुहोस्',
            localLevelPlaceholder: 'स्थानीय तह छान्नुहोस्',
            defaultLocationStatus: 'स्थान नछानेसम्म काठमाडौंको प्रतिनिधि निर्देशाङ्क प्रयोग हुनेछ।',
            panchangaLoading: 'नयाँ स्थानको पञ्चाङ्ग लोड हुँदैछ...',
            selectLocation: 'स्थान चयन गर्नुहोस्।',
            selectLocalLevel: 'पञ्चाङ्ग गणनाका लागि स्थानीय तह चयन गर्नुहोस्।',
            panchangaTitle: 'दैनिक पञ्चाङ्ग',
            locationLabel: "स्थान: ",
            defaultLocation: "काठमाडौं",
            representativeCoordinates: "स्थानीय तहको प्रतिनिधि निर्देशाङ्क",
            representativeCoordinatesShort: "प्रतिनिधि निर्देशाङ्क",
            locationSelectedPrefix: "स्थान चयन भयो: ",
            representativeCoordinatesSentence: " — स्थानीय तहको प्रतिनिधि निर्देशाङ्क प्रयोग हुनेछ।",
            locationCoordinatesUnavailable: "यस स्थानीय तहको निर्देशाङ्क उपलब्ध छैन; पञ्चाङ्ग गणना गर्न सकिँदैन।",
            selectedLocalLevelCoordinatesUnavailable: "चयन गरिएको स्थानीय तहको निर्देशाङ्क उपलब्ध छैन।",
            locationListLoadErrorPrefix: "स्थान सूची लोड भएन: "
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
                "यह पंचांग विक्रम संवत और उपलब्ध पंचांग आंकड़ों पर आधारित है। वर्तमान में प्रमाणित तिथि सीमा विक्रम संवत २०८३ तक है।",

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
            previousLimit: "इससे पहले का पंचांग उपलब्ध नहीं है।",

            navMatching: 'विवाह मिलान',
            legendTitle: 'पंचांग के रंगों का अर्थ',
            legendPublicHoliday: 'सार्वजनिक अवकाश',
            legendFestival: 'मुख्य त्योहार',
            legendRegionalHoliday: 'क्षेत्रीय अवकाश',
            legendVrat: 'व्रत',
            legendSpecial: 'कर्मचारी/शैक्षिक विशेष',
            legendObservance: 'राष्ट्रीय दिवस (कार्यालय खुला)',
            locationTitle: 'पंचांग गणना का स्थान',
            provinceLabel: 'प्रदेश',
            districtLabel: 'जिला',
            localLevelLabel: 'स्थानीय निकाय',
            provincePlaceholder: 'प्रदेश चुनें',
            districtPlaceholder: 'जिला चुनें',
            provinceFirstPlaceholder: 'पहले प्रदेश चुनें',
            districtFirstPlaceholder: 'पहले जिला चुनें',
            localLevelPlaceholder: 'स्थानीय निकाय चुनें',
            defaultLocationStatus: 'स्थान न चुनने तक काठमांडू के प्रतिनिधि निर्देशांक उपयोग होंगे।',
            panchangaLoading: 'नए स्थान का पंचांग लोड हो रहा है...',
            selectLocation: 'स्थान चुनें।',
            selectLocalLevel: 'पंचांग गणना के लिए स्थानीय निकाय चुनें।',
            panchangaTitle: 'दैनिक पंचांग',
            locationLabel: "स्थान: ",
            defaultLocation: "काठमांडू",
            representativeCoordinates: "स्थानीय निकाय के प्रतिनिधि निर्देशांक",
            representativeCoordinatesShort: "प्रतिनिधि निर्देशांक",
            locationSelectedPrefix: "स्थान चुना गया: ",
            representativeCoordinatesSentence: " — स्थानीय निकाय के प्रतिनिधि निर्देशांक उपयोग होंगे।",
            locationCoordinatesUnavailable: "इस स्थानीय निकाय के निर्देशांक उपलब्ध नहीं हैं; पंचांग की गणना नहीं की जा सकती।",
            selectedLocalLevelCoordinatesUnavailable: "चयनित स्थानीय निकाय के निर्देशांक उपलब्ध नहीं हैं।",
            locationListLoadErrorPrefix: "स्थान सूची लोड नहीं हुई: "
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
            previousLimit: "No earlier calendar data is available.",

            navMatching: 'Marriage Matching',
            legendTitle: 'Calendar Legend',
            legendPublicHoliday: 'Public Holiday',
            legendFestival: 'Major Festival',
            legendRegionalHoliday: 'Regional Holiday',
            legendVrat: 'Vrat / Fasting Day',
            legendSpecial: 'Employee / Educational Observance',
            legendObservance: 'National Observance (Office Open)',
            locationTitle: 'Panchanga Calculation Location',
            provinceLabel: 'Province',
            districtLabel: 'District',
            localLevelLabel: 'Local Level',
            provincePlaceholder: 'Select Province',
            districtPlaceholder: 'Select District',
            provinceFirstPlaceholder: 'Select Province First',
            districtFirstPlaceholder: 'Select District First',
            localLevelPlaceholder: 'Select Local Level',
            defaultLocationStatus: 'Kathmandu representative coordinates will be used until a location is selected.',
            panchangaLoading: 'Loading Panchanga for the new location...',
            selectLocation: 'Select a location.',
            selectLocalLevel: 'Select a local level to calculate Panchanga.',
            panchangaTitle: 'Daily Panchanga',
            locationLabel: "Location: ",
            defaultLocation: "Kathmandu",
            representativeCoordinates: "local-level representative coordinates",
            representativeCoordinatesShort: "representative coordinates",
            locationSelectedPrefix: "Location selected: ",
            representativeCoordinatesSentence: " — local-level representative coordinates will be used.",
            locationCoordinatesUnavailable: "Coordinates are unavailable for this local level; Panchanga cannot be calculated.",
            selectedLocalLevelCoordinatesUnavailable: "Coordinates are unavailable for the selected local level.",
            locationListLoadErrorPrefix: "Unable to load location list: "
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

            loading: "आनीयते...",
            monthLoading: "मासः आनीयते...",
            calendarError: "पञ्चाङ्गम् आनेतुं समस्या जाता।",
            dateError: "तिथिपरिवर्तनं कर्तुं न शक्यते।",
            selectDate: "कृपया तिथिं चिनुत।",
            converting: "तिथिपरिवर्तनं क्रियते...",
            adPrefix: "आङ्ग्लतिथिः: ",
            futureLimit: "विक्रमसंवत् २०८४ ततः परस्य प्रमाणितं पञ्चाङ्गं उपलब्धं नास्ति।",
            previousLimit: "पूर्वतनं पञ्चाङ्गं उपलब्धं नास्ति।",

            navMatching: 'विवाहमेलनम्',
            legendTitle: 'पञ्चाङ्गवर्णानाम् अर्थः',
            legendPublicHoliday: 'सार्वजनिकावकाशः',
            legendFestival: 'मुख्योत्सवः',
            legendRegionalHoliday: 'प्रादेशिकावकाशः',
            legendVrat: 'व्रतम्',
            legendSpecial: 'कर्मचारी/शैक्षणिकविशेषः',
            legendObservance: 'राष्ट्रदिवसः (कार्यालयानि उद्घाटितानि)',
            locationTitle: 'पञ्चाङ्गगणनायाः स्थानम्',
            provinceLabel: 'प्रदेशः',
            districtLabel: 'जनपदः',
            localLevelLabel: 'स्थानीयस्तरः',
            provincePlaceholder: 'प्रदेशं चिनुत',
            districtPlaceholder: 'जनपदं चिनुत',
            provinceFirstPlaceholder: 'प्रथमं प्रदेशं चिनुत',
            districtFirstPlaceholder: 'प्रथमं जनपदं चिनुत',
            localLevelPlaceholder: 'स्थानीयस्तरं चिनुत',
            defaultLocationStatus: 'स्थानस्य चयनपर्यन्तं काठमाण्डोः प्रतिनिधिनिर्देशाङ्काः उपयुज्यन्ते।',
            panchangaLoading: 'नूतनस्थानस्य पञ्चाङ्गम् आनीयते...',
            selectLocation: 'स्थानं चिनुत।',
            selectLocalLevel: 'पञ्चाङ्गगणनायै स्थानीयस्तरं चिनुत।',
            panchangaTitle: 'दैनिकपञ्चाङ्गम्',
            locationLabel: "स्थानम्: ",
            defaultLocation: "काठमाण्डूनगरम्",
            representativeCoordinates: "स्थानीयस्तरस्य प्रतिनिधिनिर्देशाङ्काः",
            representativeCoordinatesShort: "प्रतिनिधिनिर्देशाङ्काः",
            locationSelectedPrefix: "स्थानं चयनितम्: ",
            representativeCoordinatesSentence: " — स्थानीयस्तरस्य प्रतिनिधिनिर्देशाङ्काः उपयुज्यन्ते।",
            locationCoordinatesUnavailable: "अस्य स्थानीयस्तरस्य निर्देशाङ्काः नोपलभ्यन्ते; पञ्चाङ्गगणना कर्तुं न शक्यते।",
            selectedLocalLevelCoordinatesUnavailable: "चयनितस्य स्थानीयस्तरस्य निर्देशाङ्काः नोपलभ्यन्ते।",
            locationListLoadErrorPrefix: "स्थानसूचीम् आनेतुं न शक्यते: "
        }

    };


    /* ======================================
       HELPERS
    ====================================== */

    // Calendar का चार भाषाका शब्दकोश साझा भाषा engine मा दर्ता।
    if (window.JyotishLanguage?.registerDictionary) {
        const calendarDictionary = {};
        Object.entries(TEXT.ne).forEach(([key, source]) => {
            const hi = TEXT.hi?.[key];
            const en = TEXT.en?.[key];
            const sa = TEXT.sa?.[key];

            if (source && hi !== undefined && en !== undefined && sa !== undefined) {
                calendarDictionary[source] = [hi, en, sa];
            }
        });
        window.JyotishLanguage.registerDictionary("calendar", calendarDictionary);
    }

    function el(id) {
        return document.getElementById(id);
    }


    function translateDigits(value) {
        return window.JyotishLanguage?.digits
            ? window.JyotishLanguage.digits(value, currentLanguage)
            : String(value ?? "");
    }



    function calendarLocalizedName(ne, hi, en, sa) {
        const values = { ne, hi, en, sa };
        if (values[currentLanguage]) return values[currentLanguage];
        // Proper place names use their canonical English spelling when no
        // Hindi/Sanskrit-specific spelling exists in the verified dataset.
        if (currentLanguage === "ne") return ne || en || hi || sa || "";
        return en || ne || hi || sa || "";
    }

    function calendarLocationName(item) {
        if (!item) return "";
        return calendarLocalizedName(
            item.name_ne || item.nameNe,
            item.name_hi || item.nameHi,
            item.name_en || item.nameEn,
            item.name_sa || item.nameSa
        ) || item.code || "";
    }

    function calendarLocationType(item) {
        if (!item) return "";

        const direct = {
            ne: item.typeNe || item.type_ne,
            hi: item.typeHi || item.type_hi,
            en: item.typeEn || item.type_en,
            sa: item.typeSa || item.type_sa
        };

        if (direct[currentLanguage]) return direct[currentLanguage];

        const raw = item.typeNe || item.type_ne || item.typeEn || item.type_en || "";
        const translations = {
            "गाउँपालिका": { hi: "ग्रामपालिका", sa: "ग्रामप्रशासनम्" },
            "नगरपालिका": { hi: "नगरपालिका", sa: "नगरपालिका" },
            "उपमहानगरपालिका": { hi: "उपमहानगरपालिका", sa: "उपनगरपालिका" },
            "महानगरपालिका": { hi: "महानगरपालिका", sa: "महानगरपालिका" }
        };

        return translations[raw]?.[currentLanguage] || raw;
    }

    function refreshCalendarLocationLabels() {
        ["calendarProvince", "calendarDistrict", "calendarLocalLevel"].forEach(id => {
            const select = el(id);
            if (!select) return;

            Array.from(select.options).forEach(option => {
                if (option.dataset.placeholderKey) {
                    option.textContent = calendarText(option.dataset.placeholderKey);
                    return;
                }

                const name = calendarLocationName(option.dataset);
                const type = calendarLocationType(option.dataset);

                if (name) {
                    option.textContent = name + (type ? " (" + type + ")" : "");
                }
            });
        });

        const status = el("calendarLocationStatus");

        if (status && !calendarPlace) {
            status.textContent = calendarText("defaultLocationStatus");
        }

        if (calendarPlace) {
            calendarPlace.name = calendarLocalizedName(
                calendarPlace.nameNe,
                calendarPlace.nameHi,
                calendarPlace.nameEn,
                calendarPlace.nameSa
            );

            calendarPlace.district = calendarLocalizedName(
                calendarPlace.districtNe,
                calendarPlace.districtHi,
                calendarPlace.districtEn,
                calendarPlace.districtSa
            );

            calendarPlace.province = calendarLocalizedName(
                calendarPlace.provinceNe,
                calendarPlace.provinceHi,
                calendarPlace.provinceEn,
                calendarPlace.provinceSa
            );

            if (status) {
                status.textContent = calendarPlace.coordinatesAvailable
                    ? calendarText("locationSelectedPrefix") + calendarPlace.name +
                        calendarText("representativeCoordinatesSentence")
                    : calendarText("locationCoordinatesUnavailable");
            }
        }
    }
    function calendarText(key) {
        const value =
            TEXT[currentLanguage]?.[key] ??
            TEXT.ne?.[key] ??
            key;

        return translateDigits(value);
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


    const calendarApiCache = new Map();
    const calendarPanchangaCache = new Map();

    async function fetchAPI(url) {
        const cacheKey = String(url);
        const cacheable =
            cacheKey.includes("/month?") ||
            cacheKey.includes("/api/calendar-events/");

        if (cacheable && calendarApiCache.has(cacheKey)) {
            return calendarApiCache.get(cacheKey);
        }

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

        if (cacheable) {
            if (calendarApiCache.size >= 40) {
                const firstKey = calendarApiCache.keys().next().value;
                calendarApiCache.delete(firstKey);
            }
            calendarApiCache.set(cacheKey, data);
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
        refreshCalendarLocationLabels();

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

    async function changeLanguage(language) {

        if (!TEXT[language]) {
            language = "ne";
        }

        currentLanguage = language;
        localStorage.setItem(STORAGE_KEY, language);

        translatePage();

        // Reload the month first, then refresh the selected Panchanga.
        if (currentYear && currentMonth) {
            await loadMonth(currentYear, currentMonth);
        }

        if (currentPanchangaDate) {
            await showCalendarPanchanga(currentPanchangaDate, true);
        }

        if (todayAD && currentYear) {
            updateTodayDisplay();
        }

        if (el("convertedBSDate")) {
            el("convertedBSDate").textContent = "";
        }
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
        if (todayBS) {
            const bsISO = `${todayBS.year}-${String(todayBS.month).padStart(2, "0")}-${String(todayBS.day).padStart(2, "0")}`;
            await showCalendarPanchanga(bsISO, true);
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
        const requestId = ++panchangaRequestId;
        const panel = el("calendarPanchangaPanel");
        const status = el("calendarPanchangaStatus");
        const result = el("calendarPanchangaResult");

        if (result) result.textContent = "";

        if (panel && currentPanchangaDate) {
            panel.hidden = false;
        }

        if (status && currentPanchangaDate) {
            status.textContent = calendarPlace
                ? calendarText("panchangaLoading")
                : calendarText("selectLocation");
        }

        if (currentYear && currentMonth) {
            await loadMonth(currentYear, currentMonth);
        }

        if (requestId !== panchangaRequestId) return;

        if (currentPanchangaDate && calendarPlace) {
            await showCalendarPanchanga(currentPanchangaDate, true);
        } else if (currentPanchangaDate && status) {
            status.textContent = calendarText("selectLocalLevel");
        }
    }

    if (!province || !district || !local) return;

        function fill(select, placeholderKey, items) {
            select.innerHTML = "";
            const first = document.createElement("option");
            first.value = "";
            first.dataset.placeholderKey = placeholderKey;
            first.textContent = calendarText(placeholderKey);
            select.appendChild(first);
            items.forEach(item => {
                const option = document.createElement("option");
                option.value = item.code;
                option.dataset.nameNe = item.name_ne || "";
                option.dataset.nameEn = item.name_en || "";
                option.dataset.nameHi = item.name_hi || "";
                option.dataset.nameSa = item.name_sa || "";
                option.textContent = calendarLocationName(item);
                select.appendChild(option);
            });
            select.disabled = items.length === 0;
        }

        try {
            fill(province, "provincePlaceholder",
                await calendarLocationJSON("/api/nepal/provinces"));

            province.addEventListener("change", async function () {
                const selectedProvince = this.value;
                calendarPlace = null;
                await refreshCalendarLocationView();
                district.disabled = true;
                local.disabled = true;
                fill(district, "districtPlaceholder", []);
                fill(local, "districtFirstPlaceholder", []);
                if (!selectedProvince) return;

                try {
                    const rows = await calendarLocationJSON(
                        "/api/nepal/districts?province_code=" +
                        encodeURIComponent(selectedProvince)
                    );
                    if (province.value !== selectedProvince) return;
                    fill(district, "districtPlaceholder", rows);
                } catch (error) {
                    status.textContent = error.message;
                }
            });

            district.addEventListener("change", async function () {
                const selectedDistrict = this.value;
                const selectedProvince = province.value;
                calendarPlace = null;
                await refreshCalendarLocationView();
                local.disabled = true;
                fill(local, "localLevelPlaceholder", []);
                if (!selectedDistrict) return;

                try {
                    const rows = await calendarLocationJSON(
                        "/api/nepal/local-levels?province_code=" +
                        encodeURIComponent(selectedProvince) +
                        "&district_code=" + encodeURIComponent(selectedDistrict)
                    );

                    local.innerHTML = "";
                    const first = document.createElement("option");
                    first.value = "";
                    first.dataset.placeholderKey = "localLevelPlaceholder";
                    first.textContent = calendarText("localLevelPlaceholder");
                    local.appendChild(first);

                    rows.forEach(item => {
                        const option = document.createElement("option");
                        option.value = item.code;
                        option.dataset.nameNe = item.name_ne || "";
                        option.dataset.nameEn = item.name_en || "";
                        option.dataset.nameHi = item.name_hi || "";
                        option.dataset.nameSa = item.name_sa || "";
                        option.dataset.typeNe = item.type_ne || "";
                        option.dataset.typeEn = item.type_en || "";
                        const localName = calendarLocationName(item);
                        const localType = calendarLocationType(item);
                        option.textContent = localName +
                            (localType ? " (" + localType + ")" : "");
                        option.dataset.lat = item.latitude == null ? "" : item.latitude;
                        option.dataset.lon = item.longitude == null ? "" : item.longitude;
                        option.dataset.available = item.coordinates_available ? "yes" : "no";
                        option.dataset.districtNe = item.district_name_ne || "";
                        option.dataset.districtEn = item.district_name_en || "";
                        option.dataset.districtHi = item.district_name_hi || "";
                        option.dataset.districtSa = item.district_name_sa || "";
                        option.dataset.districtCode = item.district_code || "";
                        option.dataset.provinceNe = item.province_ne || "";
                        option.dataset.provinceEn = item.province_en || "";
                        local.appendChild(option);
                    });
                    if (
                        province.value !== selectedProvince ||
                        district.value !== selectedDistrict
                    ) return;
                    local.disabled = rows.length === 0;
                } catch (error) {
                    status.textContent = error.message;
                }
            });

            local.addEventListener("change", async function () {
                const option = this.options[this.selectedIndex];
                if (!option || !option.value) {
                    calendarPlace = null;
                await refreshCalendarLocationView();
                    return;
                }

                const lat = Number(option.dataset.lat);
                const lon = Number(option.dataset.lon);
                const available = option.dataset.available === "yes" &&
                    Number.isFinite(lat) && Number.isFinite(lon);

                calendarPlace = {
                    nameNe: option.dataset.nameNe,
                    nameEn: option.dataset.nameEn,
                    nameHi: option.dataset.nameHi,
                    nameSa: option.dataset.nameSa,
                    districtNe: option.dataset.districtNe,
                    districtEn: option.dataset.districtEn,
                    districtHi: option.dataset.districtHi,
                    districtSa: option.dataset.districtSa,
                    name: calendarLocalizedName(
                        option.dataset.nameNe, option.dataset.nameHi,
                        option.dataset.nameEn, option.dataset.nameSa
                    ),
                    district: calendarLocalizedName(
                        option.dataset.districtNe, option.dataset.districtHi,
                        option.dataset.districtEn, option.dataset.districtSa
                    ),
                    districtCode: option.dataset.districtCode,
                    provinceNe: el("calendarProvince")?.selectedOptions[0]?.dataset.nameNe ||
                        option.dataset.provinceNe,
                    provinceEn: el("calendarProvince")?.selectedOptions[0]?.dataset.nameEn ||
                        option.dataset.provinceEn,
                    provinceHi: el("calendarProvince")?.selectedOptions[0]?.dataset.nameHi || "",
                    provinceSa: el("calendarProvince")?.selectedOptions[0]?.dataset.nameSa || "",
                    province: calendarLocalizedName(
                        el("calendarProvince")?.selectedOptions[0]?.dataset.nameNe || option.dataset.provinceNe,
                        el("calendarProvince")?.selectedOptions[0]?.dataset.nameHi,
                        el("calendarProvince")?.selectedOptions[0]?.dataset.nameEn || option.dataset.provinceEn,
                        el("calendarProvince")?.selectedOptions[0]?.dataset.nameSa
                    ),
                    lat: lat,
                    lon: lon,
                    timezone: "Asia/Kathmandu",
                    coordinatesAvailable: available
                };

                status.textContent = available
                    ? calendarText("locationSelectedPrefix") +
                      calendarPlace.name +
                      calendarText("representativeCoordinatesSentence")
                    : calendarText("locationCoordinatesUnavailable");

                await refreshCalendarLocationView();
            });
        } catch (error) {
            status.textContent = calendarText("locationListLoadErrorPrefix") + error.message;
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

const PANCHANGA_UI = {
    ne: {
        weekday: "बार",
        tithi: "तिथि",
        paksha: "पक्ष",
        nakshatra: "नक्षत्र",
        pada: "पाद",
        yoga: "योग",
        karana: "करण",
        sunrise: "सूर्योदय",
        sunset: "सूर्यास्त",
        title: "दैनिक पञ्चाङ्ग", loading: "पञ्चाङ्ग गणना हुँदैछ..." },
    hi: {
        weekday: "वार",
        tithi: "तिथि",
        paksha: "पक्ष",
        nakshatra: "नक्षत्र",
        pada: "चरण",
        yoga: "योग",
        karana: "करण",
        sunrise: "सूर्योदय",
        sunset: "सूर्यास्त",
        title: "दैनिक पंचांग", loading: "पंचांग की गणना हो रही है..." },
    en: {
        weekday: "Weekday",
        tithi: "Tithi",
        paksha: "Paksha",
        nakshatra: "Nakshatra",
        pada: "Pada",
        yoga: "Yoga",
        karana: "Karana",
        sunrise: "Sunrise",
        sunset: "Sunset",
        title: "Daily Panchanga", loading: "Calculating Panchanga..." },
    sa: {
        weekday: "वासरः",
        tithi: "तिथिः",
        paksha: "पक्षः",
        nakshatra: "नक्षत्रम्",
        pada: "पादः",
        yoga: "योगः",
        karana: "करणम्",
        sunrise: "सूर्योदयः",
        sunset: "सूर्यास्तः",
        title: "दैनिकपञ्चाङ्गम्", loading: "पञ्चाङ्गगणना क्रियते..." },

    eventHeading: {ne:"यस दिनका पर्व तथा विशेष दिन",hi:"इस दिन के पर्व एवं विशेष दिन",en:"Festivals and special days",sa:"अस्मिन् दिने पर्वाणि विशेषदिनानि च"},
    eventDefault: {ne:"विशेष दिवस",hi:"विशेष दिवस",en:"Special observance",sa:"विशेषदिवसः"},
    publicHoliday: {ne:"सार्वजनिक बिदा",hi:"सार्वजनिक अवकाश",en:"Public holiday",sa:"सार्वजनिकावकाशः"},
    festival: {ne:"मुख्य पर्व",hi:"मुख्य पर्व",en:"Festival",sa:"मुख्यपर्व"},
    regionalHoliday: {ne:"क्षेत्रीय बिदा",hi:"क्षेत्रीय अवकाश",en:"Regional holiday",sa:"क्षेत्रीयावकाशः"},
    employeeOnly: {ne:"कर्मचारी विशेष",hi:"कर्मचारी विशेष",en:"Employee-specific",sa:"कर्मचारिविशेषः"},
    educationOnly: {ne:"शैक्षिक संस्था विशेष",hi:"शैक्षिक संस्थान विशेष",en:"Educational institution",sa:"शैक्षणिकसंस्थाविशेषः"},
    nationalObservance: {ne:"राष्ट्रिय दिवस (कार्यालय खुला)",hi:"राष्ट्रीय दिवस (कार्यालय खुले)",en:"National observance (offices open)",sa:"राष्ट्रदिवसः (कार्यालयाः उद्घाटिताः)"},
    vrat: {ne:"व्रत",hi:"व्रत",en:"Vrat",sa:"व्रतम्"},
    scope: {ne:"लागू हुने क्षेत्र",hi:"लागू क्षेत्र",en:"Applicable area",sa:"प्रयोज्यक्षेत्रम्"},
    emptyEvents: {ne:"आजका लागि सूचीकृत पर्व वा सार्वजनिक बिदा छैन।",hi:"आज के लिए कोई पर्व या सार्वजनिक अवकाश सूचीबद्ध नहीं है।",en:"No festivals or public holidays are listed for this day.",sa:"अद्य किमपि पर्व सार्वजनिकावकाशो वा सूचितः नास्ति।"},
    success: {ne:"गणना सफल भयो।",hi:"गणना सफल हुई।",en:"Calculation completed successfully.",sa:"गणना सफलतया सम्पन्ना।"},
    error: {ne:"पञ्चाङ्ग निकाल्न सकिएन।",hi:"पंचांग की गणना नहीं हो सकी।",en:"Could not calculate Panchanga.",sa:"पञ्चाङ्गं गणयितुं न शक्यते।"}

};

function panchangaUI(key) {
    const lang = ["ne", "hi", "en", "sa"].includes(currentLanguage)
        ? currentLanguage : "ne";
    const value = PANCHANGA_UI[key];
    if (value && typeof value === "object") {
        return value[lang] || value.ne || "";
    }
    return (PANCHANGA_UI[lang] && PANCHANGA_UI[lang][key])
        || PANCHANGA_UI.ne[key] || "";
}

function panchangaValue(value) {
    if (value === null || value === undefined || value === "") return "";

    const lang = ["ne", "hi", "en", "sa"].includes(currentLanguage)
        ? currentLanguage : "ne";

    const translated = window.JyotishLanguage?.translate
        ? window.JyotishLanguage.translate(String(value), lang)
        : String(value);

    return translateDigits(translated);
}

function formatPanchangaTime(value) {
    if (!value) return "";

    const date = new Date(value);
    if (Number.isNaN(date.getTime())) return panchangaValue(value);

    const time = new Intl.DateTimeFormat("en-GB", {
        timeZone: "Asia/Kathmandu",
        hour: "2-digit",
        minute: "2-digit",
        hourCycle: "h23"
    }).format(date);

    return translateDigits(time);
}

function localizedEventScope(scope) {
    if (Array.isArray(scope)) {
        return scope.map(localizedEventScope).join(" / ");
    }

    const raw = typeof scope === "string" ? scope.trim() : "";
    if (!raw) return "";

    const translations = {
        "national": {
            ne: "राष्ट्रिय", hi: "राष्ट्रीय",
            en: "National", sa: "राष्ट्रव्यापी"
        },
        "office_open": {
            ne: "कार्यालय खुला रहने",
            hi: "कार्यालय खुले रहेंगे",
            en: "Offices remain open",
            sa: "कार्यालयानि उद्घाटितानि"
        },
        "Dura community": {
            ne: "दुरा समुदाय", hi: "दुरा समुदाय",
            en: "Dura community", sa: "दुरा समुदायः"
        },
        "Himalayan and hill districts": {
            ne: "हिमाली तथा पहाडी जिल्ला",
            hi: "हिमालयी तथा पहाड़ी जिले",
            en: "Himalayan and hill districts",
            sa: "हिमालयीयाः पर्वतीयाश्च जनपदाः"
        },
        "Kathmandu Valley": {
            ne: "काठमाडौं उपत्यका", hi: "काठमांडू घाटी",
            en: "Kathmandu Valley", sa: "काठमाण्डू उपत्यका"
        },
        "Kirat community": {
            ne: "किरात समुदाय", hi: "किरात समुदाय",
            en: "Kirat community", sa: "किरात समुदायः"
        },
        "Newar community nationwide; Kathmandu Valley": {
            ne: "देशभरका नेवार समुदाय तथा काठमाडौं उपत्यका",
            hi: "देशभर के नेवार समुदाय तथा काठमांडू घाटी",
            en: "Newar community nationwide; Kathmandu Valley",
            sa: "देशव्यापिनः नेवारसमुदायः तथा काठमाण्डू उपत्यका"
        },
        "educational institutions": {
            ne: "शैक्षिक संस्था", hi: "शैक्षणिक संस्थान",
            en: "Educational institutions", sa: "शैक्षणिकसंस्थानानि"
        },
        "employees with disabilities": {
            ne: "अपाङ्गता भएका कर्मचारी",
            hi: "दिव्यांग कर्मचारी",
            en: "Employees with disabilities",
            sa: "दिव्याङ्गाः कर्मचारिणः"
        },
        "specified Terai districts": {
            ne: "तोकिएका तराई जिल्ला",
            hi: "निर्धारित तराई जिले",
            en: "Specified Terai districts",
            sa: "निर्दिष्टाः तराईजनपदाः"
        },
        "women employees": {
            ne: "महिला कर्मचारी", hi: "महिला कर्मचारी",
            en: "Women employees", sa: "महिलाकर्मचारिण्यः"
        },
        "women employees observing Jitiya": {
            ne: "जितिया पर्व मनाउने महिला कर्मचारी",
            hi: "जितिया पर्व मनाने वाली महिला कर्मचारी",
            en: "Women employees observing Jitiya",
            sa: "जितियापर्वम् आचरन्त्यः महिलाकर्मचारिण्यः"
        }
    };

    return translations[raw]?.[currentLanguage] || panchangaValue(raw);
}

function localizedEventName(event) {
    if (!event) return "";

    const lang = ["ne", "hi", "en", "sa"].includes(currentLanguage)
        ? currentLanguage : "ne";
    const localized = {
        ne: event.name_ne,
        hi: event.name_hi,
        en: event.name_en,
        sa: event.name_sa
    }[lang];

    // Do not display Nepali-language event text inside Hindi/English/Sanskrit
    // UI when the source provides only the canonical English event name.
    const fallback = lang === "ne"
        ? (event.name_ne || event.name_en)
        : (event.name_en || event.name_ne);
    return panchangaValue(localized || fallback || "कार्यक्रम");
}

async function showCalendarPanchanga(date, autoLoad = false) {
        const requestId = ++panchangaRequestId;
        const panel = el("calendarPanchangaPanel");
        const title = el("calendarPanchangaTitle");
        const status = el("calendarPanchangaStatus");
        const result = el("calendarPanchangaResult");

        if (!panel || !status || !result) return;

        panel.hidden = false;
        currentPanchangaDate = date;
    syncCalendarSelectedDate(date);
        title.textContent = panchangaUI("title") + ": " + translateDigits(date);
        status.textContent = panchangaUI("loading");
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
                throw new Error(calendarText("selectedLocalLevelCoordinatesUnavailable"));
            }

            const locationLabel = el("calendarPanchangaLocation");
            if (locationLabel) {
                locationLabel.textContent = calendarPlace
                    ? calendarText("locationLabel") +
                      [place.name, place.district, place.province]
                        .filter(Boolean).join(", ") +
                      " (" + calendarText("representativeCoordinates") + ")"
                    : calendarText("locationLabel") +
                      calendarText("defaultLocation") +
                      " (" + calendarText("representativeCoordinatesShort") + ")";
            }

            const params = new URLSearchParams({
                bs_date: date,
                lat: String(place.lat),
                lon: String(place.lon),
                timezone: place.timezone || "Asia/Kathmandu"
            });

            const panchangaCacheKey = [
                date,
                place.lat,
                place.lon,
                place.timezone || "Asia/Kathmandu"
            ].join("|");

            let data = calendarPanchangaCache.get(panchangaCacheKey);

            if (!data) {
                const response = await fetch(
                    "/api/calendar/panchanga?" + params.toString()
                );
                const payload = await response.json();

                if (!response.ok || !payload.success || !payload.panchanga) {
                    throw new Error(payload.error || "पञ्चाङ्ग उपलब्ध भएन");
                }

                data = payload.panchanga;

                if (calendarPanchangaCache.size >= 40) {
                    const firstKey = calendarPanchangaCache.keys().next().value;
                    calendarPanchangaCache.delete(firstKey);
                }

                calendarPanchangaCache.set(panchangaCacheKey, data);
            }

            if (requestId !== panchangaRequestId) return;

            const rows = [
                [panchangaUI("weekday"), panchangaValue(data.weekday)],
                [panchangaUI("tithi"), panchangaValue(data.tithi && data.tithi.name)],
                [panchangaUI("paksha"), panchangaValue(data.tithi && data.tithi.paksha)],
                [panchangaUI("nakshatra"), panchangaValue(data.nakshatra && data.nakshatra.name)],
                [panchangaUI("pada"), panchangaValue(data.nakshatra && data.nakshatra.pada)],
                [panchangaUI("yoga"), panchangaValue(data.yoga && data.yoga.name)],
                [panchangaUI("karana"), panchangaValue(data.karana && data.karana.name)],
                [panchangaUI("sunrise"), formatPanchangaTime(data.sunrise)],
                [panchangaUI("sunset"), formatPanchangaTime(data.sunset)]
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

                if (requestId !== panchangaRequestId) return;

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
                heading.textContent = panchangaUI("eventHeading");
                result.appendChild(heading);

                if (events.length) {
                    events.forEach(function (event) {
                        const line = document.createElement("p");
                        const name = localizedEventName(event);
                        let type = event.type || "";
                        let label = panchangaUI("eventDefault");
                        let colorClass = "observance";

                        if (type === "public_holiday") {
                            label = panchangaUI("publicHoliday");
                            colorClass = "holiday";
                        } else if (type === "festival") {
                            label = panchangaUI("festival");
                            colorClass = "festival";
                        } else if (type === "regional_holiday") {
                            label = panchangaUI("regionalHoliday");
                            colorClass = "regional";
                        } else if (type === "employee_only") {
                            label = panchangaUI("employeeOnly");
                            colorClass = "special";
                        } else if (type === "education_only") {
                            label = panchangaUI("educationOnly");
                            colorClass = "special";
                        } else if (type === "national_observance") {
                            label = panchangaUI("nationalObservance");
                            colorClass = "observance";
                        }

                        if (name.includes("व्रत")) {
                            label = panchangaUI("vrat");
                            colorClass = "vrat";
                        }

                        line.className = "calendar-event-item " + colorClass;
                        const scope = localizedEventScope(event.scope);
                        line.textContent = label + ": " + name +
                            (scope ? " — " + panchangaUI("scope") + ": " + scope : "");
                        result.appendChild(line);
                    });
                } else {
                    const empty = document.createElement("p");
                    empty.textContent = panchangaUI("emptyEvents");
                    result.appendChild(empty);
                }
            }

            if (requestId !== panchangaRequestId) return;
            status.textContent = panchangaUI("success");
        } catch (error) {
            if (requestId !== panchangaRequestId) return;
            status.textContent = error.message || panchangaUI("error");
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
                dayButton.dataset.calendarDate = day.bs_date || "";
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
                    return localizedEventName(event) +
                        (event.scope ? " (" + localizedEventScope(event.scope) + ")" : "");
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

        let savedLanguage = window.JyotishLanguage?.get() || localStorage.getItem("nepaliJyotish_language") || "ne";

        if (!TEXT[savedLanguage]) {
            savedLanguage = "ne";
        }

        currentLanguage = savedLanguage;

        if (selector) {

            selector.value = savedLanguage;

        }


        document.addEventListener("jyotishLanguageChanged", function (event) {
            const language = event.detail?.language;
            if (language && TEXT[language] && language !== currentLanguage) {
                changeLanguage(language);
            }
        });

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
