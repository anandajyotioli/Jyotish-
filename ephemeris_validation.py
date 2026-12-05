"""
Nepali Jyotish
Astronomical Ephemeris Validation Engine

Purpose:
- Configure Swiss Ephemeris data from ZIP
- Verify actual Swiss Ephemeris usage
- Lahiri sidereal zodiac
- Planetary speed and retrograde validation
- J2000 reference test
- Calculation metadata and reproducibility
"""

from datetime import datetime, timezone
import math

import swisseph as swe
from ephemeris_setup import configure_ephemeris


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

UTC = timezone.utc

AYANAMSA_NAME = "Lahiri"

PLANETS = {
    "Sun": swe.SUN,
    "Moon": swe.MOON,
    "Mars": swe.MARS,
    "Mercury": swe.MERCURY,
    "Jupiter": swe.JUPITER,
    "Venus": swe.VENUS,
    "Saturn": swe.SATURN,
    "Rahu": swe.MEAN_NODE,
}

SIGNS_NE = [
    "मेष", "वृष", "मिथुन", "कर्कट",
    "सिंह", "कन्या", "तुला", "वृश्चिक",
    "धनु", "मकर", "कुम्भ", "मीन"
]

FLAGS = (
    swe.FLG_SWIEPH
    | swe.FLG_SIDEREAL
    | swe.FLG_SPEED
)

# Configure only once per Python process.
_EPHEMERIS_READY = False


def ensure_ephemeris():

    global _EPHEMERIS_READY

    if not _EPHEMERIS_READY:
        configure_ephemeris()
        _EPHEMERIS_READY = True


# --------------------------------------------------
# DATETIME VALIDATION
# --------------------------------------------------

def validate_datetime(value):

    if not isinstance(value, datetime):
        raise TypeError("A datetime object is required.")

    if value.tzinfo is None:
        raise ValueError(
            "Timezone-aware datetime is required."
        )

    return value.astimezone(UTC)


def validate_longitude(value):

    if not math.isfinite(value):
        raise ValueError("Invalid planetary longitude.")

    return value % 360.0


# --------------------------------------------------
# JULIAN DAY
# --------------------------------------------------

def calculate_julian_day(moment):

    moment = validate_datetime(moment)

    hour = (
        moment.hour
        + moment.minute / 60.0
        + moment.second / 3600.0
        + moment.microsecond / 3600000000.0
    )

    return swe.julday(
        moment.year,
        moment.month,
        moment.day,
        hour,
        swe.GREG_CAL
    )


# --------------------------------------------------
# SIGN DETAILS
# --------------------------------------------------

def get_sign_details(longitude):

    longitude = validate_longitude(longitude)

    sign_index = int(longitude // 30)

    return {
        "sign_number": sign_index + 1,
        "sign": SIGNS_NE[sign_index],
        "degree": round(longitude % 30, 8),
    }


# --------------------------------------------------
# PLANET CALCULATION
# --------------------------------------------------

def calculate_planet(moment, planet_id):

    ensure_ephemeris()

    jd = calculate_julian_day(moment)

    result, returned_flags = swe.calc_ut(
        jd,
        planet_id,
        FLAGS
    )

    # Reject Moshier or any other fallback.
    if not (returned_flags & swe.FLG_SWIEPH):

        raise RuntimeError(
            "Swiss Ephemeris data was not used. "
            "Moshier fallback or another calculation "
            "method was returned."
        )

    longitude = validate_longitude(result[0])
    latitude = result[1]
    distance = result[2]
    speed = result[3]

    if not all(
        math.isfinite(value)
        for value in [latitude, distance, speed]
    ):
        raise ValueError(
            "Invalid planetary calculation result."
        )

    sign_data = get_sign_details(longitude)

    return {
        "longitude": round(longitude, 10),
        "latitude": round(latitude, 10),
        "distance_au": round(distance, 10),
        "speed_degrees_per_day": round(speed, 10),
        "retrograde": speed < 0,
        "sign": sign_data["sign"],
        "sign_number": sign_data["sign_number"],
        "degree_in_sign": sign_data["degree"],
        "calculation_flags": returned_flags,
        "ephemeris_source": "Swiss Ephemeris",
    }


# --------------------------------------------------
# COMPLETE PLANETARY POSITIONS
# --------------------------------------------------

def calculate_all_planets(moment):

    ensure_ephemeris()

    moment = validate_datetime(moment)

    swe.set_sid_mode(swe.SIDM_LAHIRI)

    positions = {}

    for name, planet_id in PLANETS.items():

        positions[name] = calculate_planet(
            moment,
            planet_id
        )

    rahu = positions["Rahu"]

    ketu_longitude = (
        rahu["longitude"] + 180.0
    ) % 360.0

    ketu_speed = rahu["speed_degrees_per_day"]

    positions["Ketu"] = {
        "longitude": round(ketu_longitude, 10),
        "latitude": round(-rahu["latitude"], 10),
        "distance_au": None,
        "speed_degrees_per_day": round(
            ketu_speed, 10
        ),
        "retrograde": ketu_speed < 0,
        **get_sign_details(ketu_longitude),
        "calculation_flags": "Derived opposite to Rahu",
        "ephemeris_source": "Derived from Mean Rahu",
    }

    return positions


# --------------------------------------------------
# AYANAMSA
# --------------------------------------------------

def calculate_ayanamsa(moment):

    ensure_ephemeris()

    jd = calculate_julian_day(moment)

    swe.set_sid_mode(swe.SIDM_LAHIRI)

    value = swe.get_ayanamsa_ut(jd)

    if not math.isfinite(value):
        raise ValueError("Invalid Ayanamsha result.")

    return {
        "name": AYANAMSA_NAME,
        "degrees": round(value, 10),
        "julian_day": round(jd, 8),
    }


# --------------------------------------------------
# ASTRONOMICAL VALIDATION
# --------------------------------------------------

def validate_planetary_positions(positions):

    errors = []
    warnings = []

    required = set(PLANETS.keys()) | {"Ketu"}

    for planet in required:

        if planet not in positions:
            errors.append(
                f"Missing planet: {planet}"
            )
            continue

        data = positions[planet]

        longitude = data.get("longitude")

        if longitude is None:
            errors.append(
                f"Missing longitude: {planet}"
            )
            continue

        if not math.isfinite(longitude):
            errors.append(
                f"Invalid longitude: {planet}"
            )
            continue

        if not 0 <= longitude < 360:
            errors.append(
                f"Invalid longitude range: {planet}"
            )

        if planet != "Ketu":

            speed = data.get(
                "speed_degrees_per_day"
            )

            if speed is None or not math.isfinite(speed):
                errors.append(
                    f"Invalid speed: {planet}"
                )

            flags = data.get("calculation_flags")

            if not isinstance(flags, int):
                errors.append(
                    f"Missing calculation flags: {planet}"
                )

            elif not (flags & swe.FLG_SWIEPH):
                errors.append(
                    f"Swiss Ephemeris not used: {planet}"
                )

    # Rahu-Ketu opposition check
    if "Rahu" in positions and "Ketu" in positions:

        separation = (
            positions["Ketu"]["longitude"]
            - positions["Rahu"]["longitude"]
        ) % 360

        if abs(separation - 180.0) > 0.000001:

            errors.append(
                "Rahu-Ketu opposition validation failed."
            )

    return {
        "passed": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
    }


# --------------------------------------------------
# STANDARD REFERENCE TEST
# --------------------------------------------------

def run_j2000_test():

    ensure_ephemeris()

    reference_time = datetime(
        2000, 1, 1, 12, 0, 0,
        tzinfo=UTC
    )

    positions = calculate_all_planets(
        reference_time
    )

    ayanamsa = calculate_ayanamsa(
        reference_time
    )

    validation = validate_planetary_positions(
        positions
    )

    return {
        "test_name": "J2000.0 Reference Test",
        "reference_utc": reference_time.isoformat(),
        "ayanamsa": ayanamsa,
        "planet_positions": positions,
        "validation": validation,
        "calculation_method": {
            "ephemeris": "Swiss Ephemeris",
            "ephemeris_source_verified": validation["passed"],
            "zodiac": "Sidereal",
            "ayanamsa": "Lahiri",
            "node_method": "Mean Node",
            "time_standard": "UTC",
            "position_type": "Geocentric",
        },
    }


# --------------------------------------------------
# USER DATE TEST
# --------------------------------------------------

def run_custom_test(
    year,
    month,
    day,
    hour=12,
    minute=0
):

    ensure_ephemeris()

    moment = datetime(
        int(year),
        int(month),
        int(day),
        int(hour),
        int(minute),
        tzinfo=UTC
    )

    positions = calculate_all_planets(moment)

    return {
        "test_name": "Custom Ephemeris Test",
        "reference_utc": moment.isoformat(),
        "ayanamsa": calculate_ayanamsa(moment),
        "planet_positions": positions,
        "validation": validate_planetary_positions(
            positions
        ),
    }


# --------------------------------------------------
# COMMAND LINE TEST
# --------------------------------------------------

if __name__ == "__main__":

    import json

    result = run_j2000_test()

    print(
        json.dumps(
            result,
            ensure_ascii=False,
            indent=4
        )
      )
