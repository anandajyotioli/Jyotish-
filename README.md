# नेपाली ज्योतिष (Jyotish-)

Flask server for the Nepali Bikram Sambat calendar and Vedic astrology tools. The application uses Swiss Ephemeris with Lahiri sidereal settings for planetary calculations.

## Features

- Bikram Sambat today, month calendar, and AD-to-BS conversion (verified data through BS 2083).
- Birth chart: planetary positions, ascendant, houses, D1-D60 divisional chart output, all-12-bhava fact analysis, aspects, conjunctions, and point-in-time Panchanga.
- Vimshottari Dasha and Ashtakavarga APIs, including Shodhana and Shodhya Pinda.
- Geocoding and Nepal province/district/local-level lookup APIs.
- Daily sunrise Panchanga (weekday, tithi, nakshatra, yoga, karana, sunrise/sunset and limb end-times).
- Responsive web pages at `/`, `/jyotish`, and `/api/calendar/panchanga/page`.

Astrological calculations are informational and tradition-dependent. Compare results with the convention or Panchanga you follow. Sunrise can vary with elevation, horizon and atmospheric refraction.

## Local development

Python 3.12 is recommended. From the repository root:

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\\Scripts\\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python server.py
```

Open `http://127.0.0.1:5000/`. The chart page is `/jyotish`; the standalone daily Panchanga page is `/api/calendar/panchanga/page`.

Run the test suite:

```bash
python -m unittest discover -s tests -p 'test_*.py' -v
```

Production WSGI entry point is `server:app`; `app.py` remains the calculation and route module. For a local Gunicorn run:

```bash
gunicorn --bind 0.0.0.0:8000 --workers 2 --threads 4 --timeout 120 server:app
```

## Deploy to Render

The checked-in `render.yaml` defines a Python web service, installs `requirements.txt`, runs Gunicorn against `server:app`, and probes `/health/ready`. Connect the repository in Render and select **Blueprint** deployment. Render supplies `$PORT`; do not hardcode a production port. The free plan may sleep when idle and cold starts can take time.

## HTTP endpoints

### Pages and health

- `GET /` — Nepali calendar
- `GET /jyotish` — birth chart
- `GET /api/calendar/panchanga/page` — daily sunrise Panchanga UI
- `GET /health` — liveness
- `GET /health/ready` — Swiss Ephemeris readiness
- `GET /api` — API route index and birth payload shape

### Calendar and Panchanga

- `GET /api/calendar/today`
- `GET /api/calendar/month?year=2083&month=1`
- `GET /api/calendar/convert?ad_date=2026-04-14`
- `GET /api/calendar/panchanga?date=2026-04-14&lat=27.7172&lon=85.3240&timezone=Asia/Kathmandu`

### Birth calculations (JSON POST)

All endpoints accept the same birth payload:

```json
{
  "date": "2000-01-01",
  "time": "12:00",
  "lat": 27.7172,
  "lon": 85.3240,
  "timezone": "Asia/Kathmandu",
  "place": "Kathmandu, Nepal"
}
```

- `POST /api/chart` — complete chart, with `panchang` at birth time and `birth.daily_panchanga` evaluated at local sunrise.
- `POST /api/varga/<division>` — requested divisional chart, division 1–60.
- `POST /api/strength` — Ashtakavarga.
- `POST /api/dasha` — Vimshottari Dasha.

### Location and validation

- `GET /api/geocode?q=Kathmandu`
- `GET /api/nepal/provinces`
- `GET /api/nepal/districts?province_code=...`
- `GET /api/nepal/local-levels?district_code=...`
- `GET /api/nepal/search?q=Kathmandu`
- `POST /api/nepal/refresh` — refresh public administrative data cache.
- `GET /api/ephemeris-test` — J2000 reference calculation.

Invalid user input returns HTTP 400; unavailable location data returns 503; unexpected API failures return a generic JSON error while details are logged server-side. The service is stateless and needs no database or secret environment variables. Geocoding and Nepal administrative lookup depend on their public upstream services; core chart calculations do not.

## Configuration

- `PORT`: listening port (Render sets this automatically).
- `LOG_LEVEL`: Python logging level; defaults to `INFO` in `server.py`.
- `MAX_CONTENT_LENGTH`: maximum request body in bytes; defaults to 1 MiB.

## Calculation validation status

See [AUDIT_STATUS.md](AUDIT_STATUS.md) for the verified checks and features that are still incomplete. In particular, some D divisions currently use a generic cyclic convention; they must not be treated as fully validated classical vargas. Shadbala and complete 12-bhava interpretation are not yet implemented.
