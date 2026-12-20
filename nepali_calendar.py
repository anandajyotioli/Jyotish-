"""
Nepali Jyotish
Nepali Bikram Sambat Calendar API

Features:
- AD to BS date conversion
- Nepal local date (Asia/Kathmandu)
- Nepali month and weekday names
- Full BS month calendar
- Sunrise-based daily Panchanga
- Verified calendar limit through BS 2083
"""

from datetime import date as GregorianDate, datetime
from zoneinfo import ZoneInfo

from flask import Blueprint, jsonify, render_template, request
from sambat import date as BSDate
from bs_date_utils import parse_bs_date

from panchanga import calculate_daily_panchanga
from location_time import LocationTimeError


calendar_bp = Blueprint(
    "nepali_calendar",
    __name__,
    url_prefix="/api/calendar"
)

NEPAL_TZ = ZoneInfo("Asia/Kathmandu")
MAX_VERIFIED_BS_YEAR = 2083


MONTHS_NE = [
    "बैशाख", "जेठ", "असार", "साउन",
    "भदौ", "असोज", "कात्तिक", "मंसिर",
    "पुस", "माघ", "फागुन", "चैत"
]

MONTHS_EN = [
    "Baisakh", "Jestha", "Ashar", "Shrawan",
    "Bhadra", "Ashwin", "Kartik", "Mangsir",
    "Poush", "Magh", "Falgun", "Chaitra"
]

WEEKDAYS_NE = [
    "आइतबार", "सोमबार", "मङ्गलबार",
    "बुधबार", "बिहीबार", "शुक्रबार", "शनिबार"
]

WEEKDAYS_EN = [
    "Sunday", "Monday", "Tuesday",
    "Wednesday", "Thursday", "Friday", "Saturday"
]

DIGITS = str.maketrans(
    "0123456789",
    "०१२३४५६७८९"
)


def nepali_number(value):
    return str(value).translate(DIGITS)


def get_nepal_today():
    return datetime.now(NEPAL_TZ).date()


def convert_ad_to_bs(ad_date):
    return BSDate.from_gregorian(ad_date)


def format_bs_date(bs_date):
    weekday_index = (bs_date.weekday() + 1) % 7

    return {
        "year": bs_date.year,
        "month": bs_date.month,
        "month_name_ne": MONTHS_NE[bs_date.month - 1],
        "month_name_en": MONTHS_EN[bs_date.month - 1],
        "day": bs_date.day,
        "weekday_ne": WEEKDAYS_NE[weekday_index],
        "weekday_en": WEEKDAYS_EN[weekday_index],
        "formatted_ne": (
            f"{nepali_number(bs_date.year)} "
            f"{MONTHS_NE[bs_date.month - 1]} "
            f"{nepali_number(bs_date.day)} गते"
        ),
        "formatted_en": (
            f"{bs_date.year}/"
            f"{bs_date.month:02d}/"
            f"{bs_date.day:02d}"
        )
    }


@calendar_bp.get("/today")
def calendar_today():
    try:
        ad_today = get_nepal_today()
        bs_today = convert_ad_to_bs(ad_today)

        if bs_today.year > MAX_VERIFIED_BS_YEAR:
            return jsonify({
                "success": False,
                "error": "२०८४ साल वा त्यसपछिको प्रमाणित पात्रो उपलब्ध छैन।"
            }), 503

        result = format_bs_date(bs_today)

        return jsonify({
            "success": True,
            "calendar": "Bikram Sambat",
            "timezone": "Asia/Kathmandu",
            "ad_date": ad_today.isoformat(),
            "bs_date": result,
            "bs_date_iso": (
                f"{bs_today.year:04d}-{bs_today.month:02d}-{bs_today.day:02d}"
            )
        })

    except Exception:
        return jsonify({
            "success": False,
            "error": "आजको नेपाली मिति निकाल्न सकिएन।"
        }), 500


@calendar_bp.get("/convert")
def calendar_convert():
    ad_text = request.args.get("ad_date", "").strip()

    if not ad_text:
        return jsonify({
            "success": False,
            "error": "ad_date आवश्यक छ।"
        }), 400

    try:
        ad_date = GregorianDate.fromisoformat(ad_text)
        bs_date = convert_ad_to_bs(ad_date)

        if bs_date.year > MAX_VERIFIED_BS_YEAR:
            return jsonify({
                "success": False,
                "error": "२०८४ साल वा त्यसपछिको प्रमाणित मिति उपलब्ध छैन।"
            }), 400

        return jsonify({
            "success": True,
            "ad_date": ad_date.isoformat(),
            "bs_date": format_bs_date(bs_date)
        })

    except ValueError:
        return jsonify({
            "success": False,
            "error": "मिति गलत छ वा उपलब्ध गणना सीमाभन्दा बाहिर छ।"
        }), 400

    except Exception:
        return jsonify({
            "success": False,
            "error": "मिति रूपान्तरण गर्न सकिएन।"
        }), 500


@calendar_bp.get("/month")
def calendar_month():
    try:
        today_bs = convert_ad_to_bs(get_nepal_today())

        year = request.args.get(
            "year",
            default=today_bs.year,
            type=int
        )

        month = request.args.get(
            "month",
            default=today_bs.month,
            type=int
        )

        if not 1 <= month <= 12:
            return jsonify({
                "success": False,
                "error": "महिना १ देखि १२ सम्म हुनुपर्छ।"
            }), 400

        if year > MAX_VERIFIED_BS_YEAR:
            return jsonify({
                "success": False,
                "error": "२०८४ साल वा त्यसपछिको प्रमाणित पात्रो उपलब्ध छैन।"
            }), 400

        first_day = BSDate(year, month, 1)
        total_days = first_day.days_in_month()

        days = []
        weeks = []

        # आइतबारबाट सुरु हुने पात्रो
        first_weekday = (first_day.weekday() + 1) % 7
        week = [None] * first_weekday

        for day_number in range(1, total_days + 1):
            bs_day = BSDate(year, month, day_number)
            ad_day = bs_day.to_gregorian()

            weekday_index = (bs_day.weekday() + 1) % 7

            day_data = {
                "day": day_number,
                "day_ne": nepali_number(day_number),
                "weekday_ne": WEEKDAYS_NE[weekday_index],
                "weekday_en": WEEKDAYS_EN[weekday_index],
                "ad_date": ad_day.isoformat(),
                "bs_date": (
                    f"{bs_day.year:04d}-{bs_day.month:02d}-{bs_day.day:02d}"
                ),
                "is_saturday": weekday_index == 6
            }

            days.append(day_data)
            week.append(day_data)

            if len(week) == 7:
                weeks.append(week)
                week = []

        if week:
            week.extend([None] * (7 - len(week)))
            weeks.append(week)

        return jsonify({
            "success": True,
            "year": year,
            "month": month,
            "month_name_ne": MONTHS_NE[month - 1],
            "month_name_en": MONTHS_EN[month - 1],
            "total_days": total_days,
            "weekdays": WEEKDAYS_NE,
            "days": days,
            "weeks": weeks
        })

    except ValueError:
        return jsonify({
            "success": False,
            "error": "यो वर्षको पात्रो उपलब्ध गणना सीमाभन्दा बाहिर छ।"
        }), 400

    except Exception:
        return jsonify({
            "success": False,
            "error": "महिनाको पात्रो निकाल्न सकिएन।"
        }), 500


@calendar_bp.get("/panchanga")
def daily_panchanga():
    """Return the sunrise-based daily Panchanga for a date and coordinates."""
    bs_date_text = request.args.get("bs_date", "").strip()
    date_text = request.args.get("date", "").strip()
    latitude = request.args.get("lat", type=float)
    longitude = request.args.get("lon", type=float)
    timezone_name = request.args.get("timezone", default=None, type=str)

    if (not bs_date_text and not date_text) or latitude is None or longitude is None:
        return jsonify({
            "success": False,
            "error": "विक्रम संवत् मिति, lat र lon आवश्यक छन्।"
        }), 400

    try:
        normalized_bs = None
        if bs_date_text:
            normalized_bs, gregorian_date = parse_bs_date(bs_date_text)
            date_text = gregorian_date.isoformat()

        result = calculate_daily_panchanga(
            date_text, latitude, longitude, timezone_name
        )
        response = {"success": True, "panchanga": result}
        if normalized_bs:
            response["bs_date"] = normalized_bs
        return jsonify(response)
    except (ValueError, LocationTimeError) as error:
        return jsonify({"success": False, "error": str(error)}), 400
    except Exception:
        return jsonify({
            "success": False,
            "error": "पञ्चाङ्ग गणना गर्न सकिएन।"
        }), 500


@calendar_bp.get("/panchanga/page")
def daily_panchanga_page():
    """Render the interactive daily Panchanga page."""
    return render_template("daily_panchanga.html")
