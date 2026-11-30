"""
NEPALI JYOTISH
Shared Location and Time Engine

Used by:
- Nepali Calendar
- Daily Panchanga
- Birth Chart
- Vimshottari Dasha
- Planetary Transits
- Rashifal
- Muhurta
- Marriage Matching

All internal astronomical time calculations should use UTC.
Local time is used for user input and display.
"""

from datetime import datetime, date, time, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

import math


UTC = timezone.utc
NEPAL_TIMEZONE = "Asia/Kathmandu"

# TimezoneFinder is loaded only when geographic lookup is needed.
_timezone_finder = None


class LocationTimeError(Exception):
    """Base exception for location and time errors."""


class InvalidCoordinatesError(LocationTimeError):
    pass


class InvalidTimezoneError(LocationTimeError):
    pass


class NonexistentLocalTimeError(LocationTimeError):
    pass


def _get_timezone_finder():
    global _timezone_finder

    if _timezone_finder is None:
        try:
            from timezonefinder import TimezoneFinder
            _timezone_finder = TimezoneFinder()
        except ImportError as exc:
            raise LocationTimeError(
                "timezonefinder library is not installed."
            ) from exc

    return _timezone_finder


def validate_coordinates(latitude, longitude):
    try:
        lat = float(latitude)
        lon = float(longitude)
    except (TypeError, ValueError):
        raise InvalidCoordinatesError(
            "Latitude and longitude must be numeric."
        )

    if not math.isfinite(lat) or not math.isfinite(lon):
        raise InvalidCoordinatesError(
            "Coordinates must be finite numbers."
        )

    if not -90 <= lat <= 90:
        raise InvalidCoordinatesError(
            "Latitude must be between -90 and 90."
        )

    if not -180 <= lon <= 180:
        raise InvalidCoordinatesError(
            "Longitude must be between -180 and 180."
        )

    return lat, lon


def validate_timezone(timezone_name):
    if not isinstance(timezone_name, str):
        raise InvalidTimezoneError("Timezone name is required.")

    timezone_name = timezone_name.strip()

    if not timezone_name:
        raise InvalidTimezoneError("Timezone name is empty.")

    try:
        return ZoneInfo(timezone_name)
    except (ZoneInfoNotFoundError, ValueError):
        raise InvalidTimezoneError(
            f"Unknown timezone: {timezone_name}"
        )


def get_timezone_for_coordinates(latitude, longitude):
    """
    Find IANA timezone using geographic coordinates.
    """

    lat, lon = validate_coordinates(latitude, longitude)

    finder = _get_timezone_finder()

    timezone_name = finder.timezone_at(
        lat=lat,
        lng=lon
    )

    if not timezone_name:
        raise LocationTimeError(
            "Could not determine timezone for this location."
        )

    validate_timezone(timezone_name)

    return timezone_name


def resolve_timezone(
    latitude=None,
    longitude=None,
    timezone_name=None
):
    """
    Use explicitly selected timezone when supplied.
    Otherwise determine timezone from coordinates.
    """

    if timezone_name:
        validate_timezone(timezone_name)
        return timezone_name

    if latitude is None or longitude is None:
        raise InvalidCoordinatesError(
            "Coordinates are required to determine timezone."
        )

    return get_timezone_for_coordinates(
        latitude,
        longitude
    )


def localize_datetime(
    local_datetime,
    timezone_name,
    fold=0
):
    """
    Convert a naive local datetime into timezone-aware datetime.

    fold=0: first occurrence during an ambiguous DST transition.
    fold=1: second occurrence during an ambiguous DST transition.

    Nonexistent local times are rejected.
    """

    if not isinstance(local_datetime, datetime):
        raise LocationTimeError(
            "A datetime object is required."
        )

    if local_datetime.tzinfo is not None:
        raise LocationTimeError(
            "Expected a naive local datetime."
        )

    if fold not in (0, 1):
        raise LocationTimeError(
            "fold must be 0 or 1."
        )

    zone = validate_timezone(timezone_name)

    candidate = local_datetime.replace(
        tzinfo=zone,
        fold=fold
    )

    # Check whether this local wall time really exists.
    round_trip = (
        candidate
        .astimezone(UTC)
        .astimezone(zone)
    )

    if round_trip.replace(tzinfo=None) != local_datetime:
        raise NonexistentLocalTimeError(
            "This local time does not exist because of a "
            "Daylight Saving Time transition."
        )

    return candidate


def local_to_utc(
    local_datetime,
    timezone_name,
    fold=0
):
    """
    Convert local wall time to UTC.
    """

    aware_local = localize_datetime(
        local_datetime,
        timezone_name,
        fold=fold
    )

    return aware_local.astimezone(UTC)


def utc_to_local(utc_datetime, timezone_name):
    """
    Convert UTC datetime into a selected local timezone.
    """

    if not isinstance(utc_datetime, datetime):
        raise LocationTimeError(
            "A datetime object is required."
        )

    if utc_datetime.tzinfo is None:
        raise LocationTimeError(
            "UTC datetime must be timezone-aware."
        )

    zone = validate_timezone(timezone_name)

    return utc_datetime.astimezone(zone)


def get_local_now(timezone_name):
    """
    Get current time in a selected timezone.
    """

    zone = validate_timezone(timezone_name)

    return datetime.now(zone)


def get_local_date(timezone_name):
    """
    Get today's date in a selected timezone.
    """

    return get_local_now(timezone_name).date()


def get_location_time_data(
    latitude=None,
    longitude=None,
    timezone_name=None
):
    """
    Return shared location and clock information.
    """

    resolved_timezone = resolve_timezone(
        latitude=latitude,
        longitude=longitude,
        timezone_name=timezone_name
    )

    local_now = get_local_now(resolved_timezone)
    utc_now = datetime.now(UTC)

    offset = local_now.strftime("%z")

    if len(offset) == 5:
        offset = offset[:3] + ":" + offset[3:]

    return {
        "timezone": resolved_timezone,
        "local_datetime": local_now.isoformat(),
        "local_date": local_now.date().isoformat(),
        "local_time": local_now.strftime("%H:%M:%S"),
        "utc_datetime": utc_now.isoformat(),
        "utc_offset": offset,
        "weekday": local_now.strftime("%A")
    }


def parse_birth_datetime(
    birth_date,
    birth_time,
    latitude,
    longitude,
    timezone_name=None,
    fold=0
):
    """
    Parse birth date and time and return:
    - Local birth datetime
    - UTC birth datetime
    - Resolved timezone
    """

    try:
        parsed_date = date.fromisoformat(birth_date)
        parsed_time = time.fromisoformat(birth_time)
    except (TypeError, ValueError):
        raise LocationTimeError(
            "Birth date or birth time is invalid."
        )

    resolved_timezone = resolve_timezone(
        latitude=latitude,
        longitude=longitude,
        timezone_name=timezone_name
    )

    naive_birth = datetime.combine(
        parsed_date,
        parsed_time
    )

    local_birth = localize_datetime(
        naive_birth,
        resolved_timezone,
        fold=fold
    )

    utc_birth = local_birth.astimezone(UTC)

    return {
        "timezone": resolved_timezone,
        "local_datetime": local_birth.isoformat(),
        "utc_datetime": utc_birth.isoformat(),
        "utc_datetime_object": utc_birth
  }
