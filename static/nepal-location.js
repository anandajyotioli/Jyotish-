/* ==========================================
   NEPALI JYOTISH
   NEPAL ADMINISTRATIVE LOCATION ENGINE
   API: /api/nepal
========================================== */

(function () {
    "use strict";

    const API = "/api/nepal";

    const provinceSelect = document.getElementById("nepalProvince");
    const districtSelect = document.getElementById("nepalDistrict");
    const localSelect = document.getElementById("nepalLocalLevel");

    const birthPlace = document.getElementById("birthPlace");
    const locationStatus = document.getElementById("nepalLocationStatus");

    if (
        !provinceSelect ||
        !districtSelect ||
        !localSelect
    ) {
        return;
    }

    const UI_TEXT = {
        "प्रदेश छान्नुहोस्": ["प्रदेश चुनें", "Select Province", "प्रदेशं चिनुत"],
        "पहिले प्रदेश छान्नुहोस्": ["पहले प्रदेश चुनें", "Select a province first", "प्रथमं प्रदेशं चिनुत"],
        "पहिले जिल्ला छान्नुहोस्": ["पहले जिला चुनें", "Select a district first", "प्रथमं जनपदं चिनुत"],
        "प्रदेशहरूको सूची लोड हुँदैछ...": ["प्रदेशों की सूची लोड हो रही है...", "Loading provinces...", "प्रदेशसूची प्रचलति..."],
        "प्रदेश छान्नुहोस्।": ["प्रदेश चुनें।", "Select a province.", "प्रदेशं चिनुत।"],
        "प्रदेशको सूची उपलब्ध छैन।": ["प्रदेशों की सूची उपलब्ध नहीं है।", "Province list unavailable.", "प्रदेशसूची अनुपलब्धा।"],
        "जिल्लाहरू लोड हुँदैछन्...": ["जिलों की सूची लोड हो रही है...", "Loading districts...", "जनपदसूची प्रचलति..."],
        "अब जिल्ला छान्नुहोस्।": ["अब जिला चुनें।", "Now select a district.", "अधुना जनपदं चिनुत।"],
        "यस प्रदेशको जिल्ला सूची उपलब्ध छैन।": ["इस प्रदेश की जिला सूची उपलब्ध नहीं है।", "District list unavailable.", "अस्य प्रदेशस्य जनपदसूची अनुपलब्धा।"],
        "स्थानीय तहहरू लोड हुँदैछन्...": ["स्थानीय निकायों की सूची लोड हो रही है...", "Loading local levels...", "स्थानीयस्तरसूची प्रचलति..."],
        "अब आफ्नो स्थानीय तह छान्नुहोस्।": ["अब अपना स्थानीय निकाय चुनें।", "Now select your local level.", "अधुना स्वस्य स्थानीयस्तरं चिनुत।"],
        "स्थानीय तहको सूची उपलब्ध छैन।": ["स्थानीय निकायों की सूची उपलब्ध नहीं है।", "Local-level list unavailable.", "स्थानीयस्तरसूची अनुपलब्धा।"],
        "यस स्थानीय तहको निर्देशांक उपलब्ध छैन।": ["इस स्थानीय निकाय के निर्देशांक उपलब्ध नहीं हैं।", "Coordinates unavailable for this local level.", "अस्य स्थानीयस्तरस्य निर्देशाङ्काः अनुपलब्धाः।"],
        "स्थान र निर्देशांक सफलतापूर्वक चयन भयो।": ["स्थान और निर्देशांक सफलतापूर्वक चुने गए।", "Location and coordinates selected successfully.", "स्थानं निर्देशाङ्काश्च सफलतया चयनिताः।"],
        "स्थानसम्बन्धी जानकारी प्राप्त हुन सकेन।": ["स्थान संबंधी जानकारी प्राप्त नहीं हो सकी।", "Could not retrieve location information.", "स्थानसम्बद्धा सूचना प्राप्तुं न शक्यते।"],
        "स्थानको जानकारी उपलब्ध छैन।": ["स्थान की जानकारी उपलब्ध नहीं है।", "Location information unavailable.", "स्थानसूचना अनुपलब्धा।"]
    };

    let lastStatusMessage = "";
    let lastStatusError = false;

    function currentLanguage() {
        return window.JyotishLanguage?.get?.() || "ne";
    }

    function localizedText(nepali) {
        const language = currentLanguage();
        if (language === "ne") return nepali;
        const translations = UI_TEXT[nepali];
        if (!translations) {
            const translated = window.JyotishLanguage?.translate
                ? window.JyotishLanguage.translate(nepali, language)
                : nepali;
            return window.JyotishLanguage?.digits
                ? window.JyotishLanguage.digits(translated, language)
                : translated;
        }
        const index = { hi: 0, en: 1, sa: 2 }[language];
        const translated = translations[index] || nepali;
        return window.JyotishLanguage?.digits
            ? window.JyotishLanguage.digits(translated, language)
            : translated;
    }

    function setStatus(message, error = false) {
        lastStatusMessage = message;
        lastStatusError = error;
        if (!locationStatus) return;
        locationStatus.textContent = localizedText(message);
        locationStatus.style.color = error ? "#c62828" : "";
    }

    function getName(item) {
        const language = currentLanguage();
        const nepali = item.name_ne || "";
        const english = item.name_en || "";
        // Place names are proper nouns: use the canonical English spelling
        // when Hindi/Sanskrit-specific names are not supplied by the dataset.
        const name = language === "ne"
            ? (nepali || english || "Unknown")
            : (english || nepali || "Unknown");

        const typeNe = item.type_ne || "";
        const typeEn = item.type_en || "";
        if (!typeNe && !typeEn) return name;

        const typeTranslations = {
            "गाउँपालिका": ["ग्रामपालिका", "Rural Municipality", "ग्रामप्रशासनम्"],
            "नगरपालिका": ["नगरपालिका", "Municipality", "नगरपालिका"],
            "उपमहानगरपालिका": ["उपमहानगरपालिका", "Sub-Metropolitan City", "उपनगरपालिका"],
            "महानगरपालिका": ["महानगरपालिका", "Metropolitan City", "महानगरपालिका"]
        };

        const translatedType = language === "en"
            ? (typeEn || typeNe)
            : (typeTranslations[typeNe]?.[
                { hi: 0, sa: 2 }[language]
            ] || typeNe || typeEn);

        return translatedType ? `${name} (${translatedType})` : name;
    }

    function applyLocationLanguage() {
        [provinceSelect, districtSelect, localSelect].forEach(select => {
            Array.from(select.options).forEach(option => {
                if (option.dataset.labelNe !== undefined) {
                    option.textContent = localizedText(option.dataset.labelNe);
                } else if (option.dataset.nameNe !== undefined) {
                    option.textContent = getName({
                        name_ne: option.dataset.nameNe,
                        name_en: option.dataset.nameEn,
                        type_ne: option.dataset.typeNe,
                        type_en: option.dataset.typeEn
                    });
                }
            });
        });
        if (lastStatusMessage) {
            setStatus(lastStatusMessage, lastStatusError);
        }
        if (provinceSelect.value && districtSelect.value && localSelect.value) {
            updateBirthPlace();
        }
    }

    function resetSelect(select, label) {
        select.innerHTML = "";
        const option = document.createElement("option");
        option.value = "";
        option.dataset.labelNe = label;
        option.textContent = localizedText(label);
        select.appendChild(option);
        select.disabled = true;
    }

    async function fetchData(url) {
        const response = await fetch(url);

        if (!response.ok) {
            throw new Error("स्थानसम्बन्धी जानकारी प्राप्त हुन सकेन।");
        }

        const data = await response.json();

        if (!data.success) {
            throw new Error(
                data.error || "स्थानको जानकारी उपलब्ध छैन।"
            );
        }

        return data.results || [];
    }

    function addOptions(select, items) {
        items.forEach(item => {
            const option = document.createElement("option");
            option.value = item.code;
            option.textContent = getName(item);

            option.dataset.nameNe = item.name_ne || "";
            option.dataset.nameEn = item.name_en || "";
            option.dataset.typeNe = item.type_ne || "";
            option.dataset.typeEn = item.type_en || "";
            option.dataset.latitude = item.latitude ?? "";
            option.dataset.longitude = item.longitude ?? "";
            option.dataset.coordinatesAvailable =
                String(Boolean(item.coordinates_available));
            option.dataset.coordinateType = item.coordinate_type || "";
            option.dataset.fhirCode = item.fhir_code || "";
            option.dataset.fhirMatchStatus = item.fhir_match_status || "";

            select.appendChild(option);
        });

        select.disabled = items.length === 0;
    }

    async function loadProvinces() {
        resetSelect(provinceSelect, "प्रदेश छान्नुहोस्");
        resetSelect(districtSelect, "पहिले प्रदेश छान्नुहोस्");
        resetSelect(localSelect, "पहिले जिल्ला छान्नुहोस्");

        setStatus("प्रदेशहरूको सूची लोड हुँदैछ...");

        try {
            const provinces = await fetchData(
                `${API}/provinces`
            );

            addOptions(provinceSelect, provinces);

            setStatus(
                provinces.length
                    ? "प्रदेश छान्नुहोस्।"
                    : "प्रदेशको सूची उपलब्ध छैन।",
                !provinces.length
            );

        } catch (error) {
            setStatus(error.message, true);
        }
    }

    async function loadDistricts(provinceCode) {
        resetSelect(districtSelect, "जिल्ला छान्नुहोस्");
        resetSelect(localSelect, "पहिले जिल्ला छान्नुहोस्");

        if (!provinceCode) return;

        setStatus("जिल्लाहरू लोड हुँदैछन्...");

        try {
            const districts = await fetchData(
                `${API}/districts?province_code=${encodeURIComponent(provinceCode)}`
            );

            addOptions(districtSelect, districts);

            setStatus(
                districts.length
                    ? "अब जिल्ला छान्नुहोस्।"
                    : "यस प्रदेशको जिल्ला सूची उपलब्ध छैन।",
                !districts.length
            );

        } catch (error) {
            setStatus(error.message, true);
        }
    }

    async function loadLocalLevels(districtCode, provinceCode) {
        resetSelect(localSelect, "स्थानीय तह छान्नुहोस्");

        if (!districtCode) return;

        setStatus("स्थानीय तहहरू लोड हुँदैछन्...");

        try {
            const params = new URLSearchParams({
                district_code: districtCode,
                province_code: provinceCode
            });

            const localLevels = await fetchData(
                `${API}/local-levels?${params.toString()}`
            );

            addOptions(localSelect, localLevels);

            setStatus(
                localLevels.length
                    ? "अब आफ्नो स्थानीय तह छान्नुहोस्।"
                    : "स्थानीय तहको सूची उपलब्ध छैन।",
                !localLevels.length
            );

        } catch (error) {
            setStatus(error.message, true);
        }
    }

    function updateBirthPlace() {
        const provinceOption =
            provinceSelect.options[provinceSelect.selectedIndex];
        const districtOption =
            districtSelect.options[districtSelect.selectedIndex];
        const localOption =
            localSelect.options[localSelect.selectedIndex];

        if (
            !provinceSelect.value ||
            !districtSelect.value ||
            !localSelect.value
        ) {
            return;
        }

        const provinceName =
            provinceOption.dataset.nameEn || provinceOption.textContent;
        const districtName =
            districtOption.dataset.nameEn || districtOption.textContent;
        const localName =
            localOption.dataset.nameEn || localOption.textContent;

        const displayProvinceName = getName({
            name_ne: provinceOption.dataset.nameNe,
            name_en: provinceOption.dataset.nameEn
        });
        const displayDistrictName = getName({
            name_ne: districtOption.dataset.nameNe,
            name_en: districtOption.dataset.nameEn
        });
        const displayLocalName = getName({
            name_ne: localOption.dataset.nameNe,
            name_en: localOption.dataset.nameEn,
            type_ne: localOption.dataset.typeNe,
            type_en: localOption.dataset.typeEn
        });

        const latitudeText = localOption.dataset.latitude;
        const longitudeText = localOption.dataset.longitude;
        const latitude = Number(latitudeText);
        const longitude = Number(longitudeText);

        if (
            !localOption.dataset.coordinatesAvailable ||
            localOption.dataset.coordinatesAvailable !== "true" ||
            latitudeText === "" ||
            longitudeText === "" ||
            !Number.isFinite(latitude) ||
            !Number.isFinite(longitude)
        ) {
            setStatus("यस स्थानीय तहको निर्देशांक उपलब्ध छैन।", true);
            return;
        }

        const place = [
            localName,
            districtName,
            provinceName,
            "Nepal"
        ].join(", ");

        const countryName = ({ ne: "नेपाल", hi: "नेपाल", en: "Nepal", sa: "नेपालदेशः" })[currentLanguage()];
        const displayPlace = [
            displayLocalName,
            displayDistrictName,
            displayProvinceName,
            countryName
        ].join(", ");

        if (birthPlace) {
            birthPlace.value = displayPlace;
        }

        document.dispatchEvent(new CustomEvent(
            "nepal-location-selected",
            {
                detail: {
                    name: localName,
                    admin1: districtName + ", " + provinceName,
                    display_name: displayLocalName,
                    display_admin1: displayDistrictName + ", " + displayProvinceName,
                    country: "Nepal",
                    display_country: countryName,
                    lat: latitude,
                    lon: longitude,
                    timezone: "Asia/Kathmandu",
                    code: localOption.value,
                    fhir_code: localOption.dataset.fhirCode || null,
                    fhir_match_status:
                        localOption.dataset.fhirMatchStatus || null,
                    coordinate_type:
                        localOption.dataset.coordinateType || null
                }
            }
        ));

        setStatus("स्थान र निर्देशांक सफलतापूर्वक चयन भयो।");
    }

    provinceSelect.addEventListener("change", async function () {
        await loadDistricts(this.value);
    });

    districtSelect.addEventListener("change", async function () {
        await loadLocalLevels(
            this.value,
            provinceSelect.value
        );
    });

    localSelect.addEventListener("change", function () {
        updateBirthPlace();
    });

    document.addEventListener("jyotishLanguageChanged", applyLocationLanguage);
    applyLocationLanguage();

    loadProvinces();

})();
