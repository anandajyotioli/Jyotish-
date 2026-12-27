"""
NEPALI JYOTISH
Yoga and Dosha Calculation Engine

Compatible with current app.py and existing frontend.

Output compatibility:
    is_present (None until classical verification is complete)
    base_condition_met
    status / evidence_level / verified
    description / limitation
"""

import math


# ==================================================
# BASIC HELPERS
# ==================================================

def _valid_number(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    try:
        return math.isfinite(float(value))
    except (TypeError, ValueError, OverflowError):
        return False


def _longitude(positions, planet):
    if not isinstance(positions, dict):
        return None
    data = positions.get(planet)

    if not isinstance(data, dict):
        return None

    value = data.get("longitude")

    if not _valid_number(value):
        return None

    number = float(value)
    if not 0.0 <= number < 360.0:
        return None
    return number


def _sign(positions, planet):
    if not isinstance(positions, dict):
        return None
    data = positions.get(planet)

    if not isinstance(data, dict):
        return None

    value = data.get("sign_index")

    if type(value) is not int or not 0 <= value <= 11:
        return None
    return value


def _house(positions, planet):
    if not isinstance(positions, dict):
        return None
    data = positions.get(planet)

    if not isinstance(data, dict):
        return None

    value = data.get("house")

    if type(value) is not int or not 1 <= value <= 12:
        return None
    return value


def _unavailable(message):
    """Fail closed when required chart facts are missing or invalid."""
    return {
        "status": "unavailable",
        "evidence_level": "unavailable",
        "verified": False,
        "is_present": None,
        "base_condition_met": None,
        "description": message,
        "limitation": (
            "आवश्यक गणना उपलब्ध नभएकाले योग वा दोषको उपस्थिति/अनुपस्थिति "
            "निर्धारण गरिएको छैन।"
        ),
    }



# ==================================================
# 1. MANGLIK DOSHA
# ==================================================

def calculate_manglik(positions):

    mars_sign = _sign(positions, "Mars")
    mars_house = _house(positions, "Mars")

    if mars_sign is None or mars_house is None:
        return _unavailable(
            "मङ्गल दोष गणनाका लागि मङ्गलको स्थिति उपलब्ध छैन।"
        )

    affected_houses = {1, 4, 7, 8, 12}

    checks = {}

    # Lagna reference:
    # app.py already assigns Mars whole-sign house from Ascendant.
    checks["लग्न"] = mars_house

    # Moon and Venus references are required for this configured three-reference check.
    moon_sign = _sign(positions, "Moon")
    venus_sign = _sign(positions, "Venus")
    if moon_sign is None or venus_sign is None:
        return _unavailable(
            "मङ्गल दोषको लग्न, चन्द्र र शुक्र तीनै सन्दर्भबाट परीक्षण गर्न "
            "मङ्गल, चन्द्र वा शुक्रको राशि/भाव विवरण अपूरो छ।"
        )

    checks["चन्द्र"] = ((mars_sign - moon_sign) % 12) + 1
    checks["शुक्र"] = ((mars_sign - venus_sign) % 12) + 1

    affected = {
        reference: house
        for reference, house in checks.items()
        if house in affected_houses
    }

    if affected:

        descriptions = [
            f"{reference}बाट {house} औँ भाव"
            for reference, house in affected.items()
        ]

        return {
            "status": "preliminary",
            "evidence_level": "positional_indicator",
            "verified": False,
            "is_present": None,
            "base_condition_met": True,
            "limitation": (
                "यो आधारभूत स्थानगत सङ्केत मात्र हो। शास्त्रीय स्रोत, पूर्ण सर्त, "
                "अपवाद, दोषभङ्ग तथा ग्रहबल प्रमाणित नभएकाले अन्तिम निर्णय गरिएको छैन।"
            ),
            "description": (
                "मङ्गल दोषको आधारभूत स्थिति भेटियो। "
                + " र ".join(descriptions)
                + " मा मङ्गल रहेको छ।"
                " परम्परागत अपवाद तथा दोषभङ्ग नियमको परीक्षण बाँकी छ।"
            )
        }

    return {
        "status": "preliminary",
        "evidence_level": "positional_indicator",
        "verified": False,
        "is_present": None,
        "base_condition_met": False,
        "limitation": (
            "यो आधारभूत स्थानगत परीक्षण मात्र हो। यसबाट योग/दोषको अन्तिम "
            "अनुपस्थिति प्रमाणित हुँदैन।"
        ),
        "description": (
            "लग्न, चन्द्र र शुक्रबाट गणना गर्दा "
            "मङ्गल दोषको निर्धारित भाव स्थिति भेटिएन।"
        )
    }


# ==================================================
# 2. GAJAKESARI YOGA
# ==================================================

def calculate_gajakesari(positions):

    moon_sign = _sign(positions, "Moon")
    jupiter_sign = _sign(positions, "Jupiter")

    if moon_sign is None or jupiter_sign is None:
        return _unavailable(
            "गजकेसरी योग गणनाका लागि चन्द्र वा बृहस्पतिको राशि उपलब्ध छैन।"
        )

    distance = (
        (jupiter_sign - moon_sign) % 12
    ) + 1

    if distance in {1, 4, 7, 10}:

        return {
            "status": "preliminary",
            "evidence_level": "positional_indicator",
            "verified": False,
            "is_present": None,
            "base_condition_met": True,
            "limitation": (
                "यो आधारभूत स्थानगत सङ्केत मात्र हो। शास्त्रीय स्रोत, पूर्ण सर्त, "
                "अपवाद, दोषभङ्ग तथा ग्रहबल प्रमाणित नभएकाले अन्तिम निर्णय गरिएको छैन।"
            ),
            "description": (
                f"बृहस्पति चन्द्रमाबाट {distance} औँ "
                "केन्द्र भावमा रहेको हुनाले "
                "गजकेसरी योगको आधारभूत स्थिति बनेको छ। "
                "ग्रहबल तथा योगभङ्गको पूर्ण परीक्षण बाँकी छ।"
            )
        }

    return {
        "status": "preliminary",
        "evidence_level": "positional_indicator",
        "verified": False,
        "is_present": None,
        "base_condition_met": False,
        "limitation": (
            "यो आधारभूत स्थानगत परीक्षण मात्र हो। यसबाट योग/दोषको अन्तिम "
            "अनुपस्थिति प्रमाणित हुँदैन।"
        ),
        "description": (
            f"बृहस्पति चन्द्रमाबाट {distance} औँ स्थानमा छन्। "
            "गजकेसरी योगको आधारभूत केन्द्र स्थिति मिलेको छैन।"
        )
    }


# ==================================================
# 3. KAAL SARP DOSHA
# ==================================================

def calculate_kaal_sarp(positions):

    rahu = _longitude(positions, "Rahu")
    ketu = _longitude(positions, "Ketu")

    planet_names = [
        "Sun",
        "Moon",
        "Mars",
        "Mercury",
        "Jupiter",
        "Venus",
        "Saturn"
    ]

    if rahu is None or ketu is None:
        return _unavailable(
            "कालसर्प दोष गणनाका लागि राहु वा केतुको longitude उपलब्ध छैन।"
        )

    planet_longitudes = {}

    for name in planet_names:
        longitude = _longitude(positions, name)

        if longitude is None:
            return _unavailable(
                f"कालसर्प दोष गणनाका लागि {name} को longitude उपलब्ध छैन।"
            )

        planet_longitudes[name] = longitude

    # Verify that Rahu and Ketu are opposite.
    difference = abs(
        ((ketu - rahu + 180.0) % 360.0) - 180.0
    )

    if abs(difference - 180.0) > 0.001:
        return _unavailable(
            "राहु र केतुको longitude १८०° विपरीत नभएकाले "
            "कालसर्प दोष परीक्षण गर्न सकिएन।"
        )

    # Calculate each planet's angular distance from Rahu.
    distances = {
        name: (longitude - rahu) % 360.0
        for name, longitude in planet_longitudes.items()
    }

    tolerance = 0.000001

    # All seven planets must lie within the same Rahu-Ketu half.
    rahu_to_ketu = all(
        distance <= 180.0 + tolerance
        for distance in distances.values()
    )

    ketu_to_rahu = all(
        distance >= 180.0 - tolerance
        for distance in distances.values()
    )

    if rahu_to_ketu or ketu_to_rahu:

        return {
            "status": "preliminary",
            "evidence_level": "positional_indicator",
            "verified": False,
            "is_present": None,
            "base_condition_met": True,
            "limitation": (
                "यो आधारभूत स्थानगत सङ्केत मात्र हो। शास्त्रीय स्रोत, पूर्ण सर्त, "
                "अपवाद, दोषभङ्ग तथा ग्रहबल प्रमाणित नभएकाले अन्तिम निर्णय गरिएको छैन।"
            ),
            "description": (
                "सात मुख्य ग्रह राहु–केतुको एउटै "
                "अर्धचक्रमा रहेका छन्। "
                "कालसर्प दोषको आधारभूत स्थिति भेटियो। "
                "ग्रहहरू राहु वा केतुसँग युति भएका छन् कि छैनन् "
                "भन्ने विवरण पनि विचार गर्नुपर्छ।"
            )
        }

    return {
        "status": "preliminary",
        "evidence_level": "positional_indicator",
        "verified": False,
        "is_present": None,
        "base_condition_met": False,
        "limitation": (
            "यो आधारभूत स्थानगत परीक्षण मात्र हो। यसबाट योग/दोषको अन्तिम "
            "अनुपस्थिति प्रमाणित हुँदैन।"
        ),
        "description": (
            "सात मुख्य ग्रह राहु–केतुको एउटै अर्धचक्रमा "
            "सीमित छैनन्। आधारभूत कालसर्प दोष भेटिएन।"
        )
    }


# ==================================================
# 4. PITRU DOSHA
# ==================================================

def calculate_pitru_dosha(positions):

    sun_sign = _sign(positions, "Sun")
    moon_sign = _sign(positions, "Moon")
    rahu_sign = _sign(positions, "Rahu")
    ketu_sign = _sign(positions, "Ketu")

    if None in (
        sun_sign,
        moon_sign,
        rahu_sign,
        ketu_sign
    ):
        return _unavailable(
            "पितृ दोष गणनाका लागि सूर्य, चन्द्र, राहु वा केतुको राशि उपलब्ध छैन।"
        )

    indicators = []

    if sun_sign == rahu_sign:
        indicators.append("सूर्य र राहु एउटै राशिमा छन्")

    if sun_sign == ketu_sign:
        indicators.append("सूर्य र केतु एउटै राशिमा छन्")

    if moon_sign == rahu_sign:
        indicators.append("चन्द्र र राहु एउटै राशिमा छन्")

    if moon_sign == ketu_sign:
        indicators.append("चन्द्र र केतु एउटै राशिमा छन्")

    if indicators:

        return {
            "status": "preliminary",
            "evidence_level": "positional_indicator",
            "verified": False,
            "is_present": None,
            "base_condition_met": True,
            "limitation": (
                "यो आधारभूत स्थानगत सङ्केत मात्र हो। शास्त्रीय स्रोत, पूर्ण सर्त, "
                "अपवाद, दोषभङ्ग तथा ग्रहबल प्रमाणित नभएकाले अन्तिम निर्णय गरिएको छैन।"
            ),
            "description": (
                "पितृ दोषसँग सम्बन्धित परम्परागत संकेत भेटिएका छन्: "
                + "। ".join(indicators)
                + "। यो प्रारम्भिक संकेत मात्र हो; "
                "पूर्ण पितृ दोष निर्धारणका लागि नवौँ भाव "
                "र अन्य ग्रहसम्बन्धको अध्ययन आवश्यक हुन्छ।"
            )
        }

    return {
        "status": "preliminary",
        "evidence_level": "positional_indicator",
        "verified": False,
        "is_present": None,
        "base_condition_met": False,
        "limitation": (
            "यो आधारभूत स्थानगत परीक्षण मात्र हो। यसबाट योग/दोषको अन्तिम "
            "अनुपस्थिति प्रमाणित हुँदैन।"
        ),
        "description": (
            "सूर्य वा चन्द्रसँग राहु–केतुको "
            "एउटै राशि संयोग भेटिएन। "
            "यो परीक्षणबाट पितृ दोषको संकेत देखिएन।"
        )
    }


# ==================================================
# MAIN FUNCTION
# ==================================================

def calculate_yogas_doshas(positions):

    if not isinstance(positions, dict):
        raise TypeError(
            "ग्रहहरूको positions विवरण dictionary हुनुपर्छ।"
        )

    return {
        "manglik_dosha": calculate_manglik(positions),
        "gajakesari_yoga": calculate_gajakesari(positions),
        "kaal_sarp_dosha": calculate_kaal_sarp(positions),
        "pitru_dosha": calculate_pitru_dosha(positions)
  }
