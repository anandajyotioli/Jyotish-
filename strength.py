"""
Nepali Jyotish
Parashari Ashtakavarga Calculation Engine

Features:
- Seven planetary Bhinnashtakavarga (BAV)
- Sarvashtakavarga (SAV)
- Trikona Shodhana
- Ekadhipatya Shodhana
- 12-sign bindu tables
- Strict input validation

Classical reference:
Brihat Parashara Hora Shastra
Chapter 67: Trikona Shodhana
Chapter 68: Ekadhipatya Shodhana

Shodhya Pinda is not included.
"""

PLANETS = [
    "Sun", "Moon", "Mars", "Mercury",
    "Jupiter", "Venus", "Saturn"
]

CONTRIBUTORS = PLANETS + ["Ascendant"]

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


# ==================================================
# VALIDATION
# ==================================================

def validate_integer(value, label, minimum=None, maximum=None):

    if isinstance(value, bool):
        raise ValueError(f"Invalid integer for {label}")

    if isinstance(value, int):
        number = value

    elif isinstance(value, str):
        try:
            number = int(value.strip())
        except ValueError:
            raise ValueError(f"Invalid integer for {label}")

    else:
        raise ValueError(f"Invalid integer for {label}")

    if minimum is not None and number < minimum:
        raise ValueError(f"{label} must be >= {minimum}")

    if maximum is not None and number > maximum:
        raise ValueError(f"{label} must be <= {maximum}")

    return number


def validate_sign(sign, label):

    return validate_integer(
        sign,
        label,
        minimum=0,
        maximum=11
    )


def validate_bindu(value, label):

    return validate_integer(
        value,
        label,
        minimum=0
    )


def validate_bav_table(bav):

    if not isinstance(bav, dict):
        raise ValueError("BAV must be a dictionary.")

    for planet in PLANETS:

        if planet not in bav:
            raise ValueError(f"Missing BAV table: {planet}")

        data = bav[planet]

        if not isinstance(data, dict):
            raise ValueError(f"Invalid BAV data: {planet}")

        bindus = data.get("bindus")

        if not isinstance(bindus, (list, tuple)):
            raise ValueError(f"Invalid bindu table: {planet}")

        if len(bindus) != 12:
            raise ValueError(f"{planet} must contain 12 signs.")

        for index, value in enumerate(bindus):

            validate_bindu(
                value,
                f"{planet} sign {index}"
            )


# ==================================================
# POSITION HELPERS
# ==================================================

def relative_position(target_sign, contributor_sign):

    return ((target_sign - contributor_sign) % 12) + 1


def validate_positions(positions):

    if not isinstance(positions, dict):
        raise ValueError("Planet positions must be a dictionary.")

    contributor_signs = {}

    for planet in PLANETS:

        if planet not in positions:
            raise ValueError(
                f"Missing planetary position: {planet}"
            )

        data = positions[planet]

        if not isinstance(data, dict):
            raise ValueError(
                f"Invalid planetary data: {planet}"
            )

        if "sign_index" not in data:
            raise ValueError(
                f"Missing sign_index for {planet}"
            )

        contributor_signs[planet] = validate_sign(
            data["sign_index"],
            planet
        )

    return contributor_signs


# ==================================================
# BHINNASHTAKAVARGA
# ==================================================

def calculate_bhinnashtakavarga(
    positions,
    ascendant_sign
):

    contributor_signs = validate_positions(positions)

    contributor_signs["Ascendant"] = validate_sign(
        ascendant_sign,
        "Ascendant"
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


# ==================================================
# SARVASHTAKAVARGA
# ==================================================

def calculate_sarvashtakavarga(bav):

    validate_bav_table(bav)

    sav = [0] * 12

    for planet in PLANETS:

        bindus = bav[planet]["bindus"]

        for index, value in enumerate(bindus):

            sav[index] += value

    return {
        "bindus": sav,
        "total": sum(sav)
    }


# ==================================================
# ANALYSIS
# ==================================================

def analyze_ashtakavarga(bav, sav):

    validate_bav_table(bav)

    if not isinstance(sav, dict):
        raise ValueError("Invalid SAV data.")

    bindus = sav.get("bindus")

    if not isinstance(bindus, list) or len(bindus) != 12:
        raise ValueError("SAV must contain 12 signs.")

    analysis = {}

    for index, value in enumerate(bindus):

        bindu = validate_bindu(
            value,
            f"SAV sign {index}"
        )

        # यी स्तरहरू व्याख्यात्मक वर्गीकरण हुन्।
        # शास्त्रले तोकेको सार्वभौमिक सीमा होइनन्।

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


# ==================================================
# TRIKONA SHODHANA
# BPHS CHAPTER 67
# ==================================================

def calculate_trikona_shodhana(bav):

    validate_bav_table(bav)

    trikona_groups = [
        (0, 4, 8),    # Aries, Leo, Sagittarius
        (1, 5, 9),    # Taurus, Virgo, Capricorn
        (2, 6, 10),   # Gemini, Libra, Aquarius
        (3, 7, 11)    # Cancer, Scorpio, Pisces
    ]

    result = {}

    for planet in PLANETS:

        bindus = list(bav[planet]["bindus"])

        for group in trikona_groups:

            values = [bindus[index] for index in group]

            # कुनै एक राशि शून्य भए शोधन हुँदैन।
            if 0 in values:
                continue

            # तीनवटै बराबर भए सबै शून्य हुन्छन्।
            if values[0] == values[1] == values[2]:

                for index in group:
                    bindus[index] = 0

                continue

            minimum = min(values)

            for index in group:
                bindus[index] -= minimum

        result[planet] = {
            "bindus": bindus,
            "total": sum(bindus)
        }

    return result


# ==================================================
# EKADHIPATYA SHODHANA
# BPHS CHAPTER 68
# ==================================================

def calculate_ekadhipatya_shodhana(
    trikona_bav,
    positions
):

    validate_bav_table(trikona_bav)

    contributor_signs = validate_positions(positions)

    # सात शास्त्रीय ग्रहको राशि उपस्थिति।
    # Rahu/Ketu लाई यस गणनामा समावेश गरिएको छैन।

    occupied_signs = set(
        contributor_signs.values()
    )

    result = {}

    for planet in PLANETS:

        bindus = list(
            trikona_bav[planet]["bindus"]
        )

        for sign_a, sign_b in DUAL_SIGN_PAIRS:

            value_a = bindus[sign_a]
            value_b = bindus[sign_b]

            occupied_a = sign_a in occupied_signs
            occupied_b = sign_b in occupied_signs

            # दुवैमध्ये कुनै एक राशि शून्य भए
            # शोधन गरिँदैन।
            if value_a == 0 or value_b == 0:
                continue

            # दुवै राशिमा ग्रह भए परिवर्तन हुँदैन।
            if occupied_a and occupied_b:
                continue

            # दुवै राशि खाली भए।
            if not occupied_a and not occupied_b:

                if value_a == value_b:

                    # बराबर बिन्दु भए दुवै शून्य।
                    bindus[sign_a] = 0
                    bindus[sign_b] = 0

                else:

                    # फरक बिन्दु भए दुवैमा सानो संख्या।
                    smaller = min(value_a, value_b)

                    bindus[sign_a] = smaller
                    bindus[sign_b] = smaller

                continue

            # एउटा राशिमा ग्रह र अर्को खाली।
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
    

# ==================================================
# SHODHYA PINDA
# BPHS CHAPTER 69
# ==================================================

RASHI_MULTIPLIERS = [
    7, 10, 8, 4, 10, 5,
    7, 8, 9, 5, 11, 12
]

GRAHA_MULTIPLIERS = {
    "Sun": 5,
    "Moon": 5,
    "Mars": 8,
    "Mercury": 5,
    "Jupiter": 10,
    "Venus": 7,
    "Saturn": 5
}


def calculate_shodhya_pinda(
    shodhita_bav,
    positions
):
    """
    Calculate Rashi Pinda, Graha Pinda
    and Shodhya Pinda for all seven planets.

    Uses BAV after Trikona and Ekadhipatya
    Shodhana.
    """

    validate_bav_table(shodhita_bav)
    contributor_signs = validate_positions(positions)

    results = {}

    for target_planet in PLANETS:

        bindus = shodhita_bav[target_planet]["bindus"]

        # Rashi Pinda
        rashi_pinda = sum(
            bindus[index] * RASHI_MULTIPLIERS[index]
            for index in range(12)
        )

        # Graha Pinda
        graha_pinda = 0

        for contributor in PLANETS:

            occupied_sign = contributor_signs[contributor]

            graha_pinda += (
                bindus[occupied_sign]
                * GRAHA_MULTIPLIERS[contributor]
            )

        # Shodhya Pinda
        shodhya_pinda = rashi_pinda + graha_pinda

        results[target_planet] = {
            "rashi_pinda": rashi_pinda,
            "graha_pinda": graha_pinda,
            "shodhya_pinda": shodhya_pinda
        }

    return results


# ==================================================
# MAIN CALCULATION
# ==================================================

def calculate_ashtakavarga(
    positions,
    ascendant_sign
):

    # Step 1: Original BAV
    bav = calculate_bhinnashtakavarga(
        positions,
        ascendant_sign
    )

    # Step 2: Original SAV
    sav = calculate_sarvashtakavarga(bav)

    # Step 3: Original SAV analysis
    analysis = analyze_ashtakavarga(
        bav,
        sav
    )

    # Step 4: Trikona Shodhana
    trikona_bav = calculate_trikona_shodhana(
        bav
    )

    trikona_sav = calculate_sarvashtakavarga(
        trikona_bav
    )

    # Step 5: Ekadhipatya Shodhana
    ekadhipatya_bav = calculate_ekadhipatya_shodhana(
        trikona_bav,
        positions
    )
    # Step 6: Shodhya Pinda
    shodhya_pinda = calculate_shodhya_pinda(
        ekadhipatya_bav,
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
            
            "shodhya_pinda": shodhya_pinda,

            "bhinnashtakavarga": ekadhipatya_bav,

            "sarvashtakavarga": ekadhipatya_sav

        },

        "notes": [

            "मूल BAV र SAV सुरक्षित राखिएको छ।",

            "BAV मा सात शास्त्रीय ग्रहका योगदान नियम प्रयोग गरिएको छ।",

            "त्रिकोण शोधन मूल BAV पछि गरिएको छ।",

            "एकाधिपत्य शोधन त्रिकोण शोधनपछि गरिएको छ।",

            "एकाधिपत्य शोधनमा सात शास्त्रीय ग्रहको राशि उपस्थिति जाँचिएको छ।",

            "राहु र केतुलाई यस संस्करणको ग्रह उपस्थिति जाँचमा समावेश गरिएको छैन।",

            "मूल SAV र शोधनपछिको SAV फरक परिणाम हुन्।",

            "३५ वा बढी बिन्दुको उच्च स्तर व्याख्यात्मक वर्गीकरण हो।",

            "शोधन पिण्ड एकाधिपत्य शोधनपछिको BAV बाट गणना गरिएको छ।",

            "शोधन पिण्डमा राशि पिण्ड र ग्रह पिण्ड दुवै समावेश छन्।"
        ]

  }
