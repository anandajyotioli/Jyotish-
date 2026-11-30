"""
Nepali Jyotish - Vimshottari Dasha Engine

Mahadasha, Antardasha and Pratyantardasha

Features:
- 120-year Vimshottari cycle
- Sidereal Moon longitude input
- Birth Mahadasha balance
- Antardasha and Pratyantardasha
- UTC-based elapsed-time calculations
- Local-time display using birth timezone
"""

from datetime import datetime, timedelta, timezone
import math


UTC = timezone.utc

DASHA_YEARS = {
    "Ketu": 7,
    "Venus": 20,
    "Sun": 6,
    "Moon": 10,
    "Mars": 7,
    "Rahu": 18,
    "Jupiter": 16,
    "Saturn": 19,
    "Mercury": 17,
}

DASHA_ORDER = [
    "Ketu", "Venus", "Sun", "Moon", "Mars",
    "Rahu", "Jupiter", "Saturn", "Mercury",
]

NAKSHATRA_NAMES = [
    "Ashwini", "Bharani", "Krittika",
    "Rohini", "Mrigashira", "Ardra",
    "Punarvasu", "Pushya", "Ashlesha",
    "Magha", "Purva Phalguni", "Uttara Phalguni",
    "Hasta", "Chitra", "Swati",
    "Vishakha", "Anuradha", "Jyeshtha",
    "Mula", "Purva Ashadha", "Uttara Ashadha",
    "Shravana", "Dhanishta", "Shatabhisha",
    "Purva Bhadrapada", "Uttara Bhadrapada",
    "Revati",
]

NAKSHATRA_SPAN = 360.0 / 27.0
YEAR_DAYS = 365.2425
TOTAL_CYCLE = 120


# --------------------------------------------------
# TIME HELPERS
# --------------------------------------------------

def to_utc(value):
    if not isinstance(value, datetime):
        raise TypeError("Datetime object is required.")

    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError(
            "Timezone-aware birth datetime is required."
        )

    return value.astimezone(UTC)


def add_days(start, days):
    """
    Add elapsed astronomical duration in UTC,
    then convert back to the original timezone.
    """
    start_utc = to_utc(start)
    result_utc = start_utc + timedelta(days=float(days))

    if start.tzinfo is not None:
        return result_utc.astimezone(start.tzinfo)

    return result_utc


def is_before(first, second):
    return to_utc(first) < to_utc(second)


def is_at_or_before(first, second):
    return to_utc(first) <= to_utc(second)


def is_after(first, second):
    return to_utc(first) > to_utc(second)


def is_at_or_after(first, second):
    return to_utc(first) >= to_utc(second)


def date_text(value):
    return value.isoformat(timespec="seconds")


def period_duration(parent_days, lord):
    return parent_days * DASHA_YEARS[lord] / TOTAL_CYCLE


# --------------------------------------------------
# NAKSHATRA
# --------------------------------------------------

def get_nakshatra(moon_longitude):
    longitude = float(moon_longitude) % 360.0

    index = min(int(longitude / NAKSHATRA_SPAN), 26)

    position = longitude - index * NAKSHATRA_SPAN

    fraction_completed = position / NAKSHATRA_SPAN
    fraction_remaining = 1.0 - fraction_completed

    return {
        "name": NAKSHATRA_NAMES[index],
        "number": index + 1,
        "index": index,
        "position_degrees": position,
        "fraction_completed": fraction_completed,
        "fraction_remaining": fraction_remaining,
    }


# --------------------------------------------------
# DASHA LORDS
# --------------------------------------------------

def get_dasha_lord(nakshatra_index):
    return DASHA_ORDER[nakshatra_index % 9]


def get_next_lord(lord):
    index = DASHA_ORDER.index(lord)
    return DASHA_ORDER[(index + 1) % 9]


# --------------------------------------------------
# SUB PERIOD GENERATOR
# --------------------------------------------------

def generate_subperiods(start, parent_days, starting_lord):
    periods = []
    current_start = start
    current_lord = starting_lord

    for _ in range(9):
        duration = period_duration(parent_days, current_lord)

        current_end = add_days(current_start, duration)

        periods.append({
            "lord": current_lord,
            "start": current_start,
            "end": current_end,
            "duration_days": duration,
        })

        current_start = current_end
        current_lord = get_next_lord(current_lord)

    return periods


# --------------------------------------------------
# PERIOD SERIALIZATION
# --------------------------------------------------

def serialize_period(period):
    return {
        "lord": period["lord"],
        "start": date_text(period["start"]),
        "end": date_text(period["end"]),
        "duration_days": round(period["duration_days"], 4),
    }


def period_contains(period, moment):
    return (
        is_at_or_before(period["start"], moment)
        and is_before(moment, period["end"])
    )


# --------------------------------------------------
# VIMSHOTTARI CALCULATION
# --------------------------------------------------

def calculate_vimshottari(
    moon_longitude,
    birth_datetime,
    include_pratyantardasha=True
):
    try:
        moon_longitude = float(moon_longitude)

        if not math.isfinite(moon_longitude):
            raise ValueError("Moon longitude must be finite.")

        if not 0 <= moon_longitude < 360:
            raise ValueError(
                "Moon longitude must be between 0 and 360."
            )

        birth_utc = to_utc(birth_datetime)

        nakshatra = get_nakshatra(moon_longitude)

        birth_lord = get_dasha_lord(nakshatra["index"])

        full_md_years = DASHA_YEARS[birth_lord]

        elapsed_years = (
            full_md_years * nakshatra["fraction_completed"]
        )

        elapsed_days = elapsed_years * YEAR_DAYS

        balance_years = full_md_years - elapsed_years
        balance_days = balance_years * YEAR_DAYS

        # Reconstruct the beginning of the birth Mahadasha.
        first_md_start = add_days(
            birth_datetime,
            -elapsed_days
        )

        mahadashas = []

        current_md_start = first_md_start
        current_md_lord = birth_lord

        current_mahadasha = None
        current_antardasha = None
        current_pratyantardasha = None

        for _ in range(9):

            md_days = DASHA_YEARS[current_md_lord] * YEAR_DAYS

            md_end = add_days(current_md_start, md_days)

            md_period = {
                "lord": current_md_lord,
                "start": current_md_start,
                "end": md_end,
                "duration_days": md_days,
            }

            antardashas = generate_subperiods(
                current_md_start,
                md_days,
                current_md_lord
            )

            ad_results = []

            for ad in antardashas:

                # Skip Antardashas that ended before birth.
                if is_at_or_before(ad["end"], birth_datetime):
                    continue

                if period_contains(ad, birth_datetime):
                    current_antardasha = ad

                ad_result = serialize_period(ad)

                if include_pratyantardasha:

                    pratyantaras = generate_subperiods(
                        ad["start"],
                        ad["duration_days"],
                        ad["lord"]
                    )

                    pd_results = []

                    for pd in pratyantaras:

                        if is_at_or_before(
                            pd["end"], birth_datetime
                        ):
                            continue

                        if (
                            period_contains(ad, birth_datetime)
                            and period_contains(pd, birth_datetime)
                        ):
                            current_pratyantardasha = pd

                        pd_results.append(serialize_period(pd))

                    ad_result["pratyantardasha"] = pd_results

                ad_results.append(ad_result)

            if is_after(md_end, birth_datetime):
                md_result = serialize_period(md_period)
                md_result["antardasha"] = ad_results
                mahadashas.append(md_result)

            if period_contains(md_period, birth_datetime):
                current_mahadasha = md_period

            current_md_start = md_end
            current_md_lord = get_next_lord(current_md_lord)

        if current_mahadasha is None:
            raise ValueError(
                "Birth Mahadasha could not be identified."
            )

        if current_antardasha is None:
            raise ValueError(
                "Birth Antardasha could not be identified."
            )

        if (
            include_pratyantardasha
            and current_pratyantardasha is None
        ):
            raise ValueError(
                "Birth Pratyantardasha could not be identified."
            )

        result = {
            "system": "Vimshottari Dasha",
            "cycle_years": TOTAL_CYCLE,

            "nakshatra": nakshatra["name"],
            "nakshatra_number": nakshatra["number"],
            "nakshatra_position_degrees": round(
                nakshatra["position_degrees"], 8
            ),

            "birth_dasha_lord": birth_lord,

            "mahadasha_elapsed_at_birth_years": round(
                elapsed_years, 6
            ),

            "mahadasha_balance_at_birth_years": round(
                balance_years, 6
            ),

            "mahadasha_balance_at_birth_days": round(
                balance_days, 4
            ),

            "birth_datetime": date_text(birth_datetime),

            "moon_sidereal_longitude": round(
                moon_longitude, 8
            ),

            "current_at_birth": {
                "mahadasha": serialize_period(current_mahadasha),
                "antardasha": serialize_period(current_antardasha),
                "pratyantardasha": (
                    serialize_period(current_pratyantardasha)
                    if current_pratyantardasha
                    else None
                ),
            },

            "mahadashas": mahadashas,

            "calculation_settings": {
                "year_length_days": YEAR_DAYS,
                "cycle_length_years": TOTAL_CYCLE,
                "zodiac": "Sidereal",
                "ayanamsa_expected": "Lahiri",
                "time_calculation": "UTC elapsed duration",
            },

            "calculation_note": (
                "The birth Mahadasha is reconstructed from "
                "the elapsed portion of the birth Nakshatra. "
                "Antardasha and Pratyantardasha are calculated "
                "from their complete parent periods. Elapsed "
                "durations are calculated in UTC and displayed "
                "in the birth timezone. A 365.2425-day year "
                "is used."
            ),
        }

        return result

    except Exception as error:
        return {
            "error": str(error),
            "system": "Vimshottari Dasha",
          }
