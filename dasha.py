"""
Nepali Jyotish - Vimshottari Dasha Engine
Mahadasha, Antardasha and Pratyantardasha

Input:
    Moon's sidereal longitude in degrees (0-360)
    Birth datetime (timezone-aware recommended)

Uses the standard 120-year Vimshottari cycle.
"""

from datetime import datetime, timedelta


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
    "Ketu",
    "Venus",
    "Sun",
    "Moon",
    "Mars",
    "Rahu",
    "Jupiter",
    "Saturn",
    "Mercury",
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


def add_days(start, days):
    return start + timedelta(days=days)


def date_text(value):
    return value.isoformat(timespec="seconds")


def get_nakshatra(moon_longitude):
    longitude = float(moon_longitude) % 360.0

    index = int(longitude / NAKSHATRA_SPAN)
    position = longitude - (index * NAKSHATRA_SPAN)

    fraction_completed = position / NAKSHATRA_SPAN
    fraction_remaining = 1.0 - fraction_completed

    return {
        "name": NAKSHATRA_NAMES[index],
        "number": index + 1,
        "index": index,
        "fraction_completed": fraction_completed,
        "fraction_remaining": fraction_remaining,
    }


def get_dasha_lord(nakshatra_index):
    return DASHA_ORDER[nakshatra_index % 9]


def get_next_lord(lord):
    index = DASHA_ORDER.index(lord)
    return DASHA_ORDER[(index + 1) % 9]


def make_subperiods(start, parent_days, starting_lord):
    periods = []
    current_start = start
    lord = starting_lord

    for _ in range(9):
        years = DASHA_YEARS[lord]
        duration = parent_days * years / TOTAL_CYCLE
        current_end = add_days(current_start, duration)

        periods.append({
            "lord": lord,
            "years": years,
            "start": current_start,
            "end": current_end,
            "days": duration,
        })

        current_start = current_end
        lord = get_next_lord(lord)

    return periods


def calculate_vimshottari(
    moon_longitude,
    birth_datetime,
    include_pratyantardasha=True
):
    """
    Calculate Vimshottari Mahadasha, Antardasha and Pratyantardasha.

    moon_longitude:
        Sidereal Moon longitude in degrees, from 0 to 360.

    birth_datetime:
        Python datetime object representing the local birth time.
        Pass a timezone-aware datetime whenever possible.
    """

    try:
        moon_longitude = float(moon_longitude)

        if not 0 <= moon_longitude < 360:
            raise ValueError("Moon longitude must be between 0 and 360.")

        if not isinstance(birth_datetime, datetime):
            raise TypeError("birth_datetime must be a datetime object.")

        nakshatra = get_nakshatra(moon_longitude)
        birth_lord = get_dasha_lord(nakshatra["index"])

        full_years = DASHA_YEARS[birth_lord]

        balance_years = (
            full_years * nakshatra["fraction_remaining"]
        )

        balance_days = balance_years * YEAR_DAYS

        cycle_end = add_days(
            birth_datetime,
            TOTAL_CYCLE * YEAR_DAYS
        )

        mahadashas = []
        current_start = birth_datetime
        current_lord = birth_lord

        while current_start < cycle_end:
            if not mahadashas:
                duration_days = balance_days
            else:
                duration_days = (
                    DASHA_YEARS[current_lord] * YEAR_DAYS
                )

            current_end = add_days(
                current_start,
                duration_days
            )

            if current_end > cycle_end:
                current_end = cycle_end

            antardashas = make_subperiods(
                current_start,
                duration_days,
                current_lord
            )

            antardasha_results = []

            for ad in antardashas:
                if ad["start"] >= cycle_end:
                    continue

                ad_end = min(ad["end"], cycle_end)

                ad_result = {
                    "lord": ad["lord"],
                    "start": date_text(ad["start"]),
                    "end": date_text(ad_end),
                    "duration_days": round(ad["days"], 3),
                }

                if include_pratyantardasha:
                    pratyantaras = make_subperiods(
                        ad["start"],
                        ad["days"],
                        ad["lord"]
                    )

                    pd_results = []

                    for pd in pratyantaras:
                        if pd["start"] >= ad_end:
                            continue

                        pd_results.append({
                            "lord": pd["lord"],
                            "start": date_text(pd["start"]),
                            "end": date_text(
                                min(pd["end"], ad_end)
                            ),
                            "duration_days": round(
                                pd["days"], 3
                            ),
                        })

                    ad_result["pratyantardasha"] = pd_results

                antardasha_results.append(ad_result)

            mahadashas.append({
                "lord": current_lord,
                "start": date_text(current_start),
                "end": date_text(current_end),
                "duration_days": round(duration_days, 3),
                "antardasha": antardasha_results,
            })

            current_start = current_end
            current_lord = get_next_lord(current_lord)

        return {
            "system": "Vimshottari Dasha",
            "cycle_years": TOTAL_CYCLE,
            "nakshatra": nakshatra["name"],
            "nakshatra_number": nakshatra["number"],
            "birth_dasha_lord": birth_lord,
            "mahadasha_balance_at_birth_years": round(
                balance_years, 6
            ),
            "mahadasha_balance_at_birth_days": round(
                balance_days, 3
            ),
            "birth_datetime": date_text(birth_datetime),
            "moon_sidereal_longitude": round(
                moon_longitude, 8
            ),
            "mahadashas": mahadashas,
            "calculation_note": (
                "Dates use a 365.2425-day dasha year. "
                "The Moon longitude must be sidereal."
            ),
        }

    except Exception as error:
        return {
            "error": str(error),
            "system": "Vimshottari Dasha",
      }
