"""
Nepali Jyotish
Parashari Ashtakavarga Calculation Engine

Features:
- Seven planetary Bhinnashtakavarga (BAV)
- Sarvashtakavarga (SAV)
- Trikona Shodhana
- Ekadhipatya Shodhana
- 12-sign bindu tables
- Input validation

Note:
Shodhya Pinda is not included yet because traditional
published multiplier tables differ.
"""

PLANETS = [
    "Sun", "Moon", "Mars", "Mercury",
    "Jupiter", "Venus", "Saturn"
]

CONTRIBUTORS = PLANETS + ["Ascendant"]

# Dual-owned sign pairs:
# Mars: Aries, Scorpio
# Venus: Taurus, Libra
# Mercury: Gemini, Virgo
# Jupiter: Sagittarius, Pisces
# Saturn: Capricorn, Aquarius

DUAL_SIGN_PAIRS = [
    (0, 7),    # Aries - Scorpio
    (1, 6),    # Taurus - Libra
    (2, 5),    # Gemini - Virgo
    (8, 11),   # Sagittarius - Pisces
    (9, 10)    # Capricorn - Aquarius
]

ASHTAKAVARGA_RULES = {
    "Sun": {
        "Sun": [1, 2, 4, 7, 8, 9, 10, 11],
        "Moon": [3, 6, 10, 11],
        "Mars": [1, 2, 4, 7, 8, 9, 10, 11],
        "Mercury": [3, 5, 6, 9, 10, 11, 12],
        "Jupiter": [5, 6, 9, 11],
        "Venus": [6, 7, 12],
        "Saturn": [1, 2, 4, 7, 8, 9, 10, 11],
        "Ascendant": [3, 4, 6, 10, 11, 12]
    },

    "Moon": {
        "Sun": [3, 6, 7, 8, 10, 11],
        "Moon": [1, 3, 6, 7, 10, 11],
        "Mars": [2, 3, 5, 6, 9, 10, 11],
        "Mercury": [1, 3, 4, 5, 7, 8, 10, 11],
        "Jupiter": [1, 4, 7, 8, 10, 11, 12],
        "Venus": [3, 4, 5, 7, 9, 10, 11],
        "Saturn": [3, 5, 6, 11],
        "Ascendant": [3, 6, 10, 11]
    },

    "Mars": {
        "Sun": [3, 5, 6, 10, 11],
        "Moon": [3, 6, 11],
        "Mars": [1, 2, 4, 7, 8, 10, 11],
        "Mercury": [3, 5, 6, 11],
        "Jupiter": [6, 10, 11, 12],
        "Venus": [6, 8, 11, 12],
        "Saturn": [1, 4, 7, 8, 9, 10, 11],
        "Ascendant": [1, 3, 6, 10, 11]
    },

    "Mercury": {
        "Sun": [5, 6, 9, 11, 12],
        "Moon": [2, 4, 6, 8, 10, 11],
        "Mars": [1, 2, 4, 7, 8, 9, 10, 11],
        "Mercury": [1, 3, 5, 6, 9, 10, 11, 12],
        "Jupiter": [6, 8, 11, 12],
        "Venus": [1, 2, 3, 4, 5, 8, 9, 11],
        "Saturn": [1, 2, 4, 7, 8, 9, 10, 11],
        "Ascendant": [1, 2, 4, 6, 8, 10, 11]
    },

    "Jupiter": {
        "Sun": [1, 2, 3, 4, 7, 8, 9, 10, 11],
        "Moon": [2, 5, 7, 9, 11],
        "Mars": [1, 2, 4, 7, 8, 10, 11],
        "Mercury": [1, 2, 4, 5, 6, 9, 10, 11],
        "Jupiter": [1, 2, 3, 4, 7, 8, 10, 11],
        "Venus": [2, 5, 6, 9, 10, 11],
        "Saturn": [3, 5, 6, 12],
        "Ascendant": [1, 2, 4, 5, 6, 7, 9, 10, 11]
    },

    "Venus": {
        "Sun": [8, 11, 12],
        "Moon": [1, 2, 3, 4, 5, 8, 9, 11, 12],
        "Mars": [3, 4, 6, 9, 11, 12],
        "Mercury": [3, 5, 6, 9, 11],
        "Jupiter": [5, 8, 9, 10, 11],
        "Venus": [1, 2, 3, 4, 5, 8, 9, 10, 11],
        "Saturn": [3, 4, 5, 8, 9, 10, 11],
        "Ascendant": [1, 2, 3, 4, 5, 8, 9, 11]
    },

    "Saturn": {
        "Sun": [1, 2, 4, 7, 8, 10, 11],
        "Moon": [3, 6, 11],
        "Mars": [3, 5, 6, 10, 11, 12],
        "Mercury": [6, 8, 9, 10, 11, 12],
        "Jupiter": [5, 6, 11, 12],
        "Venus": [6, 11, 12],
        "Saturn": [3, 5, 6, 11],
        "Ascendant": [1, 3, 4, 6, 10, 11]
    }
}


def validate_sign(sign, label):
    try:
        sign = int(sign)
    except (TypeError, ValueError):
        raise ValueError(f"Invalid sign index for {label}")

    if not 0 <= sign <= 11:
        raise ValueError(f"Sign index must be 0 to 11: {label}")

    return sign


def relative_position(target_sign, contributor_sign):
    return ((target_sign - contributor_sign) % 12) + 1


def calculate_bhinnashtakavarga(positions, ascendant_sign):

    if not isinstance(positions, dict):
        raise ValueError("Planet positions must be a dictionary.")

    contributor_signs = {}

    for planet in PLANETS:

        if planet not in positions:
            raise ValueError(f"Missing planetary position: {planet}")

        data = positions[planet]

        if not isinstance(data, dict) or "sign_index" not in data:
            raise ValueError(f"Missing sign_index for {planet}")

        contributor_signs[planet] = validate_sign(
            data["sign_index"], planet
        )

    contributor_signs["Ascendant"] = validate_sign(
        ascendant_sign, "Ascendant"
    )

    results = {}

    for target_planet in PLANETS:

        bindus = [0] * 12
        rules = ASHTAKAVARGA_RULES[target_planet]

        for contributor in CONTRIBUTORS:

            contributor_sign = contributor_signs[contributor]

            for position in rules[contributor]:

                target_sign = (
                    contributor_sign + position - 1
                ) % 12

                bindus[target_sign] += 1

        results[target_planet] = {
            "bindus": bindus,
            "total": sum(bindus)
        }

    return results


def calculate_sarvashtakavarga(bav):

    sav = [0] * 12

    for planet in PLANETS:

        if planet not in bav:
            raise ValueError(f"Missing BAV table: {planet}")

        bindus = bav[planet].get("bindus")

        if not isinstance(bindus, list) or len(bindus) != 12:
            raise ValueError(f"Invalid BAV table for {planet}")

        for index, value in enumerate(bindus):

            if not isinstance(value, (int, float)) or value < 0:
                raise ValueError(f"Invalid bindu for {planet}")

            sav[index] += int(value)

    return {
        "bindus": sav,
        "total": sum(sav)
    }


def analyze_ashtakavarga(bav, sav):

    analysis = {}

    for index, bindu in enumerate(sav["bindus"]):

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
            "meaning": meaning
        }

    return analysis


def calculate_trikona_shodhana(bav):

    trikona_groups = [
        (0, 4, 8),
        (1, 5, 9),
        (2, 6, 10),
        (3, 7, 11)
    ]

    result = {}

    for planet, data in bav.items():

        bindus = list(data["bindus"])

        if len(bindus) != 12:
            raise ValueError(f"Invalid BAV table for {planet}")

        for group in trikona_groups:

            values = [bindus[index] for index in group]

            # यदि कुनै राशि शून्य छ भने न्यूनतम पनि शून्य हुन्छ।
            # त्यसैले कुनै बिन्दु घट्दैन।
            minimum = min(values)

            for index in group:
                bindus[index] -= minimum

        result[planet] = {
            "bindus": bindus,
            "total": sum(bindus)
        }

    return result


def calculate_ekadhipatya_shodhana(
    trikona_bav,
    positions
):
    """
    Apply Parashari Ekadhipatya Shodhana after
    Trikona Shodhana.

    Occupancy is checked using the seven classical
    planets: Sun, Moon, Mars, Mercury, Jupiter,
    Venus and Saturn.

    Rahu and Ketu are not counted as occupants here.
    """

    occupied_signs = set()

    for planet in PLANETS:

        if planet not in positions:
            raise ValueError(f"Missing planetary position: {planet}")

        sign = validate_sign(
            positions[planet]["sign_index"],
            planet
        )

        occupied_signs.add(sign)

    result = {}

    for planet, data in trikona_bav.items():

        bindus = list(data["bindus"])

        if len(bindus) != 12:
            raise ValueError(f"Invalid BAV table for {planet}")

        for sign_a, sign_b in DUAL_SIGN_PAIRS:

            value_a = bindus[sign_a]
            value_b = bindus[sign_b]

            occupied_a = sign_a in occupied_signs
            occupied_b = sign_b in occupied_signs

            # यदि कुनै एक राशि शून्य छ भने शोधन हुँदैन।
            if value_a == 0 or value_b == 0:
                continue

            # दुवै राशिमा ग्रह भए शोधन हुँदैन।
            if occupied_a and occupied_b:
                continue

            # दुवै राशि खाली भए:
            if not occupied_a and not occupied_b:

                smaller = min(value_a, value_b)

                bindus[sign_a] = smaller
                bindus[sign_b] = smaller

                continue

            # एउटा राशिमा ग्रह र अर्को खाली भए:
            if occupied_a and not occupied_b:

                bindus[sign_b] = max(
                    0,
                    value_b - value_a
                )

            elif occupied_b and not occupied_a:

                bindus[sign_a] = max(
                    0,
                    value_a - value_b
                )

        result[planet] = {
            "bindus": bindus,
            "total": sum(bindus)
        }

    return result


def calculate_ashtakavarga(positions, ascendant_sign):

    # Step 1: Original BAV
    bav = calculate_bhinnashtakavarga(
        positions,
        ascendant_sign
    )

    # Step 2: Original SAV
    sav = calculate_sarvashtakavarga(bav)

    # Step 3: Original SAV analysis
    analysis = analyze_ashtakavarga(bav, sav)

    # Step 4: Trikona Shodhana
    trikona_bav = calculate_trikona_shodhana(bav)

    trikona_sav = calculate_sarvashtakavarga(
        trikona_bav
    )

    # Step 5: Ekadhipatya Shodhana
    ekadhipatya_bav = calculate_ekadhipatya_shodhana(
        trikona_bav,
        positions
    )

    ekadhipatya_sav = calculate_sarvashtakavarga(
        ekadhipatya_bav
    )

    return {
        "success": True,

        "method": "Parashari Ashtakavarga",

        "bhinnashtakavarga": bav,

        "sarvashtakavarga": sav,

        "analysis": analysis,

        "trikona_shodhana": {
            "bhinnashtakavarga": trikona_bav,
            "sarvashtakavarga": trikona_sav
        },

        "ekadhipatya_shodhana": {
            "bhinnashtakavarga": ekadhipatya_bav,
            "sarvashtakavarga": ekadhipatya_sav
        },

        "notes": [
            "मूल BAV र SAV सुरक्षित राखिएको छ।",
            "त्रिकोण शोधन पाराशरी विधिअनुसार गरिएको छ।",
            "त्रिकोण शोधनपछि एकाधिपत्य शोधन गरिएको छ।",
            "एकाधिपत्य शोधनमा सात शास्त्रीय ग्रहको राशि उपस्थिति जाँचिएको छ।",
            "राहु र केतुलाई एकाधिपत्य शोधनको ग्रह उपस्थिति गणनामा समावेश गरिएको छैन।",
            "शोधन पिण्ड यस संस्करणमा समावेश छैन।",
            "शोधन गरिएको SAV लाई मूल SAV को विकल्पका रूपमा प्रयोग गर्नु हुँदैन।"
        ]
              }
