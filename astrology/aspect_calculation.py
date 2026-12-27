"""Parashari sign-based planetary aspect calculations."""

PLANET_NAMES_NP = {
    "Sun": "सूर्य",
    "Moon": "चन्द्र",
    "Mars": "मंगल",
    "Mercury": "बुध",
    "Jupiter": "बृहस्पति",
    "Venus": "शुक्र",
    "Saturn": "शनि",
    "Rahu": "राहु",
    "Ketu": "केतु",
}

ASPECT_RULES = {
    "Sun": [7],
    "Moon": [7],
    "Mars": [4, 7, 8],
    "Mercury": [7],
    "Jupiter": [5, 7, 9],
    "Venus": [7],
    "Saturn": [3, 7, 10],
}

SIGN_NAMES_NP = [
    "मेष", "वृष", "मिथुन", "कर्कट",
    "सिंह", "कन्या", "तुला", "वृश्चिक",
    "धनु", "मकर", "कुम्भ", "मीन",
]


def _valid_sign_index(value):
    """Validate and normalize a zodiac sign index."""

    if value is None:
        return None

    try:
        numeric_value = int(value)
    except (TypeError, ValueError, OverflowError):
        return None

    try:
        if float(value) != numeric_value:
            return None
    except (TypeError, ValueError, OverflowError):
        return None

    if 0 <= numeric_value <= 11:
        return numeric_value

    return None


def calculate_parashari_aspects(
    positions,
    ascendant_sign_index=None
):
    """
    Calculate sign-based Parashari planetary aspects.

    Uses existing sidereal sign indices from app.py.
    Does not recalculate planetary positions.

    Aspect numbers are counted inclusively:
    7th aspect = source sign + 6 signs.
    """

    if not isinstance(positions, dict):
        raise ValueError("Positions must be a dictionary.")

    ascendant = _valid_sign_index(
        ascendant_sign_index
    )

    planet_signs = {}

    for planet in PLANET_NAMES_NP:

        if planet not in positions:
            continue

        planet_data = positions[planet]

        if not isinstance(planet_data, dict):
            continue

        sign_index = _valid_sign_index(
            planet_data.get("sign_index")
        )

        if sign_index is not None:
            planet_signs[planet] = sign_index

    items = []

    for source_planet, source_sign in planet_signs.items():

        if source_planet not in ASPECT_RULES:
            continue

        for aspect_number in ASPECT_RULES[source_planet]:

            target_sign = (
                source_sign + aspect_number - 1
            ) % 12

            target_house = None

            if ascendant is not None:
                target_house = (
                    (target_sign - ascendant) % 12
                ) + 1

            target_planets = []

            for (
                target_planet,
                target_planet_sign
            ) in planet_signs.items():

                if target_planet == source_planet:
                    continue

                if target_planet_sign == target_sign:

                    target_planets.append({
                        "planet": target_planet,
                        "planet_np": PLANET_NAMES_NP[
                            target_planet
                        ],
                        "sign_index": target_planet_sign
                    })

            items.append({
                "source_planet": source_planet,
                "source_planet_np": PLANET_NAMES_NP[
                    source_planet
                ],
                "source_sign_index": source_sign,
                "source_sign_np": SIGN_NAMES_NP[
                    source_sign
                ],
                "aspect_number": aspect_number,
                "target_sign_index": target_sign,
                "target_sign_np": SIGN_NAMES_NP[
                    target_sign
                ],
                "target_house": target_house,
                "target_planets": target_planets,
                "calculation_status": "calculated"
            })

    # Detect mutual sign-based aspects.
    for item in items:

        item["mutual_aspect"] = False

        for reverse_item in items:

            if (
                reverse_item["source_sign_index"]
                == item["target_sign_index"]
                and reverse_item["target_sign_index"]
                == item["source_sign_index"]
            ):
                item["mutual_aspect"] = True
                break

    return {
        "method": "Parashari sign-based Graha Drishti",
        "aspect_rules": ASPECT_RULES,
        "node_aspect_status": (
            "excluded_insufficient_verified_bphs_basis"
        ),
        "excluded_node_planets": [
            planet for planet in ("Rahu", "Ketu")
            if planet in planet_signs
        ],
        "items": items,
        "calculation_status": "calculated"
    }
