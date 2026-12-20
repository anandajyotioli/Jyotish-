import json
from pathlib import Path

from flask import Blueprint, jsonify, request


calendar_events_bp = Blueprint(
    "calendar_events",
    __name__,
    url_prefix="/api/calendar-events"
)

DATA_FILE = Path(__file__).resolve().parent / "data" / "holidays_2083.json"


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

        return jsonify({
            "success": True,
            "year": year,
            "month": int(month_text) if month_text else None,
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
