"""
Nepali Jyotish
Ashtakavarga Calculation Engine

Features:
- Seven planetary Bhinnashtakavarga (BAV)
- Sarvashtakavarga (SAV)
- 12-sign bindu tables
- Total bindus
- Classical Parashari contributor rules

Input:
Planet sign positions and Ascendant sign index.
"""

PLANETS = [
    "Sun",
    "Moon",
    "Mars",
    "Mercury",
    "Jupiter",
    "Venus",
    "Saturn"
]

CONTRIBUTORS = [
    "Sun",
    "Moon",
    "Mars",
    "Mercury",
    "Jupiter",
    "Venus",
    "Saturn",
    "Ascendant"
]

# Benefic positions counted from each contributor.
# Positions are counted from 1 to 12.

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


def relative_position(target_sign, contributor_sign):
    """
    Returns zodiacal distance from contributor to target.
    Result is 1 to 12.
    """

    return ((target_sign - contributor_sign) % 12) + 1


def calculate_bhinnashtakavarga(positions, ascendant_sign):
    """
    Calculate individual planetary BAV tables.

    positions:
        {
            "Sun": {"sign_index": 0},
            ...
        }

    ascendant_sign:
        Integer from 0 to 11.
    """

    contributor_signs = {}

    for planet in PLANETS:
        if planet not in positions:
            raise ValueError(
                f"Missing planetary position: {planet}"
            )

        sign = positions[planet].get("sign_index")

        if sign is None or not 0 <= int(sign) <= 11:
            raise ValueError(
                f"Invalid sign index for {planet}"
            )

        contributor_signs[planet] = int(sign)

    if not 0 <= int(ascendant_sign) <= 11:
        raise ValueError("Invalid Ascendant sign index.")

    contributor_signs["Ascendant"] = int(ascendant_sign)

    results = {}

    for target_planet in PLANETS:

        bindus = [0] * 12

        rules = ASHTAKAVARGA_RULES[target_planet]

        for contributor in CONTRIBUTORS:

            contributor_sign = contributor_signs[contributor]

            allowed_positions = rules[contributor]

            for position in allowed_positions:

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
    """
    Calculate Sarvashtakavarga by adding
    the seven planetary BAV tables.
    """

    sav = [0] * 12

    for planet in PLANETS:

        if planet not in bav:
            raise ValueError(
                f"Missing BAV table: {planet}"
            )

        bindus = bav[planet]["bindus"]

        if len(bindus) != 12:
            raise ValueError(
                f"Invalid BAV table for {planet}"
            )

        for index in range(12):
            sav[index] += bindus[index]

    return {
        "bindus": sav,
        "total": sum(sav)
    }

   def analyze_ashtakavarga(bav, sav):
    """
    Basic traditional bindu interpretation.

    These are general indicators, not a complete
    prediction or substitute for detailed analysis.
    """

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
            meaning = "अधिक सावधानीपूर्वक विश्लेषण आवश्यक"

        analysis[str(index)] = {
            "sign_index": index,
            "bindus": bindu,
            "level": level,
            "meaning": meaning
        }

    return analysis
   
def calculate_trikona_shodhana(bav):
    """
    Apply Parashari Trikona Shodhana
    separately to each planet's BAV.
    """

    trikona_groups = [
        (0, 4, 8),    # मेष, सिंह, धनु
        (1, 5, 9),    # वृष, कन्या, मकर
        (2, 6, 10),   # मिथुन, तुला, कुम्भ
        (3, 7, 11)    # कर्कट, वृश्चिक, मीन
    ]

    result = {}

    for planet, data in bav.items():

        bindus = list(data["bindus"])

        if len(bindus) != 12:
            raise ValueError(
                f"Invalid BAV table for {planet}"
            )

        for group in trikona_groups:

            values = [
                bindus[index]
                for index in group
            ]

            # कुनै एक राशि शून्य भए शोधन हुँदैन
            if 0 in values:
                continue

            minimum = min(values)

            # तीनवटै राशिबाट न्यूनतम बिन्दु घटाउने
            for index in group:
                bindus[index] -= minimum

        result[planet] = {
            "bindus": bindus,
            "total": sum(bindus)
        }

    return result
    def calculate_ashtakavarga(positions, ascendant_sign):

    bav = calculate_bhinnashtakavarga(
        positions,
        ascendant_sign
    )

    sav = calculate_sarvashtakavarga(bav)

    analysis = analyze_ashtakavarga(
        bav,
        sav
    )

    # Trikona Shodhana
    trikona_bav = calculate_trikona_shodhana(bav)

    # Shodhana पछि नयाँ SAV
    trikona_sav = calculate_sarvashtakavarga(
        trikona_bav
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

        "notes": [
            "मूल BAV र SAV सुरक्षित राखिएको छ।",
            "सातै ग्रहको BAV मा त्रिकोण शोधन गरिएको छ।",
            "शोधन गरिएको BAV बाट नयाँ SAV निकालिएको छ।",
            "एकाधिपत्य शोधन अझै समावेश छैन।"
        ]
    }
