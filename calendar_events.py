import json
from pathlib import Path

from flask import Blueprint, jsonify, request


calendar_events_bp = Blueprint(
    "calendar_events",
    __name__,
    url_prefix="/api/calendar-events"
)

DATA_FILE = Path(__file__).resolve().parent / "data" / "holidays_2083.json"


# Verified district-code groups from the Nepal districts API.
KATHMANDU_VALLEY_CODES = {5, 6, 37}

# Nepal's 21 Terai districts: Holi on Falgun 8.
# The remaining 56 hill/mountain districts observe Holi on Falgun 7.
HOLI_TERAI_CODES = {
    2, 3, 4, 7, 8, 9, 11, 12, 14, 25, 27,
    28, 29, 30, 31, 32, 45, 54, 55, 56, 73
}



def load_holiday_data():
    if not DATA_FILE.exists():
        raise FileNotFoundError(
            f"Holiday data file not found: {DATA_FILE}"
        )

    with DATA_FILE.open("r", encoding="utf-8") as file:
        return json.load(file)


def event_matches_month(event, month):
    start_month = int(event["month"])
    end_month = int(event.get("end_month", start_month))

    return start_month <= month <= end_month


@calendar_events_bp.route("/", methods=["GET"])
def get_calendar_events():
    try:
        data = load_holiday_data()

        year = int(request.args.get("year", data["year"]))
        month_text = request.args.get("month")

        if year != int(data["year"]):
            return jsonify({
                "success": False,
                "error": "यस वर्षको बिदा तथा पर्व डेटा उपलब्ध छैन।",
                "year": year
            }), 404

        events = data.get("events", [])

        if month_text is not None:
            month = int(month_text)

            if month < 1 or month > 12:
                return jsonify({
                    "success": False,
                    "error": "महिना १ देखि १२ सम्म हुनुपर्छ।"
                }), 400

            events = [
                event for event in events
                if event_matches_month(event, month)
            ]

        district_code_text = request.args.get("district_code")
        district_code = None

        if district_code_text is not None and district_code_text.strip():
            try:
                district_code = int(district_code_text.strip())
            except ValueError:
                return jsonify({
                    "success": False,
                    "error": "जिल्ला कोड मान्य छैन।"
                }), 400

            if district_code < 1 or district_code > 77:
                return jsonify({
                    "success": False,
                    "error": "जिल्ला कोड १ देखि ७७ सम्म हुनुपर्छ।"
                }), 400

        if district_code is not None:
            filtered_events = []

            for event in events:
                if event.get("type") != "regional_holiday":
                    filtered_events.append(event)
                    continue

                name = event.get("name_en", "")

                # Kathmandu Valley only.
                if name in ("Indra Jatra", "Ghode Jatra"):
                    if district_code in KATHMANDU_VALLEY_CODES:
                        filtered_events.append(event)
                    continue

                # Holi: first date in 56 hill/mountain districts,
                # second date in the 21 specified Terai districts.
                if name == "Holi":
                    is_terai = district_code in HOLI_TERAI_CODES
                    event_day = int(event.get("day", 0))

                    if (event_day == 7 and not is_terai) or (
                        event_day == 8 and is_terai
                    ):
                        filtered_events.append(event)
                    continue

                # Community-specific events remain visible with scope.
                filtered_events.append(event)

            events = filtered_events

        return jsonify({
            "success": True,
            "year": year,
            "month": int(month_text) if month_text else None,
            "district_code": district_code,
            "source": data.get("source", {}),
            "events": events,
            "undated_events": data.get("undated_events", []),
            "not_included": data.get("not_included", [])
        })

    except ValueError:
        return jsonify({
            "success": False,
            "error": "वर्ष वा महिनाको मान्य संख्या दिनुहोस्।"
        }), 400

    except FileNotFoundError as error:
        return jsonify({
            "success": False,
            "error": str(error)
        }), 500

    except (KeyError, TypeError, json.JSONDecodeError) as error:
        return jsonify({
            "success": False,
            "error": "बिदा तथा पर्व डेटा पढ्न समस्या भयो।",
            "details": str(error)
        }), 500
