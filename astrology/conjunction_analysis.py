"""Degree-based conjunction analysis."""

import math
from itertools import combinations

from astrology.orb_calculation import calculate_conjunction_orb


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


def calculate_conjunctions(positions, display_orb=10.0):
    """
    Calculate pairwise conjunction geometry.

    display_orb is only a display filter, not a universal
    astrological rule or a strength classification.

    Same-sign pairs are included even if their orb is larger.
    """

    if not isinstance(positions, dict):
        raise ValueError("Positions must be a dictionary.")

    try:
        display_orb = float(display_orb)
    except (TypeError, ValueError, OverflowError):
        raise ValueError("display_orb must be numeric.")

    if not math.isfinite(display_orb) or display_orb < 0:
        raise ValueError(
            "display_orb must be a finite non-negative number."
        )

    planets = [
        name
        for name in PLANET_NAMES_NP
        if name in positions
        and isinstance(positions[name], dict)
        and "longitude" in positions[name]
    ]

    results = []

    for planet_a, planet_b in combinations(planets, 2):

        data_a = positions[planet_a]
        data_b = positions[planet_b]

        orb_data = calculate_conjunction_orb(
            data_a,
            data_b
        )

        sign_a = data_a.get("sign_index")
        sign_b = data_b.get("sign_index")

        same_sign = (
            sign_a is not None
            and sign_b is not None
            and sign_a == sign_b
        )

        orb = orb_data["orb"]

        if same_sign or orb <= display_orb:

            results.append({
                "planet_a": planet_a,
                "planet_a_np": PLANET_NAMES_NP[planet_a],
                "planet_b": planet_b,
                "planet_b_np": PLANET_NAMES_NP[planet_b],
                "longitude_a": orb_data["longitude_a"],
                "longitude_b": orb_data["longitude_b"],
                "angular_separation": orb_data[
                    "angular_separation"
                ],
                "orb": orb,
                "same_sign": same_sign,
                "within_display_orb": orb <= display_orb,
                "display_orb_limit": display_orb,
                "calculation_status": "calculated"
            })

    results.sort(key=lambda item: item["orb"])

    return {
        "method": "Sidereal longitude angular separation",
        "display_orb_limit": display_orb,
        "display_orb_note": (
            "Display filter only; not a universal conjunction rule."
        ),
        "total_pairs_found": len(results),
        "items": results,
        "calculation_status": "calculated"
    }
