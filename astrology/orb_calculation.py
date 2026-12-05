"""
Accurate angular separation and orb calculations.
"""

import math


# ==================================================
# LONGITUDE VALIDATION
# ==================================================

def _get_longitude(planet_data):
    """
    Extract and validate a planet's 0-360 degree longitude.
    """

    if not isinstance(planet_data, dict):
        raise ValueError(
            "Planet data must be a dictionary."
        )

    value = planet_data.get("longitude")

    if value is None:
        raise ValueError(
            "Planet longitude is missing."
        )

    try:
        value = float(value)

    except (TypeError, ValueError, OverflowError):
        raise ValueError(
            "Planet longitude must be numeric."
        )

    if not math.isfinite(value):
        raise ValueError(
            "Planet longitude must be finite."
        )

    return value % 360.0


# ==================================================
# ANGULAR SEPARATION
# ==================================================

def angular_separation(longitude_a, longitude_b):
    """
    Return the smallest angular distance between
    two longitudes.

    Result is between 0 and 180 degrees.
    """

    try:
        a = float(longitude_a)
        b = float(longitude_b)

    except (TypeError, ValueError, OverflowError):
        raise ValueError(
            "Longitudes must be numeric."
        )

    if not math.isfinite(a) or not math.isfinite(b):
        raise ValueError(
            "Longitudes must be finite."
        )

    a %= 360.0
    b %= 360.0

    difference = abs(a - b)

    return min(
        difference,
        360.0 - difference
    )


# ==================================================
# PLANETARY ORB
# ==================================================

def calculate_planetary_orb(
    planet_a,
    planet_b,
    exact_angle=0
):
    """
    Calculate angular separation and orb from
    a specified exact angle.

    exact_angle:
        0   = conjunction
        60  = sextile geometry
        90  = square geometry
        120 = trine geometry
        180 = opposition geometry

    This function calculates geometry only.
    It does not determine whether a Parashari
    aspect exists.
    """

    longitude_a = _get_longitude(planet_a)
    longitude_b = _get_longitude(planet_b)

    try:
        exact_angle = float(exact_angle)

    except (TypeError, ValueError, OverflowError):
        raise ValueError(
            "Exact angle must be numeric."
        )

    if (
        not math.isfinite(exact_angle)
        or not 0 <= exact_angle <= 180
    ):
        raise ValueError(
            "Exact angle must be between 0 and 180."
        )

    separation = angular_separation(
        longitude_a,
        longitude_b
    )

    orb = abs(
        separation - exact_angle
    )

    return {
        "longitude_a": round(longitude_a, 6),
        "longitude_b": round(longitude_b, 6),
        "angular_separation": round(separation, 6),
        "exact_angle": round(exact_angle, 6),
        "orb": round(orb, 6),
        "unit": "degrees",
        "calculation_status": "calculated"
    }


# ==================================================
# CONJUNCTION ORB
# ==================================================

def calculate_conjunction_orb(
    planet_a,
    planet_b
):
    """
    Calculate the angular distance between
    two planets for conjunction analysis.
    """

    return calculate_planetary_orb(
        planet_a,
        planet_b,
        exact_angle=0
    )
