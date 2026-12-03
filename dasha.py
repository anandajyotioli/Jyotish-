"""Vimshottari Dasha calculations with UTC elapsed-time arithmetic.

Input Moon longitude must be sidereal degrees in [0, 360). The returned
period timestamps are serialized in the supplied birth datetime's timezone.
"""

from datetime import datetime, timedelta, timezone
import math

UTC = timezone.utc
DASHA_YEARS = {
    "Ketu": 7, "Venus": 20, "Sun": 6, "Moon": 10, "Mars": 7,
    "Rahu": 18, "Jupiter": 16, "Saturn": 19, "Mercury": 17,
}
DASHA_ORDER = ["Ketu", "Venus", "Sun", "Moon", "Mars", "Rahu", "Jupiter", "Saturn", "Mercury"]
NAKSHATRA_NAMES = [
    "Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashira", "Ardra",
    "Punarvasu", "Pushya", "Ashlesha", "Magha", "Purva Phalguni",
    "Uttara Phalguni", "Hasta", "Chitra", "Swati", "Vishakha",
    "Anuradha", "Jyeshtha", "Mula", "Purva Ashadha", "Uttara Ashadha",
    "Shravana", "Dhanishta", "Shatabhisha", "Purva Bhadrapada",
    "Uttara Bhadrapada", "Revati",
]
NAKSHATRA_SPAN = 360.0 / 27.0
YEAR_DAYS = 365.2425
TOTAL_CYCLE = 120


def to_utc(value):
    if not isinstance(value, datetime):
        raise TypeError("Datetime object is required.")
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError("Timezone-aware birth datetime is required.")
    return value.astimezone(UTC)


def add_days(start, days):
    """Add elapsed duration in UTC, then return in the start timezone."""
    result = to_utc(start) + timedelta(days=float(days))
    return result.astimezone(start.tzinfo)


def is_before(first, second):
    return to_utc(first) < to_utc(second)


def is_at_or_before(first, second):
    return to_utc(first) <= to_utc(second)


def is_after(first, second):
    return to_utc(first) > to_utc(second)


def date_text(value):
    return value.isoformat(timespec="seconds")


def period_duration(parent_days, lord):
    return parent_days * DASHA_YEARS[lord] / TOTAL_CYCLE


def get_nakshatra(moon_longitude):
    longitude = float(moon_longitude)
    if not math.isfinite(longitude) or not 0 <= longitude < 360:
        raise ValueError("Moon longitude must be finite and between 0 and 360.")
    index = min(int(longitude / NAKSHATRA_SPAN), 26)
    position = longitude - index * NAKSHATRA_SPAN
    completed = position / NAKSHATRA_SPAN
    return {
        "name": NAKSHATRA_NAMES[index],
        "number": index + 1,
        "index": index,
        "position_degrees": position,
        "fraction_completed": completed,
        "fraction_remaining": 1.0 - completed,
    }


def get_dasha_lord(nakshatra_index):
    if isinstance(nakshatra_index, bool) or not isinstance(nakshatra_index, int) or not 0 <= nakshatra_index < 27:
        raise ValueError("Nakshatra index must be an integer from 0 to 26.")
    return DASHA_ORDER[nakshatra_index % 9]


def get_next_lord(lord):
    try:
        index = DASHA_ORDER.index(lord)
    except ValueError as exc:
        raise ValueError(f"Unknown Dasha lord: {lord}") from exc
    return DASHA_ORDER[(index + 1) % len(DASHA_ORDER)]


def generate_subperiods(start, parent_days, starting_lord):
    """Generate nine contiguous subperiods whose durations sum to the parent."""
    if starting_lord not in DASHA_YEARS:
        raise ValueError(f"Unknown Dasha lord: {starting_lord}")
    periods = []
    current_start = start
    current_lord = starting_lord
    for _ in range(len(DASHA_ORDER)):
        duration = period_duration(parent_days, current_lord)
        current_end = add_days(current_start, duration)
        periods.append({"lord": current_lord, "start": current_start,
                        "end": current_end, "duration_days": duration})
        current_start = current_end
        current_lord = get_next_lord(current_lord)
    return periods


def serialize_period(period):
    return {
        "lord": period["lord"],
        "start": date_text(period["start"]),
        "end": date_text(period["end"]),
        "duration_days": round(period["duration_days"], 4),
    }


def period_contains(period, moment):
    return is_at_or_before(period["start"], moment) and is_before(moment, period["end"])


def calculate_vimshottari(moon_longitude, birth_datetime, include_pratyantardasha=True):
    """Return Mahadasha/Antardasha/Pratyantardasha data or an ``error`` result."""
    try:
        longitude = float(moon_longitude)
        if not math.isfinite(longitude) or not 0 <= longitude < 360:
            raise ValueError("Moon longitude must be finite and between 0 and 360.")
        if not isinstance(include_pratyantardasha, bool):
            raise ValueError("include_pratyantardasha must be a boolean.")
        birth_utc = to_utc(birth_datetime)
        nakshatra = get_nakshatra(longitude)
        birth_lord = get_dasha_lord(nakshatra["index"])
        full_years = DASHA_YEARS[birth_lord]
        elapsed_years = full_years * nakshatra["fraction_completed"]
        elapsed_days = elapsed_years * YEAR_DAYS
        balance_years = full_years - elapsed_years
        balance_days = balance_years * YEAR_DAYS
        first_start = add_days(birth_datetime, -elapsed_days)

        mahadashas = []
        current_start = first_start
        current_lord = birth_lord
        current_md = current_ad = current_pd = None

        for _ in range(len(DASHA_ORDER)):
            md_days = DASHA_YEARS[current_lord] * YEAR_DAYS
            md_end = add_days(current_start, md_days)
            md = {"lord": current_lord, "start": current_start,
                  "end": md_end, "duration_days": md_days}
            ad_results = []
            for ad in generate_subperiods(current_start, md_days, current_lord):
                if is_at_or_before(ad["end"], birth_datetime):
                    continue
                if period_contains(ad, birth_datetime):
                    current_ad = ad
                ad_result = serialize_period(ad)
                if include_pratyantardasha:
                    pd_results = []
                    for pd in generate_subperiods(ad["start"], ad["duration_days"], ad["lord"]):
                        if is_at_or_before(pd["end"], birth_datetime):
                            continue
                        if period_contains(ad, birth_datetime) and period_contains(pd, birth_datetime):
                            current_pd = pd
                        pd_results.append(serialize_period(pd))
                    ad_result["pratyantardasha"] = pd_results
                ad_results.append(ad_result)
            if is_after(md_end, birth_datetime):
                md_result = serialize_period(md)
                md_result["antardasha"] = ad_results
                mahadashas.append(md_result)
            if period_contains(md, birth_datetime):
                current_md = md
            current_start = md_end
            current_lord = get_next_lord(current_lord)

        if current_md is None or current_ad is None:
            raise ValueError("Could not identify the active birth Dasha period.")
        if include_pratyantardasha and current_pd is None:
            raise ValueError("Could not identify the active birth Pratyantardasha period.")

        return {
            "system": "Vimshottari Dasha",
            "cycle_years": TOTAL_CYCLE,
            "nakshatra": nakshatra["name"],
            "nakshatra_number": nakshatra["number"],
            "nakshatra_position_degrees": round(nakshatra["position_degrees"], 8),
            "birth_dasha_lord": birth_lord,
            "mahadasha_elapsed_at_birth_years": round(elapsed_years, 6),
            "mahadasha_balance_at_birth_years": round(balance_years, 6),
            "mahadasha_balance_at_birth_days": round(balance_days, 4),
            "birth_datetime": date_text(birth_datetime),
            "moon_sidereal_longitude": round(longitude, 8),
            "current_at_birth": {
                "mahadasha": serialize_period(current_md),
                "antardasha": serialize_period(current_ad),
                "pratyantardasha": serialize_period(current_pd) if current_pd else None,
            },
            "mahadashas": mahadashas,
            "calculation_settings": {
                "year_length_days": YEAR_DAYS,
                "cycle_length_years": TOTAL_CYCLE,
                "zodiac": "Sidereal",
                "ayanamsa_expected": "Lahiri",
                "time_calculation": "UTC elapsed duration",
                "display_timezone": str(birth_datetime.tzinfo),
            },
            "calculation_note": (
                "The birth Mahadasha is reconstructed from the elapsed portion of the birth Nakshatra. "
                "Antardasha and Pratyantardasha use their complete parent periods. Durations are elapsed "
                "in UTC; period timestamps are displayed in the birth timezone using a 365.2425-day year."
            ),
        }
    except (TypeError, ValueError, OverflowError) as error:
        return {"error": str(error), "system": "Vimshottari Dasha"}
