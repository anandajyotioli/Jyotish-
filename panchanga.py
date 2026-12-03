"""Sunrise-based daily Panchanga calculations using Swiss Ephemeris.

The five limbs are evaluated at the local sunrise. Their next transition
instants are found from the corresponding sidereal angular boundaries.
"""

from datetime import date, datetime, time, timedelta, timezone
import math

import swisseph as swe

from location_time import resolve_timezone, validate_coordinates, validate_timezone

UTC = timezone.utc

TITHI_NAMES = (
    "प्रतिपदा", "द्वितीया", "तृतीया", "चतुर्थी", "पञ्चमी",
    "षष्ठी", "सप्तमी", "अष्टमी", "नवमी", "दशमी",
    "एकादशी", "द्वादशी", "त्रयोदशी", "चतुर्दशी", "पूर्णिमा",
)
NAKSHATRA_NAMES = (
    "अश्विनी", "भरणी", "कृत्तिका", "रोहिणी", "मृगशिरा", "आर्द्रा",
    "पुनर्वसु", "पुष्य", "आश्लेषा", "मघा", "पूर्वाफाल्गुनी",
    "उत्तराफाल्गुनी", "हस्त", "चित्रा", "स्वाती", "विशाखा",
    "अनुराधा", "ज्येष्ठा", "मूल", "पूर्वाषाढा", "उत्तराषाढा",
    "श्रवण", "धनिष्ठा", "शतभिषा", "पूर्वाभाद्रपदा",
    "उत्तराभाद्रपदा", "रेवती",
)
YOGA_NAMES = (
    "विष्कम्भ", "प्रीति", "आयुष्मान", "सौभाग्य", "शोभन", "अतिगण्ड",
    "सुकर्मा", "धृति", "शूल", "गण्ड", "वृद्धि", "ध्रुव", "व्याघात",
    "हर्षण", "वज्र", "सिद्धि", "व्यतीपात", "वरीयान", "परिघ", "शिव",
    "सिद्ध", "साध्य", "शुभ", "शुक्ल", "ब्रह्म", "इन्द्र", "वैधृति",
)
KARANA_MOVABLE = ("बव", "बालव", "कौलव", "तैतिल", "गर", "वणिज", "विष्टि")
WEEKDAYS_NE = ("आइतबार", "सोमबार", "मङ्गलबार", "बुधबार", "बिहीबार", "शुक्रबार", "शनिबार")

swe.set_sid_mode(swe.SIDM_LAHIRI)
EPHEMERIS_FLAGS = swe.FLG_SWIEPH | swe.FLG_SIDEREAL


def _normalize(degrees):
    return float(degrees) % 360.0


def _sun_moon(julian_day):
    sun = swe.calc_ut(julian_day, swe.SUN, EPHEMERIS_FLAGS)[0][0]
    moon = swe.calc_ut(julian_day, swe.MOON, EPHEMERIS_FLAGS)[0][0]
    return _normalize(sun), _normalize(moon)


def _limb_readings(sun, moon):
    """Return current Panchanga limb indices and their unrounded angles."""
    elongation = _normalize(moon - sun)
    yoga_angle = _normalize(moon + sun)
    return {
        "tithi": (int(elongation // 12), elongation, 12.0),
        "karana": (int(elongation // 6), elongation, 6.0),
        "nakshatra": (int(moon // (360.0 / 27.0)), moon, 360.0 / 27.0),
        "yoga": (int(yoga_angle // (360.0 / 27.0)), yoga_angle, 360.0 / 27.0),
    }


def _karana_name(index):
    if index == 0:
        return "किंस्तुघ्न"
    if index >= 57:
        return ("शकुनि", "चतुष्पद", "नाग")[index - 57]
    return KARANA_MOVABLE[(index - 1) % len(KARANA_MOVABLE)]


def _tithi_name(index):
    number = index + 1
    if number == 30:
        return "अमावस्या"
    return TITHI_NAMES[(number - 1) % 15]


def _jd_to_utc(julian_day):
    year, month, day, hour = swe.revjul(julian_day, swe.GREG_CAL)
    whole_seconds = round(hour * 3600)
    day_start = datetime(year, month, day, tzinfo=UTC)
    return day_start + timedelta(seconds=whole_seconds)


def _next_limb_change(julian_day, limb_name, max_days=2):
    """Find the next boundary with a bracketed search, to about one second."""
    start_sun, start_moon = _sun_moon(julian_day)
    initial_index = _limb_readings(start_sun, start_moon)[limb_name][0]
    previous_jd = julian_day
    # Hourly bracketing is comfortably finer than the shortest Panchanga limb.
    steps = int(max_days * 24)
    for step in range(1, steps + 1):
        current_jd = julian_day + step / 24.0
        sun, moon = _sun_moon(current_jd)
        current_index = _limb_readings(sun, moon)[limb_name][0]
        if current_index != initial_index:
            low, high = previous_jd, current_jd
            for _ in range(22):
                middle = (low + high) / 2.0
                mid_sun, mid_moon = _sun_moon(middle)
                mid_index = _limb_readings(mid_sun, mid_moon)[limb_name][0]
                if mid_index == initial_index:
                    low = middle
                else:
                    high = middle
            return _jd_to_utc(high)
        previous_jd = current_jd
    return None


def _sun_event(start_jd, latitude, longitude, event_flag):
    result, times = swe.rise_trans(
        start_jd,
        swe.SUN,
        event_flag,
        (longitude, latitude, 0.0),
        0.0,
        15.0,
        swe.FLG_SWIEPH,
    )
    if result < 0:
        return None
    return float(times[0])


def calculate_daily_panchanga(date_text, latitude, longitude, timezone_name=None):
    """Calculate the daily Panchanga at local sunrise for a date and place."""
    try:
        local_date = date.fromisoformat(date_text)
    except (TypeError, ValueError) as exc:
        raise ValueError("मिति YYYY-MM-DD ढाँचामा हुनुपर्छ।") from exc

    latitude, longitude = validate_coordinates(latitude, longitude)
    zone_name = resolve_timezone(latitude, longitude, timezone_name)
    zone = validate_timezone(zone_name)
    local_midnight = datetime.combine(local_date, time.min, tzinfo=zone)
    utc_midnight = local_midnight.astimezone(UTC)
    start_jd = swe.julday(
        utc_midnight.year, utc_midnight.month, utc_midnight.day,
        utc_midnight.hour + utc_midnight.minute / 60 + utc_midnight.second / 3600,
        swe.GREG_CAL,
    )

    sunrise_jd = _sun_event(start_jd, latitude, longitude, swe.CALC_RISE)
    if sunrise_jd is None:
        raise ValueError("यस मिति र स्थानका लागि सूर्योदय गणना गर्न सकिएन।")
    sunset_jd = _sun_event(start_jd, latitude, longitude, swe.CALC_SET)
    sunrise_utc = _jd_to_utc(sunrise_jd)
    sunrise_local = sunrise_utc.astimezone(zone)
    sunset_local = _jd_to_utc(sunset_jd).astimezone(zone) if sunset_jd is not None else None

    sun, moon = _sun_moon(sunrise_jd)
    readings = _limb_readings(sun, moon)
    change_times = {
        name: _next_limb_change(sunrise_jd, name)
        for name in readings
    }

    tithi_index = readings["tithi"][0]
    paksha = "शुक्ल पक्ष" if tithi_index < 15 else "कृष्ण पक्ष"
    nakshatra_index = readings["nakshatra"][0]
    nakshatra_offset = moon % (360.0 / 27.0)
    pada = min(int(nakshatra_offset / (360.0 / 108.0)) + 1, 4)
    yoga_index = readings["yoga"][0]
    karana_index = readings["karana"][0]

    def local_iso(value):
        return value.astimezone(zone).isoformat(timespec="seconds") if value else None

    def limb_payload(name, label, value):
        return {
            "name": label,
            "index": value,
            "ends_at": local_iso(change_times[name]),
        }

    weekday_index = (sunrise_local.weekday() + 1) % 7
    return {
        "date": local_date.isoformat(),
        "timezone": zone_name,
        "weekday": WEEKDAYS_NE[weekday_index],
        "sunrise": sunrise_local.isoformat(timespec="seconds"),
        "sunset": local_iso(sunset_local),
        "at": "स्थानीय सूर्योदय",
        "tithi": {**limb_payload("tithi", _tithi_name(tithi_index), tithi_index + 1), "paksha": paksha},
        "nakshatra": {**limb_payload("nakshatra", NAKSHATRA_NAMES[nakshatra_index], nakshatra_index + 1), "pada": pada},
        "yoga": limb_payload("yoga", YOGA_NAMES[yoga_index], yoga_index + 1),
        "karana": limb_payload("karana", _karana_name(karana_index), karana_index + 1),
        "calculation": {
            "ephemeris": "Swiss Ephemeris",
            "zodiac": "Sidereal",
            "ayanamsa": "Lahiri",
            "location": {"latitude": latitude, "longitude": longitude},
            "note": "अङ्ग समाप्त हुने समय स्थानीय समयसहित देखाइएको छ। सूर्योदय/सूर्यास्त क्षितिज, उचाइ र वायुमण्डलीय अवस्थाअनुसार केही फरक पर्न सक्छ।",
        },
    }
