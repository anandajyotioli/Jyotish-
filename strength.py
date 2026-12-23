"""
NEPALI JYOTISH
Parashari Ashtakavarga Calculation Engine

Features:
- Bhinnashtakavarga (BAV)
- Sarvashtakavarga (SAV)
- Trikona Shodhana
- Ekadhipatya Shodhana
- Shodhya Pinda

Sign indexes:
0 = Mesha (Aries)
11 = Meena (Pisces)

The original BAV and SAV response structures are preserved.
"""

import math


# ==================================================
# CONFIGURATION
# ==================================================

PLANETS = (
    "Sun",
    "Moon",
    "Mars",
    "Mercury",
    "Jupiter",
    "Venus",
    "Saturn",
)

CONTRIBUTORS = PLANETS + ("Ascendant",)

# Signs ruled by the same classical planet.
# Cancer and Leo do not have paired signs.
DUAL_SIGN_PAIRS = (
    (0, 7),    # Mars: Aries - Scorpio
    (1, 6),    # Venus: Taurus - Libra
    (2, 5),    # Mercury: Gemini - Virgo
    (8, 11),   # Jupiter: Sagittarius - Pisces
    (9, 10),   # Saturn: Capricorn - Aquarius
)


# ==================================================
# CLASSICAL ASHTAKAVARGA CONTRIBUTION RULES
# ==================================================

ASHTAKAVARGA_RULES = {

    "Sun": {
        "Sun": [1, 2, 4, 7, 8, 9, 10, 11],
        "Moon": [3, 6, 10, 11],
        "Mars": [1, 2, 4, 7, 8, 9, 10, 11],
        "Mercury": [3, 5, 6, 9, 10, 11, 12],
        "Jupiter": [5, 6, 9, 11],
        "Venus": [6, 7, 12],
        "Saturn": [1, 2, 4, 7, 8, 9, 10, 11],
        "Ascendant": [3, 4, 6, 10, 11, 12],
    },

    "Moon": {
        "Sun": [3, 6, 7, 8, 10, 11],
        "Moon": [1, 3, 6, 7, 10, 11],
        "Mars": [2, 3, 5, 6, 9, 10, 11],
        "Mercury": [1, 3, 4, 5, 7, 8, 10, 11],
        "Jupiter": [1, 4, 7, 8, 10, 11, 12],
        "Venus": [3, 4, 5, 7, 9, 10, 11],
        "Saturn": [3, 5, 6, 11],
        "Ascendant": [3, 6, 10, 11],
    },

    "Mars": {
        "Sun": [3, 5, 6, 10, 11],
        "Moon": [3, 6, 11],
        "Mars": [1, 2, 4, 7, 8, 10, 11],
        "Mercury": [3, 5, 6, 11],
        "Jupiter": [6, 10, 11, 12],
        "Venus": [6, 8, 11, 12],
        "Saturn": [1, 4, 7, 8, 9, 10, 11],
        "Ascendant": [1, 3, 6, 10, 11],
    },

    "Mercury": {
        "Sun": [5, 6, 9, 11, 12],
        "Moon": [2, 4, 6, 8, 10, 11],
        "Mars": [1, 2, 4, 7, 8, 9, 10, 11],
        "Mercury": [1, 3, 5, 6, 9, 10, 11, 12],
        "Jupiter": [6, 8, 11, 12],
        "Venus": [1, 2, 3, 4, 5, 8, 9, 11],
        "Saturn": [1, 2, 4, 7, 8, 9, 10, 11],
        "Ascendant": [1, 2, 4, 6, 8, 10, 11],
    },

    "Jupiter": {
        "Sun": [1, 2, 3, 4, 7, 8, 9, 10, 11],
        "Moon": [2, 5, 7, 9, 11],
        "Mars": [1, 2, 4, 7, 8, 10, 11],
        "Mercury": [1, 2, 4, 5, 6, 9, 10, 11],
        "Jupiter": [1, 2, 3, 4, 7, 8, 10, 11],
        "Venus": [2, 5, 6, 9, 10, 11],
        "Saturn": [3, 5, 6, 12],
        "Ascendant": [1, 2, 4, 5, 6, 7, 9, 10, 11],
    },

    "Venus": {
        "Sun": [8, 11, 12],
        "Moon": [1, 2, 3, 4, 5, 8, 9, 11, 12],
        "Mars": [3, 4, 6, 9, 11, 12],
        "Mercury": [3, 5, 6, 9, 11],
        "Jupiter": [5, 8, 9, 10, 11],
        "Venus": [1, 2, 3, 4, 5, 8, 9, 10, 11],
        "Saturn": [3, 4, 5, 8, 9, 10, 11],
        "Ascendant": [1, 2, 3, 4, 5, 8, 9, 11],
    },

    "Saturn": {
        "Sun": [1, 2, 4, 7, 8, 10, 11],
        "Moon": [3, 6, 11],
        "Mars": [3, 5, 6, 10, 11, 12],
        "Mercury": [6, 8, 9, 10, 11, 12],
        "Jupiter": [5, 6, 11, 12],
        "Venus": [6, 11, 12],
        "Saturn": [3, 5, 6, 11],
        "Ascendant": [1, 3, 4, 6, 10, 11],
    },
}


# ==================================================
# SHODHYA PINDA MULTIPLIERS
# ==================================================

RASHI_MULTIPLIERS = (
    7, 10, 8, 4, 10, 5,
    7, 8, 9, 5, 11, 12,
)

GRAHA_MULTIPLIERS = {
    "Sun": 5,
    "Moon": 5,
    "Mars": 8,
    "Mercury": 5,
    "Jupiter": 10,
    "Venus": 7,
    "Saturn": 5,
}


# ==================================================
# VALIDATION HELPERS
# ==================================================

def _integer(value, label, minimum=None, maximum=None):
    """Validate an actual integer value without truncating decimals."""

    if isinstance(value, bool):
        raise ValueError(
            f"Invalid integer for {label}."
        )

    try:
        numeric = float(value)

    except (TypeError, ValueError, OverflowError):
        raise ValueError(
            f"Invalid integer for {label}."
        )

    if not math.isfinite(numeric) or not numeric.is_integer():
        raise ValueError(
            f"{label} must be a finite integer."
        )

    number = int(numeric)

    if minimum is not None and number < minimum:
        raise ValueError(
            f"{label} must be >= {minimum}."
        )

    if maximum is not None and number > maximum:
        raise ValueError(
            f"{label} must be <= {maximum}."
        )

    return number


def validate_sign(sign, label="sign"):
    return _integer(
        sign,
        label,
        minimum=0,
        maximum=11,
    )


def _positions_to_signs(
    positions,
    require_ascendant=False
):
    """Extract validated sign indexes from planetary positions."""

    if not isinstance(positions, dict):
        raise ValueError(
            "Planet positions must be a dictionary."
        )

    signs = {}

    for planet in PLANETS:

        data = positions.get(planet)

        if (
            not isinstance(data, dict)
            or "sign_index" not in data
        ):
            raise ValueError(
                f"Missing or invalid planetary position: {planet}."
            )

        signs[planet] = validate_sign(
            data["sign_index"],
            planet,
        )

    if require_ascendant:

        data = positions.get("Ascendant")

        if (
            not isinstance(data, dict)
            or "sign_index" not in data
        ):
            raise ValueError(
                "Missing Ascendant sign_index."
            )

        signs["Ascendant"] = validate_sign(
            data["sign_index"],
            "Ascendant",
        )

    return signs


def _validate_bav(bav):
    """Validate all seven Bhinnashtakavarga tables."""

    if not isinstance(bav, dict):
        raise ValueError(
            "BAV must be a dictionary."
        )

    validated = {}

    for planet in PLANETS:

        data = bav.get(planet)

        if (
            not isinstance(data, dict)
            or not isinstance(data.get("bindus"), (list, tuple))
        ):
            raise ValueError(
                f"Missing or invalid BAV table: {planet}."
            )

        if len(data["bindus"]) != 12:
            raise ValueError(
                f"{planet} BAV must contain 12 signs."
            )

        bindus = [
            _integer(
                value,
                f"{planet} bindu",
                minimum=0,
            )
            for value in data["bindus"]
        ]

        validated[planet] = {
            "bindus": bindus,
            "total": sum(bindus),
        }

    return validated


# ==================================================
# BHINNASHTAKAVARGA
# ==================================================

def calculate_bhinnashtakavarga(
    positions,
    ascendant_sign
):
    """Calculate seven planetary BAV tables."""

    signs = _positions_to_signs(positions)

    signs["Ascendant"] = validate_sign(
        ascendant_sign,
        "Ascendant",
    )

    result = {}

    for target in PLANETS:

        bindus = [0] * 12

        for contributor in CONTRIBUTORS:

            contributor_sign = signs[contributor]

            for distance in ASHTAKAVARGA_RULES[target][contributor]:

                target_sign = (
                    contributor_sign + distance - 1
                ) % 12

                bindus[target_sign] += 1

        result[target] = {
            "bindus": bindus,
            "total": sum(bindus),
        }

    return result


# ==================================================
# SARVASHTAKAVARGA
# ==================================================

def calculate_sarvashtakavarga(bav):
    """Calculate SAV by adding seven planetary BAV tables."""

    tables = _validate_bav(bav)

    totals = [
        sum(
            tables[planet]["bindus"][index]
            for planet in PLANETS
        )
        for index in range(12)
    ]

    return {
        "bindus": totals,
        "total": sum(totals),
    }


# ==================================================
# ASHTAKAVARGA ANALYSIS
# ==================================================

def analyze_ashtakavarga(bav, sav):
    """Provide descriptive SAV levels using heuristic thresholds."""

    _validate_bav(bav)

    if (
        not isinstance(sav, dict)
        or not isinstance(sav.get("bindus"), (list, tuple))
        or len(sav["bindus"]) != 12
    ):
        raise ValueError(
            "SAV must contain 12 sign totals."
        )

    analysis = {}

    for index, value in enumerate(sav["bindus"]):

        bindu = _integer(
            value,
            f"SAV sign {index}",
            minimum=0,
        )

        if bindu >= 35:

            level = "उच्च बिन्दु"
            meaning = "सापेक्ष रूपमा बलियो समर्थन"

        elif bindu >= 28:

            level = "मध्यमभन्दा राम्रो"
            meaning = "सामान्यतः अनुकूल समर्थन"

        elif bindu >= 25:

            level = "मध्यम"
            meaning = "मिश्रित परिणाम"

        else:

            level = "कम बिन्दु"
            meaning = "थप सावधानीपूर्वक विश्लेषण आवश्यक"

        analysis[str(index)] = {
            "sign_index": index,
            "bindus": bindu,
            "level": level,
            "meaning": meaning,
        }

    return analysis


# ==================================================
# TRIKONA SHODHANA
# ==================================================

def calculate_trikona_shodhana(bav):
    """
    Perform Trikona Shodhana on the original BAV tables.

    Trikona groups:
    Mesha, Simha, Dhanu
    Vrish, Kanya, Makar
    Mithun, Tula, Kumbha
    Karkat, Vrishchik, Meen
    """

    tables = _validate_bav(bav)

    groups = (
        (0, 4, 8),
        (1, 5, 9),
        (2, 6, 10),
        (3, 7, 11),
    )

    result = {}

    for planet in PLANETS:

        bindus = list(
            tables[planet]["bindus"]
        )

        for group in groups:

            values = [
                bindus[index]
                for index in group
            ]

            # If any member is zero, this group
            # remains unchanged under this rule.

            if 0 in values:
                continue

            minimum = min(values)

            for index in group:
                bindus[index] -= minimum

        result[planet] = {
            "bindus": bindus,
            "total": sum(bindus),
        }

    return result


# ==================================================
# EKADHIPATYA SHODHANA
# ==================================================

def calculate_ekadhipatya_shodhana(
    trikona_bav,
    positions
):
    """
    Perform Ekadhipatya Shodhana after Trikona Shodhana.

    The seven classical planets determine occupied signs.
    Rahu and Ketu are excluded from occupancy.
    """

    tables = _validate_bav(trikona_bav)

    signs = _positions_to_signs(positions)

    occupied = set(signs.values())

    result = {}

    for planet in PLANETS:

        bindus = list(
            tables[planet]["bindus"]
        )

        for sign_a, sign_b in DUAL_SIGN_PAIRS:

            a = bindus[sign_a]
            b = bindus[sign_b]

            occupied_a = sign_a in occupied
            occupied_b = sign_b in occupied

            # If either sign has zero bindus,
            # no subtraction is required.

            if a == 0 or b == 0:
                continue

            # Both signs occupied:
            # no Ekadhipatya subtraction.

            if occupied_a and occupied_b:
                continue

            # Both signs unoccupied:
            # subtract the smaller value from both.
            # The smaller becomes zero and the larger
            # retains only the difference.

            if not occupied_a and not occupied_b:

                minimum = min(a, b)

                bindus[sign_a] = a - minimum
                bindus[sign_b] = b - minimum

            # Only sign A occupied:
            # subtract A's bindus from unoccupied B.

            elif occupied_a:

                bindus[sign_b] = max(
                    0,
                    b - a,
                )

            # Only sign B occupied:
            # subtract B's bindus from unoccupied A.

            else:

                bindus[sign_a] = max(
                    0,
                    a - b,
                )

        result[planet] = {
            "bindus": bindus,
            "total": sum(bindus),
        }

    return result


# ==================================================
# SHODHYA PINDA
# ==================================================

def calculate_shodhya_pinda(
    shodhita_bav,
    positions
):
    """Calculate Rashi Pinda, Graha Pinda and total Shodhya Pinda."""

    tables = _validate_bav(shodhita_bav)

    signs = _positions_to_signs(positions)

    result = {}

    for target in PLANETS:

        bindus = tables[target]["bindus"]

        rashi_pinda = sum(
            bindus[index] * RASHI_MULTIPLIERS[index]
            for index in range(12)
        )

        graha_pinda = sum(
            bindus[signs[planet]] * GRAHA_MULTIPLIERS[planet]
            for planet in PLANETS
        )

        result[target] = {
            "rashi_pinda": rashi_pinda,
            "graha_pinda": graha_pinda,
            "shodhya_pinda": (
                rashi_pinda + graha_pinda
            ),
        }

    return result


# ==================================================
# COMPLETE ASHTAKAVARGA ENGINE
# ==================================================


def _build_ashtakavarga_i18n(analysis, notes):
    levels = {
        "उच्च बिन्दु": {
            "ne": ("उच्च बिन्दु", "सापेक्ष रूपमा बलियो समर्थन"),
            "hi": ("उच्च बिंदु", "अपेक्षाकृत मजबूत समर्थन"),
            "en": ("High points", "Relatively strong support"),
            "sa": ("उच्चबिन्दवः", "तुलनया दृढं समर्थनम्"),
        },
        "मध्यमभन्दा राम्रो": {
            "ne": ("मध्यमभन्दा राम्रो", "सामान्यतः अनुकूल समर्थन"),
            "hi": ("औसत से बेहतर", "सामान्यतः अनुकूल समर्थन"),
            "en": ("Above average", "Generally favorable support"),
            "sa": ("औसतात् श्रेष्ठम्", "सामान्यतः अनुकूलं समर्थनम्"),
        },
        "मध्यम": {
            "ne": ("मध्यम", "मिश्रित परिणाम"),
            "hi": ("मध्यम", "मिश्रित परिणाम"),
            "en": ("Moderate", "Mixed results"),
            "sa": ("मध्यमम्", "मिश्रितानि फलानि"),
        },
        "कम बिन्दु": {
            "ne": ("कम बिन्दु", "थप सावधानीपूर्वक विश्लेषण आवश्यक"),
            "hi": ("कम बिंदु", "अधिक सावधानीपूर्वक विश्लेषण आवश्यक"),
            "en": ("Low points", "Further cautious analysis is needed"),
            "sa": ("अल्पबिन्दवः", "अधिकं सावधानतया विश्लेषणम् आवश्यकम्"),
        },
    }

    notes_by_language = {
        "ne": list(notes),
        "hi": [
            "मूल BAV और SAV सुरक्षित रखे गए हैं; शोधन के प्रत्येक चरण अलग लौटाए जाते हैं।",
            "राशि सूचकांक ०=मेष से ११=मीन तक हैं; योगदान की दूरी १-आधारित है।",
            "त्रिकोण शोधन मूल BAV के बाद और एकाधिपत्य शोधन उसके बाद किया जाता है।",
            "एकाधिपत्य शोधन में केवल सात शास्त्रीय ग्रहों का उपयोग होता है; राहु/केतु शामिल नहीं हैं।",
            "शोध्य पिण्ड एकाधिपत्य शोधन के बाद के BAV तथा प्रचलित राशि/ग्रह गुणकों से निकाला जाता है।",
            "SAV के उच्च/मध्यम/कम स्तर व्याख्यात्मक अनुमान हैं, सार्वभौमिक शास्त्रीय सीमाएँ नहीं।",
            "परंपरागत ग्रंथों और संप्रदायों के अनुसार कुछ गणना नियम भिन्न हो सकते हैं।",
        ],
        "en": [
            "Original BAV and SAV are preserved; each purification stage is returned separately.",
            "Sign indices run from 0=Aries to 11=Pisces; contribution distances are 1-based.",
            "Trikona Shodhana is performed after original BAV, followed by Ekadhipatya Shodhana.",
            "Ekadhipatya Shodhana uses only the seven classical planets for occupancy; Rahu and Ketu are excluded.",
            "Shodhya Pinda is derived from BAV after Ekadhipatya Shodhana and the traditional sign/planet multipliers.",
            "High, moderate, and low SAV levels are interpretive heuristics, not universal classical thresholds.",
            "Some calculation rules may differ across traditional texts and schools.",
        ],
        "sa": [
            "मूलं BAV तथा SAV सुरक्षिते स्तः; शोधनस्य प्रत्येकः चरणः पृथक् प्रदर्श्यते।",
            "राशिसूचकाङ्काः ०=मेषतः ११=मीनपर्यन्ताः सन्ति; योगदानदूरत्वं प्रथमाधारितम् अस्ति।",
            "मूल BAV अनन्तरं त्रिकोणशोधनं, ततः एकाधिपत्यशोधनं क्रियते।",
            "एकाधिपत्यशोधने स्थाननिर्णयाय सप्त शास्त्रीयग्रहाः एव प्रयुज्यन्ते; राहुकेतू न समाविष्टौ।",
            "शोध्यपिण्डः एकाधिपत्यशोधनानन्तरस्य BAV तथा पारम्परिकराशिग्रहगुणकैः गणितः।",
            "SAV इत्यस्य उच्चमध्यमनीचस्तराः व्याख्यात्मकाः अनुमानाः सन्ति, न सार्वत्रिकाः शास्त्रीयमर्यादाः।",
            "पारम्परिकग्रन्थेषु सम्प्रदायेषु च केचन गणनानियमाः भिन्नाः भवितुम् अर्हन्ति।",
        ],
    }

    analysis_i18n = {}
    for language in ("ne", "hi", "en", "sa"):
        localized = {}
        for index, item in analysis.items():
            row = dict(item)
            translated = levels.get(item.get("level"), {}).get(language)
            if translated:
                row["level"], row["meaning"] = translated
            localized[str(index)] = row
        analysis_i18n[language] = localized

    return {
        "analysis_i18n": analysis_i18n,
        "notes_i18n": notes_by_language,
    }


def calculate_ashtakavarga(
    positions,
    ascendant_sign
):
    """
    Complete Ashtakavarga calculation.

    Original BAV and SAV are preserved.
    Shodhana stages are returned separately.
    """

    # 1. Original BAV

    bav = calculate_bhinnashtakavarga(
        positions,
        ascendant_sign,
    )

    # 2. Original SAV

    sav = calculate_sarvashtakavarga(
        bav
    )

    # 3. SAV analysis

    analysis = analyze_ashtakavarga(
        bav,
        sav,
    )

    # 4. Trikona Shodhana

    trikona = calculate_trikona_shodhana(
        bav
    )

    trikona_sav = calculate_sarvashtakavarga(
        trikona
    )

    # 5. Ekadhipatya Shodhana

    ekadhipatya = calculate_ekadhipatya_shodhana(
        trikona,
        positions,
    )

    ekadhipatya_sav = calculate_sarvashtakavarga(
        ekadhipatya
    )

    # 6. Shodhya Pinda

    shodhya_pinda = calculate_shodhya_pinda(
        ekadhipatya,
        positions,
    )

    result = {

        "bhinnashtakavarga": bav,

        "sarvashtakavarga": sav,

        "analysis": analysis,

        "trikona_shodhana": {
            "bhinnashtakavarga": trikona,
            "sarvashtakavarga": trikona_sav,
        },

        "ekadhipatya_shodhana": {
            "bhinnashtakavarga": ekadhipatya,
            "sarvashtakavarga": ekadhipatya_sav,
        },

        "shodhya_pinda": shodhya_pinda,

        "notes": [

            "मूल BAV र SAV सुरक्षित राखिएको छ; शोधनका प्रत्येक चरण अलग छन्।",

            "राशि सूचक ०=मेषदेखि ११=मीनसम्म छन्; योगदान दूरी १-आधारित छ।",

            "त्रिकोण शोधन मूल BAV पछि र एकाधिपत्य शोधन त्यसपछि गरिएको छ।",

            "एकाधिपत्य शोधनमा सात शास्त्रीय ग्रह मात्र occupancy का लागि प्रयोग हुन्छन्; राहु/केतु समावेश छैनन्।",

            "शोधन पिण्ड एकाधिपत्य शोधनपछिको BAV र प्रचलित राशि/ग्रह गुणकबाट निकालिएको हो।",

            "SAV का उच्च/मध्यम/कम स्तर व्याख्यात्मक heuristics हुन्, सार्वभौमिक शास्त्रीय सीमा होइनन्।",

            "परम्परागत पाठ र सम्प्रदायअनुसार केही गणना नियम फरक हुन सक्छन्।",

        ],

    }
    localized = _build_ashtakavarga_i18n(result['analysis'], result['notes'])
    result.update(localized)
    return result
