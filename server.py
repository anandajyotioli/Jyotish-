"""Production entry point and deployment hardening for Nepali Jyotish."""

import logging
import os

from flask import jsonify, request
from werkzeug.middleware.proxy_fix import ProxyFix

from app import app
from ephemeris_validation import run_j2000_test
from panchanga import calculate_daily_panchanga


# Keep request bodies small and avoid trusting arbitrary forwarded headers.
app.config["MAX_CONTENT_LENGTH"] = int(
    os.environ.get("MAX_CONTENT_LENGTH", 1_048_576)
)

app.wsgi_app = ProxyFix(
    app.wsgi_app,
    x_for=1,
    x_proto=1,
    x_host=1,
)

logging.basicConfig(
    level=os.environ.get("LOG_LEVEL", "INFO").upper()
)


@app.get("/health/ready")
def readiness():
    """Verify readiness using the shared J2000 Swiss Ephemeris test."""

    try:
        result = run_j2000_test()

        validation = result.get("validation", {})
        calculation_method = result.get("calculation_method", {})

        if validation.get("passed") is not True:
            raise RuntimeError(
                "J2000 planetary validation failed"
            )

        if calculation_method.get(
            "ephemeris_source_verified"
        ) is not True:
            raise RuntimeError(
                "Swiss Ephemeris source was not verified"
            )

        return jsonify({
            "status": "ready",
            "service": "Nepali Jyotish",
            "ephemeris": "Swiss Ephemeris",
            "sidereal": True,
            "validation": "J2000.0 passed",
        }), 200

    except Exception:
        app.logger.exception("Readiness check failed")

        return jsonify({
            "status": "not_ready",
            "service": "Nepali Jyotish",
        }), 503


@app.get("/api")
def api_index():
    """Provide a discoverable list of primary API routes."""

    return jsonify({
        "service": "Nepali Jyotish API",

        "health": "/health",
        "readiness": "/health/ready",

        "calendar": {
            "today": "/api/calendar/today",
            "month": "/api/calendar/month?year=2083&month=1",
            "convert": "/api/calendar/convert?ad_date=2026-04-14",
            "daily_panchanga": (
                "/api/calendar/panchanga?"
                "date=2026-04-14&lat=27.7172&"
                "lon=85.3240&timezone=Asia/Kathmandu"
            ),
        },

        "jyotish": {
            "chart": "POST /api/chart",
            "varga": "POST /api/varga/<division>",
            "ashtakavarga": "POST /api/strength",
            "vimshottari_dasha": "POST /api/dasha",
            "geocode": "/api/geocode?q=Kathmandu",
            "nepal_locations": (
                "/api/nepal/provinces, /districts, "
                "/local-levels, /search"
            ),
            "ephemeris_test": "/api/ephemeris-test",
        },

        "birth_payload": {
            "date": "YYYY-MM-DD",
            "time": "HH:MM",
            "lat": "latitude in decimal degrees",
            "lon": "longitude in decimal degrees",
            "timezone": "optional IANA timezone",
            "place": "optional display label",
        },
    })


@app.after_request
def add_security_headers(response):

    response.headers.setdefault(
        "X-Content-Type-Options", "nosniff"
    )

    response.headers.setdefault(
        "X-Frame-Options", "SAMEORIGIN"
    )

    response.headers.setdefault(
        "Referrer-Policy",
        "strict-origin-when-cross-origin",
    )

    response.headers.setdefault(
        "Permissions-Policy",
        "geolocation=(self)",
    )

    response.headers.setdefault(
        "Cache-Control", "no-store"
    )

    # Hide internal API exception details.
    if (
        response.status_code >= 500
        and request.path.startswith("/api")
        and response.is_json
    ):

        if request.path.startswith("/api/nepal/"):
            message = "स्थान सेवा अस्थायी रूपमा उपलब्ध छैन।"
        else:
            message = "सर्भरमा अस्थायी समस्या आयो।"

        response.set_data(
            app.json.dumps({
                "success": False,
                "error": message,
            })
        )

    # Add sunrise-based Panchanga to successful birth chart responses.
    if (
        request.path == "/api/chart"
        and response.is_json
        and response.status_code == 200
    ):

        payload = response.get_json(silent=True)

        birth = (
            payload.get("birth")
            if isinstance(payload, dict)
            else None
        )

        if isinstance(birth, dict):

            try:
                birth["daily_panchanga"] = calculate_daily_panchanga(
                    birth["date"],
                    birth["latitude"],
                    birth["longitude"],
                    birth.get("timezone"),
                )

            except (KeyError, TypeError, ValueError) as error:

                birth["daily_panchanga"] = {
                    "success": False,
                    "error": str(error),
                }

            except Exception:

                app.logger.exception(
                    "Birth sunrise Panchanga calculation failed"
                )

                birth["daily_panchanga"] = {
                    "success": False,
                    "error": (
                        "जन्मदिनको सूर्योदय पञ्चाङ्ग "
                        "निकाल्न सकिएन।"
                    ),
                }

            response.set_data(
                app.json.dumps(payload)
            )

    return response


@app.errorhandler(413)
def request_too_large(_error):

    return jsonify({
        "success": False,
        "error": "अनुरोधको आकार सीमा नाघ्यो।",
    }), 413


@app.errorhandler(404)
def not_found(_error):

    if (
        request.path.startswith("/api/")
        or request.path == "/api"
    ):

        return jsonify({
            "success": False,
            "error": "API endpoint भेटिएन।",
        }), 404

    return "पृष्ठ भेटिएन।", 404


@app.errorhandler(405)
def method_not_allowed(_error):

    return jsonify({
        "success": False,
        "error": "यो HTTP method अनुमति छैन।",
    }), 405


@app.errorhandler(500)
def internal_error(error):

    app.logger.error(
        "Unhandled server error: %s",
        error,
    )

    return jsonify({
        "success": False,
        "error": "सर्भरमा आन्तरिक समस्या आयो।",
    }), 500


if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", "5000")),
      )
