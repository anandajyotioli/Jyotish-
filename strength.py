"""Parashari Ashtakavarga calculations.

Sign indexes are zero-based from Mesha (Aries). Relative positions in the
classical contribution tables are one-based, with the contributor's sign as
position 1. This module returns the stable response keys consumed by the
existing /api/strength frontend.

The implementation includes the seven classical planetary BAV tables, SAV,
Trikona Shodhana, Ekadhipatya Shodhana and Shodhya Pinda. Interpretations and
tradition-dependent choices are explicitly noted in the response.
"""

PLANETS = ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn")
CONTRIBUTORS = PLANETS + ("Ascendant",)

# Signs ruled by the same classical planet (Cancer/Leo have no paired sign).
DUAL_SIGN_PAIRS = ((0, 7), (1, 6), (2, 5), (8, 11), (9, 10))

# Benefic positions counted from each contributor, as one-based sign distances.
ASHTAKAVARGA_RULES = {
    "Sun": {
        "Sun": [1, 2, 4, 7, 8, 9, 10, 11], "Moon": [3, 6, 10, 11],
        "Mars": [1, 2, 4, 7, 8, 9, 10, 11], "Mercury": [3, 5, 6, 9, 10, 11, 12],
        "Jupiter": [5, 6, 9, 11], "Venus": [6, 7, 12],
        "Saturn": [1, 2, 4, 7, 8, 9, 10, 11], "Ascendant": [3, 4, 6, 10, 11, 12],
    },
    "Moon": {
        "Sun": [3, 6, 7, 8, 10, 11], "Moon": [1, 3, 6, 7, 10, 11],
        "Mars": [2, 3, 5, 6, 9, 10, 11], "Mercury": [1, 3, 4, 5, 7, 8, 10, 11],
        "Jupiter": [1, 4, 7, 8, 10, 11, 12], "Venus": [3, 4, 5, 7, 9, 10, 11],
        "Saturn": [3, 5, 6, 11], "Ascendant": [3, 6, 10, 11],
    },
    "Mars": {
        "Sun": [3, 5, 6, 10, 11], "Moon": [3, 6, 11],
        "Mars": [1, 2, 4, 7, 8, 10, 11], "Mercury": [3, 5, 6, 11],
        "Jupiter": [6, 10, 11, 12], "Venus": [6, 8, 11, 12],
        "Saturn": [1, 4, 7, 8, 9, 10, 11], "Ascendant": [1, 3, 6, 10, 11],
    },
    "Mercury": {
        "Sun": [5, 6, 9, 11, 12], "Moon": [2, 4, 6, 8, 10, 11],
        "Mars": [1, 2, 4, 7, 8, 9, 10, 11], "Mercury": [1, 3, 5, 6, 9, 10, 11, 12],
        "Jupiter": [6, 8, 11, 12], "Venus": [1, 2, 3, 4, 5, 8, 9, 11],
        "Saturn": [1, 2, 4, 7, 8, 9, 10, 11], "Ascendant": [1, 2, 4, 6, 8, 10, 11],
    },
    "Jupiter": {
        "Sun": [1, 2, 3, 4, 7, 8, 9, 10, 11], "Moon": [2, 5, 7, 9, 11],
        "Mars": [1, 2, 4, 7, 8, 10, 11], "Mercury": [1, 2, 4, 5, 6, 9, 10, 11],
        "Jupiter": [1, 2, 3, 4, 7, 8, 10, 11], "Venus": [2, 5, 6, 9, 10, 11],
        "Saturn": [3, 5, 6, 12], "Ascendant": [1, 2, 4, 5, 6, 7, 9, 10, 11],
    },
    "Venus": {
        "Sun": [8, 11, 12], "Moon": [1, 2, 3, 4, 5, 8, 9, 11, 12],
        "Mars": [3, 4, 6, 9, 11, 12], "Mercury": [3, 5, 6, 9, 11],
        "Jupiter": [5, 8, 9, 10, 11], "Venus": [1, 2, 3, 4, 5, 8, 9, 10, 11],
        "Saturn": [3, 4, 5, 8, 9, 10, 11], "Ascendant": [1, 2, 3, 4, 5, 8, 9, 11],
    },
    "Saturn": {
        "Sun": [1, 2, 4, 7, 8, 10, 11], "Moon": [3, 6, 11],
        "Mars": [3, 5, 6, 10, 11, 12], "Mercury": [6, 8, 9, 10, 11, 12],
        "Jupiter": [5, 6, 11, 12], "Venus": [6, 11, 12],
        "Saturn": [3, 5, 6, 11], "Ascendant": [1, 3, 4, 6, 10, 11],
    },
}

# Traditional multipliers used in the commonly followed Shodhya Pinda method.
RASHI_MULTIPLIERS = (7, 10, 8, 4, 10, 5, 7, 8, 9, 5, 11, 12)
GRAHA_MULTIPLIERS = {
    "Sun": 5, "Moon": 5, "Mars": 8, "Mercury": 5,
    "Jupiter": 10, "Venus": 7, "Saturn": 5,
}


def _integer(value, label, minimum=None, maximum=None):
    if isinstance(value, bool):
        raise ValueError(f"Invalid integer for {label}.")
    try:
        number = int(value)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError(f"Invalid integer for {label}.") from exc
    if isinstance(value, float) and value != number:
        raise ValueError(f"Invalid integer for {label}.")
    if minimum is not None and number < minimum:
        raise ValueError(f"{label} must be >= {minimum}.")
    if maximum is not None and number > maximum:
        raise ValueError(f"{label} must be <= {maximum}.")
    return number


def validate_sign(sign, label="sign"):
    return _integer(sign, label, 0, 11)


def _positions_to_signs(positions, require_ascendant=False):
    if not isinstance(positions, dict):
        raise ValueError("Planet positions must be a dictionary.")
    signs = {}
    for planet in PLANETS:
        data = positions.get(planet)
        if not isinstance(data, dict) or "sign_index" not in data:
            raise ValueError(f"Missing or invalid planetary position: {planet}.")
        signs[planet] = validate_sign(data["sign_index"], planet)
    if require_ascendant:
        data = positions.get("Ascendant")
        if not isinstance(data, dict) or "sign_index" not in data:
            raise ValueError("Missing Ascendant sign_index.")
        signs["Ascendant"] = validate_sign(data["sign_index"], "Ascendant")
    return signs


def _validate_bav(bav):
    if not isinstance(bav, dict):
        raise ValueError("BAV must be a dictionary.")
    validated = {}
    for planet in PLANETS:
        data = bav.get(planet)
        if not isinstance(data, dict) or not isinstance(data.get("bindus"), (list, tuple)):
            raise ValueError(f"Missing or invalid BAV table: {planet}.")
        if len(data["bindus"]) != 12:
            raise ValueError(f"{planet} BAV must contain 12 signs.")
        bindus = [_integer(v, f"{planet} bindu", 0) for v in data["bindus"]]
        validated[planet] = {"bindus": bindus, "total": sum(bindus)}
    return validated


def calculate_bhinnashtakavarga(positions, ascendant_sign):
    signs = _positions_to_signs(positions)
    signs["Ascendant"] = validate_sign(ascendant_sign, "Ascendant")
    result = {}
    for target in PLANETS:
        bindus = [0] * 12
        for contributor in CONTRIBUTORS:
            contributor_sign = signs[contributor]
            for distance in ASHTAKAVARGA_RULES[target][contributor]:
                target_sign = (contributor_sign + distance - 1) % 12
                bindus[target_sign] += 1
        result[target] = {"bindus": bindus, "total": sum(bindus)}
    return result


def calculate_sarvashtakavarga(bav):
    tables = _validate_bav(bav)
    totals = [sum(tables[p]["bindus"][i] for p in PLANETS) for i in range(12)]
    return {"bindus": totals, "total": sum(totals)}


def analyze_ashtakavarga(bav, sav):
    _validate_bav(bav)
    if not isinstance(sav, dict) or not isinstance(sav.get("bindus"), (list, tuple)) or len(sav["bindus"]) != 12:
        raise ValueError("SAV must contain 12 sign totals.")
    analysis = {}
    for index, value in enumerate(sav["bindus"]):
        bindu = _integer(value, f"SAV sign {index}", 0)
        if bindu >= 35:
            level, meaning = "उच्च बिन्दु", "सापेक्ष रूपमा बलियो समर्थन"
        elif bindu >= 28:
            level, meaning = "मध्यमभन्दा राम्रो", "सामान्यतः अनुकूल समर्थन"
        elif bindu >= 25:
            level, meaning = "मध्यम", "मिश्रित परिणाम"
        else:
            level, meaning = "कम बिन्दु", "थप सावधानीपूर्वक विश्लेषण आवश्यक"
        analysis[str(index)] = {"sign_index": index, "bindus": bindu, "level": level, "meaning": meaning}
    return analysis


def calculate_trikona_shodhana(bav):
    tables = _validate_bav(bav)
    groups = ((0, 4, 8), (1, 5, 9), (2, 6, 10), (3, 7, 11))
    result = {}
    for planet in PLANETS:
        bindus = list(tables[planet]["bindus"])
        for group in groups:
            values = [bindus[i] for i in group]
            # Traditional rule: if any member is zero, this triad is unchanged.
            if 0 in values:
                continue
            minimum = min(values)
            for i in group:
                bindus[i] -= minimum
        result[planet] = {"bindus": bindus, "total": sum(bindus)}
    return result


def calculate_ekadhipatya_shodhana(trikona_bav, positions):
    tables = _validate_bav(trikona_bav)
    occupied = set(_positions_to_signs(positions).values())
    result = {}
    for planet in PLANETS:
        bindus = list(tables[planet]["bindus"])
        for sign_a, sign_b in DUAL_SIGN_PAIRS:
            a, b = bindus[sign_a], bindus[sign_b]
            occ_a, occ_b = sign_a in occupied, sign_b in occupied
            if a == 0 or b == 0 or (occ_a and occ_b):
                continue
            if not occ_a and not occ_b:
                bindus[sign_a] = bindus[sign_b] = 0 if a == b else min(a, b)
            elif occ_a:
                bindus[sign_b] = max(0, b - a)
            else:
                bindus[sign_a] = max(0, a - b)
        result[planet] = {"bindus": bindus, "total": sum(bindus)}
    return result


def calculate_shodhya_pinda(shodhita_bav, positions):
    tables = _validate_bav(shodhita_bav)
    signs = _positions_to_signs(positions)
    result = {}
    for target in PLANETS:
        bindus = tables[target]["bindus"]
        rashi_pinda = sum(bindus[i] * RASHI_MULTIPLIERS[i] for i in range(12))
        graha_pinda = sum(bindus[signs[p]] * GRAHA_MULTIPLIERS[p] for p in PLANETS)
        result[target] = {
            "rashi_pinda": rashi_pinda,
            "graha_pinda": graha_pinda,
            "shodhya_pinda": rashi_pinda + graha_pinda,
        }
    return result


def calculate_ashtakavarga(positions, ascendant_sign):
    """Return original tables and ordered shodhana stages.

    Response field names intentionally match the existing frontend contract.
    The SAV qualitative thresholds are heuristic labels, not universal
    scriptural cutoffs. Node occupancy is excluded from Ekadhipatya rules.
    """
    bav = calculate_bhinnashtakavarga(positions, ascendant_sign)
    sav = calculate_sarvashtakavarga(bav)
    analysis = analyze_ashtakavarga(bav, sav)
    trikona = calculate_trikona_shodhana(bav)
    trikona_sav = calculate_sarvashtakavarga(trikona)
    ekadhipatya = calculate_ekadhipatya_shodhana(trikona, positions)
    ekadhipatya_sav = calculate_sarvashtakavarga(ekadhipatya)
    shodhya_pinda = calculate_shodhya_pinda(ekadhipatya, positions)
    return {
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
            "परम्परागत पाठ/सम्प्रदायअनुसार केही व्याख्यात्मक विकल्प फरक हुन सक्छन्।",
        ],
    }
