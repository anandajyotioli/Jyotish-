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

    function setStatus(message, error = false) {
        if (!locationStatus) return;

        locationStatus.textContent = message;
        locationStatus.style.color = error ? "#c62828" : "";
    }

    function getName(item) {
        const nepali = item.name_ne || "";
        const english = item.name_en || "";

        if (nepali && english) {
            return `${nepali} (${english})`;
        }

        return nepali || english || "Unknown";
    }

    function resetSelect(select, label) {
        select.innerHTML = "";

        const option = document.createElement("option");
        option.value = "";
        option.textContent = label;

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

        if (birthPlace) {
            birthPlace.value = place;
        }

        document.dispatchEvent(new CustomEvent(
            "nepal-location-selected",
            {
                detail: {
                    name: localName,
                    admin1: districtName + ", " + provinceName,
                    country: "Nepal",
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

    loadProvinces();

})();
