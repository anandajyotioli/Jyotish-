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
    const GEOCODE_URL = "/api/geocode";


    const KUTA_NAMES = {
        varna: ["वर्ण", "वर्ण", "Varna", "वर्णः"],
        vashya: ["वश्य", "वश्य", "Vashya", "वश्यः"],
        tara: ["तारा", "तारा", "Tara", "तारा"],
        yoni: ["योनि", "योनि", "Yoni", "योनिः"],
        graha_maitri: ["ग्रह मैत्री", "ग्रह मैत्री", "Planetary Friendship", "ग्रहमैत्री"],
        gana: ["गण", "गण", "Gana", "गणः"],
        bhakoot: ["भकूट", "भकूट", "Bhakoot", "भकूटः"],
        nadi: ["नाडी", "नाड़ी", "Nadi", "नाडी"]
    };

    function currentLanguage() {
        return window.JyotishLanguage?.get?.()
            || localStorage.getItem("nepaliJyotish_language")
            || "ne";
    }

    function ui(ne, hi, en, sa) {
        return window.JyotishLanguage?.pick
            ? window.JyotishLanguage.pick(ne, hi, en, sa, currentLanguage())
            : ne;
    }

    function translateOutput(value) {
        if (value === null || value === undefined) return "";
        const text = String(value);
        const translated = window.JyotishLanguage?.translate
            ? window.JyotishLanguage.translate(text, currentLanguage())
            : text;
        return toNepaliDigits(translated);
    }

    let lastMatchingResult = null;


    // HTML सुरक्षित बनाउने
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

    // मिति फिल्डमा नेपाली अंक देखाउने र API का लागि अंग्रेजी अंक बनाउने
    const NEPALI_DIGITS = "०१२३४५६७८९";

    function toNepaliDigits(value) {
        return window.JyotishLanguage?.digits
            ? window.JyotishLanguage.digits(value, currentLanguage())
            : String(value ?? "");
    }

    function toEnglishDigits(value) {
        return String(value ?? "").replace(/[०-९]/g, digit =>
            String(NEPALI_DIGITS.indexOf(digit))
        );
    }

    function setupNepaliDateInput(id) {
        const input = document.getElementById(id);
        if (!input) return;

        input.addEventListener("input", () => {
            const start = input.selectionStart;
            const end = input.selectionEnd;
            const converted = toNepaliDigits(input.value);

            if (converted !== input.value) {
                input.value = converted;

                if (start !== null && end !== null) {
                    input.setSelectionRange(start, end);
                }
            }
        });

        // Autofill बाट आएको अंग्रेजी अंक पनि नेपालीमा देखाउने
        input.value = toNepaliDigits(input.value);
    }

    setupNepaliDateInput("boyDate");
    setupNepaliDateInput("girlDate");


    const locationStatuses = new Map();

    function renderLocationStatus(prefix) {
        const saved = locationStatuses.get(prefix);
        const status = document.getElementById(prefix + "LocationStatus");
        if (!saved || !status) return;

        const language = currentLanguage();
        const translated = window.JyotishLanguage?.translate
            ? window.JyotishLanguage.translate(saved.message, language)
            : saved.message;
        status.textContent = window.JyotishLanguage?.digits
            ? window.JyotishLanguage.digits(translated, language)
            : translated;
        status.className = "location-status " + saved.type;
    }

    function setStatus(prefix, message, type = "info") {
        locationStatuses.set(prefix, { message: String(message ?? ""), type });
        renderLocationStatus(prefix);
    }


    // वर र वधूको Location Autocomplete
    function setupLocationSearch(prefix) {

        const input = document.getElementById(prefix + "Place");
        const suggestions = document.getElementById(
            prefix + "Suggestions"
        );

        const latInput = document.getElementById(prefix + "Lat");
        const lonInput = document.getElementById(prefix + "Lon");
        const tzInput = document.getElementById(prefix + "Tz");

        let debounceTimer = null;
        let activeController = null;
        let selectedLocation = null;
        let searchNumber = 0;


        function clearSelectedLocation() {
            selectedLocation = null;

            latInput.value = "";
            lonInput.value = "";
            tzInput.value = "";
        }


        function closeSuggestions() {
            suggestions.innerHTML = "";
        }


        function locationLabel(item) {
            return [
                item.name,
                item.admin1,
                item.admin2,
                item.country
            ].filter(Boolean).join(", ");
        }


        function selectLocation(item) {

            const lat = Number(item.lat);
            const lon = Number(item.lon);
            const timezone = String(item.timezone || "").trim();

            if (
                !Number.isFinite(lat) ||
                !Number.isFinite(lon) ||
                lat < -90 ||
                lat > 90 ||
                lon < -180 ||
                lon > 180 ||
                !timezone
            ) {
                clearSelectedLocation();

                setStatus(
                    prefix,
                    "यस स्थानको निर्देशाङ्क वा समय क्षेत्र उपलब्ध छैन। अर्को परिणाम चयन गर्नुहोस्।",
                    "error"
                );

                return;
            }

            selectedLocation = {
                name: locationLabel(item),
                lat: lat,
                lon: lon,
                timezone: timezone
            };

            input.value = selectedLocation.name;

            latInput.value = String(lat);
            lonInput.value = String(lon);
            tzInput.value = timezone;

            closeSuggestions();

            setStatus(
                prefix,
                "स्थान चयन भयो: " + selectedLocation.name +
                " | टाइमजोन: " + timezone,
                "success"
            );
        }


        function renderSuggestions(items) {

            closeSuggestions();

            if (!Array.isArray(items) || items.length === 0) {
                const empty = document.createElement("div");
                empty.className = "location-option";
                empty.textContent = translateOutput("कुनै स्थान भेटिएन। अर्को नाम प्रयोग गर्नुहोस्।");
                suggestions.appendChild(empty);
                return;
            }

            items.forEach(item => {

                const label = locationLabel(item);

                if (!label) return;

                const option = document.createElement("button");

                option.type = "button";
                option.className = "location-option";
                option.setAttribute("role", "option");
                option.textContent = label;

                option.addEventListener("click", () => {
                    selectLocation(item);
                });

                suggestions.appendChild(option);
            });
        }


        input.addEventListener("input", () => {

            clearSelectedLocation();
            closeSuggestions();

            const query = input.value.trim();

            if (query.length < 2) {
                setStatus(
                    prefix,
                    "कम्तीमा २ अक्षर लेखेर जन्मस्थान खोज्नुहोस्।",
                    "info"
                );
                return;
            }

            setStatus(
                prefix,
                "स्थान खोजिँदैछ...",
                "info"
            );

            clearTimeout(debounceTimer);

            if (activeController) {
                activeController.abort();
            }

            debounceTimer = setTimeout(async () => {

                const currentSearch = ++searchNumber;

                activeController = new AbortController();

                try {

                    const response = await fetch(
                        GEOCODE_URL + "?q=" + encodeURIComponent(query),
                        {
                            method: "GET",
                            signal: activeController.signal
                        }
                    );

                    const data = await response.json();

                    if (currentSearch !== searchNumber) {
                        return;
                    }

                    if (!response.ok || data.success === false) {
                        throw new Error(
                            data.error ||
                            data.detail ||
                            "स्थान खोज्न सकिएन।"
                        );
                    }

                    const results = Array.isArray(data.results)
                        ? data.results
                        : [];

                    renderSuggestions(results);

                    if (results.length > 0) {
                        setStatus(
                            prefix,
                            "सूचीबाट आफ्नो सही जन्मस्थान चयन गर्नुहोस्।",
                            "info"
                        );
                    } else {
                        setStatus(
                            prefix,
                            "स्थान भेटिएन। नाम फेरि जाँच गर्नुहोस्।",
                            "error"
                        );
                    }

                } catch (error) {

                    if (error.name === "AbortError") {
                        return;
                    }

                    console.error(
                        prefix + " location search error:",
                        error
                    );

                    setStatus(
                        prefix,
                        error.message || "स्थान खोज्न समस्या भयो।",
                        "error"
                    );

                }

            }, 400);

        });


        // पुरानो चयन हटाउने गरी इनपुट परिवर्तन भएमा
        input.addEventListener("change", () => {

            if (
                selectedLocation &&
                input.value.trim() !== selectedLocation.name
            ) {
                clearSelectedLocation();
            }

        });


        // बाहिर क्लिक गर्दा सुझाव बन्द गर्ने
        document.addEventListener("click", event => {

            if (
                !suggestions.contains(event.target) &&
                event.target !== input
            ) {
                closeSuggestions();
            }

        });


        return function getSelectedLocation() {
            return selectedLocation;
        };

    }


    const getBoyLocation = setupLocationSearch("boy");
    const getGirlLocation = setupLocationSearch("girl");


    // जन्म विवरण तयार गर्ने
    function makePerson(prefix, getSelectedLocation) {

        const date = toEnglishDigits(getValue(prefix + "Date"));
        const time = getValue(prefix + "Time");
        const place = getValue(prefix + "Place");

        const selected = getSelectedLocation();

        if (!date || !time || !place) {
            throw new Error(
                "जन्म मिति, जन्म समय र जन्मस्थान सबै भर्नुहोस्।"
            );
        }

        if (!selected) {
            throw new Error(
                (prefix === "boy" ? "वर" : "वधू") +
                " को जन्मस्थान सूचीबाट चयन गर्नुहोस्।"
            );
        }

        const lat = Number(getValue(prefix + "Lat"));
        const lon = Number(getValue(prefix + "Lon"));
        const timezone = getValue(prefix + "Tz");

        if (
            !Number.isFinite(lat) ||
            !Number.isFinite(lon) ||
            lat < -90 ||
            lat > 90 ||
            lon < -180 ||
            lon > 180
        ) {
            throw new Error(
                "जन्मस्थानको अक्षांश वा देशान्तर सही छैन।"
            );
        }

        if (!timezone) {
            throw new Error(
                "जन्मस्थानको टाइमजोन उपलब्ध छैन।"
            );
        }

        return {
            bs_date: date,
            time: time,
            place: selected.name,
            lat: lat,
            lon: lon,
            timezone: timezone
        };
    }


    // मिलानको नतिजा देखाउने

    // नतिजा भाषा अनुसार देखाउने; मूल API नतिजा अपरिवर्तित राखिन्छ।
    function displayResult(result) {
        lastMatchingResult = result;

        const matching = result.matching || result;
        if (!matching || typeof matching !== "object") {
            throw new Error(ui(
                "मिलानको नतिजा प्राप्त भएन।",
                "मिलान का परिणाम प्राप्त नहीं हुआ।",
                "Matching result was not received.",
                "मेलनस्य परिणामः न प्राप्तः।"
            ));
        }

        const details = matching.details || {};
        const total = Number(
            matching.total_score ?? matching.total ?? matching.score ?? 0
        );
        const maximum = Number(
            matching.max_score ?? matching.maximum_score ?? 36
        );

        let rows = "";

        for (const [key, labels] of Object.entries(KUTA_NAMES)) {
            const item = details[key];
            if (item === undefined || item === null) continue;

            let score;
            let maxScore;
            let description = "";

            if (typeof item === "object") {
                score = item.score ?? item.points ?? 0;
                maxScore = item.max_score ?? item.maximum ?? "";
                description = translateOutput(
                    item.description ?? item.result ?? item.note ?? ""
                );
            } else {
                score = item;
                maxScore = "";
            }

            const label = labels[
                ({ne: 0, hi: 1, en: 2, sa: 3})[currentLanguage()] ?? 0
            ];

            rows += `
                <tr>
                    <td>${escapeHTML(label)}</td>
                    <td>${escapeHTML(toNepaliDigits(score))}</td>
                    <td>${escapeHTML(toNepaliDigits(maxScore))}</td>
                    <td>${escapeHTML(description)}</td>
                </tr>
            `;
        }

        const suggestion = translateOutput(
            matching.suggestion ||
            matching.interpretation ||
            matching.analysis ||
            ""
        );

        const notes = Array.isArray(matching.notes)
            ? matching.notes.map(translateOutput)
            : [];

        resultContent.innerHTML = `
            <div class="matching-summary">
                <h3>${ui("कुल गुण", "कुल गुण", "Total Score", "कुलगुणाः")}</h3>
                <div class="matching-score">
                    ${escapeHTML(toNepaliDigits(total))} / ${escapeHTML(toNepaliDigits(maximum))}
                </div>
                <p>${escapeHTML(suggestion)}</p>
            </div>

            <h3>${ui(
                "अष्टकूट गुण मिलान",
                "अष्टकूट गुण मिलान",
                "Ashtakoota Compatibility",
                "अष्टकूटगुणमेलनम्"
            )}</h3>

            <div class="table-responsive">
                <table class="matching-table">
                    <thead>
                        <tr>
                            <th>${ui("कूट", "कूट", "Kuta", "कूटम्")}</th>
                            <th>${ui("प्राप्त गुण", "प्राप्त गुण", "Score", "लब्धाङ्काः")}</th>
                            <th>${ui("पूर्णाङ्क", "पूर्णांक", "Maximum", "पूर्णाङ्काः")}</th>
                            <th>${ui("विवरण", "विवरण", "Details", "विवरणम्")}</th>
                        </tr>
                    </thead>
                    <tbody>
                        ${rows || `
                            <tr>
                                <td colspan="4">${ui(
                                    "कूट विवरण उपलब्ध भएन।",
                                    "कूट का विवरण उपलब्ध नहीं है।",
                                    "Kuta details are unavailable.",
                                    "कूटविवरणं नोपलभ्यते।"
                                )}</td>
                            </tr>
                        `}
                    </tbody>
                </table>
            </div>

            ${notes.length ? `
                <h3>${ui(
                    "महत्त्वपूर्ण टिप्पणी",
                    "महत्त्वपूर्ण टिप्पणी",
                    "Important Notes",
                    "महत्त्वपूर्णाः टिप्पण्यः"
                )}</h3>
                <ul>${notes.map(note => `<li>${escapeHTML(note)}</li>`).join("")}</ul>
            ` : ""}
        `;

        resultSection.style.display = "block";
        resultSection.scrollIntoView({behavior: "smooth", block: "start"});
    }

    // भाषा बदलिएपछि पहिले प्राप्त नतिजा फेरि प्रस्तुत गर्ने।
    document.addEventListener("jyotishLanguageChanged", () => {
        ["boyDate", "girlDate"].forEach(id => {
            const input = document.getElementById(id);
            if (input) input.value = toNepaliDigits(input.value);
        });
        for (const prefix of locationStatuses.keys()) {
            renderLocationStatus(prefix);
        }
        if (lastMatchingResult) {
            displayResult(lastMatchingResult);
        }
    });


    // विवाह मिलान Submit
    form.addEventListener("submit", async event => {

        event.preventDefault();

        try {

            const payload = {
                boy: makePerson("boy", getBoyLocation),
                girl: makePerson("girl", getGirlLocation),
                language: currentLanguage()
            };


            button.disabled = true;
            button.textContent = ui("गणना हुँदैछ...", "गणना हो रही है...", "Calculating...", "गणना प्रचलति...");

            resultSection.style.display = "block";

            resultContent.innerHTML = `
                <p role="status">${ui("वर र वधूको जन्म विवरणअनुसार गुण मिलान गणना हुँदैछ...", "वर और वधू के जन्म विवरण के अनुसार गुण मिलान हो रहा है...", "Calculating compatibility from both birth details...", "वरवध्वोः जन्मविवरणानुसारं गुणमेलनं प्रचलति...")}</p>
            `;


            const response = await fetch(API_URL, {

                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify(payload)

            });


            const data = await response.json();


            if (
                !response.ok ||
                data.error ||
                data.success === false
            ) {

                throw new Error(
                    data.error ||
                    "विवाह मिलान गणना गर्न सकिएन।"
                );

            }


            displayResult(data);


        } catch (error) {

            console.error(
                "Marriage matching error:",
                error
            );

            resultContent.innerHTML = `

                <div class="error-message" role="alert">

                    <h3>${ui("गणना गर्न समस्या भयो", "गणना में समस्या हुई", "Calculation Error", "गणनायां समस्या जाता")}</h3>

                    <p>${escapeHTML(translateOutput(error.message))}</p>

                </div>

            `;

            resultSection.style.display = "block";


        } finally {

            button.disabled = false;

            button.textContent = ui("गुण मिलान गर्नुहोस्", "गुण मिलान करें", "Calculate Compatibility", "गुणमेलनं कुरुत");

        }

    });

});
