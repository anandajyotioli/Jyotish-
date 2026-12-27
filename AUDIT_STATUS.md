# Nepali Jyotish — Repository Audit Status

Audit basis: uploaded `Jyotish--main.zip` repository snapshot.

## Verified in this environment

- All Python files pass `compileall`.
- All seven JavaScript files pass `node --check`.
- 19 dependency-independent unit tests pass: Ashtakavarga, Vimshottari Dasha, and Panchanga limb tests.
- Varga boundary checks passed for 300 longitude/division combinations, plus the D3, D9 and D30 examples in the repository tests.
- Ephemeris ZIP contains the required `ephe/sepl_18.se1` and `ephe/semo_18.se1` files.
- Re-extracted those files and ran the repository J2000 test successfully: Swiss Ephemeris source flag confirmed, Lahiri ayanamsa 23.8570923537°.
- The repository's production entry point is `server:app` (Procfile and Render Blueprint).
- GitHub Actions workflow was nested one directory too deep; moved to `.github/workflows/python-tests.yml`.
- Corrected the Ashtakavarga Trikona test to inspect the actual first trine group (sign indexes 0, 4, 8).
- Readiness now rejects a non-Swiss fallback and requires the sidereal flag.

## Test limitations

The full unittest suite was attempted from the repository root. It reports 31 tests total, with 27 passing and 4 errors caused by unavailable environment dependencies (`Flask` and `timezonefinder`). The original single Ashtakavarga assertion failure was a test-indexing error and has been corrected. The full suite must be rerun in GitHub Actions or an environment with `requirements.txt` installed.

## Important calculation limitations — not marked complete

1. **D1–D60:** The current `varga_sign()` has explicit formulas for D1, D2, D3, D4, D7, D9, D10, D12, D16, D20, D24, D27, D30, D40, D45 and D60. Other divisions use a generic cyclic fallback. Therefore all D1–D60 outputs are not yet verified as classical divisional charts.
2. **House system:** Placidus cusps are calculated and returned, while planetary house labels use Whole Sign. These are distinct systems and must remain explicitly labelled.
3. **Bhava interpretation:** A new 12-bhava fact-analysis engine now reports every house, including empty houses, with sign, lord, occupants, sign-based aspects, listed conjunctions, natural karakas and linked varga context. It is not yet a complete interpretive engine: Shadbala, verified dasha timing, full dignity relationships, yogas affecting each house and classical source-based synthesis remain incomplete.
4. **Shadbala:** Not implemented as a validated calculation. Do not show a calculated strength value.
5. **Yogas and doshas:** Current module checks a limited set of preliminary indicators (Manglik, Gajakesari, Kaal Sarp and Pitru). Classical exceptions, cancellations, strength conditions and broader yoga coverage are not complete. The API now exposes these only as `status=preliminary`, `verified=false`, and `is_present=null`; the positional condition is reported separately as `base_condition_met`. Missing/invalid chart inputs fail closed as unavailable. These indicators are not final classical yoga/dosha determinations.
6. **Ashtakoota:** Calculation module exists, but this snapshot has no independent reference-fixture test suite proving every koota score and exception.
7. **Panchanga:** Birth-time Panchanga and sunrise-based daily Panchanga are separate. Sunrise calculation currently uses a zero-altitude event setting; local horizon/elevation and independent reference comparisons remain to be validated.
8. **Astronomical validation:** J2000 checks calculation flags and internal consistency. This is not yet a broad independent comparison of planetary longitudes across dates, locations and boundary cases.
9. **Prediction validation:** There is no historical outcome dataset or calibrated prediction-validation lab in this repository.
10. **Other planned systems:** Transit, Muhurta, Jaimini, KP, Tajika, Prashna and a fully source-cited classical knowledge base are not implemented as validated engines.

## Deployment

Use the repository's configured production command:

`gunicorn --bind 0.0.0.0:$PORT --workers 2 --threads 4 --timeout 120 server:app`

Do not switch to `app:app` unless the deployment configuration is deliberately changed and retested.
