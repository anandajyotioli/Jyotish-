"""End-to-end Saptavargaja tests using real Swiss Ephemeris positions."""

from pathlib import Path

import pytest
import swisseph as swe

import app
from bphs_relationships import PLANETS
from bphs_saptavargaja import (
    STATUS,
    VARGA_DIVISIONS,
    calculate_saptavargaja,
)


EPHEMERIS_DIR = Path(__file__).resolve().parents[1] / "ephe"

EPOCHS = [
    (1980, 1, 1),
    (2000, 1, 1),
    (2026, 1, 1),
]

PLANET_IDS = {
    "Sun": swe.SUN,
    "Moon": swe.MOON,
    "Mars": swe.MARS,
    "Mercury": swe.MERCURY,
    "Jupiter": swe.JUPITER,
    "Venus": swe.VENUS,
    "Saturn": swe.SATURN,
}

REQUIRED_VARGAS = {
    "rasi": 1,
    "hora": 2,
    "drekkana": 3,
    "saptamsa": 7,
    "navamsa": 9,
    "dwadasamsa": 12,
    "trimsamsa": 30,
}


def _real_sidereal_positions(year, month, day):
    """Get real geocentric Lahiri sidereal longitudes from Swiss Ephemeris."""
    if not EPHEMERIS_DIR.is_dir():
        pytest.fail(f"Swiss Ephemeris directory missing: {EPHEMERIS_DIR}")

    swe.set_ephe_path(str(EPHEMERIS_DIR))
    swe.set_sid_mode(swe.SIDM_LAHIRI, 0, 0)

    jd = swe.julday(year, month, day, 12.0)
    flags = swe.FLG_SWIEPH | swe.FLG_SIDEREAL | swe.FLG_SPEED

    positions = {}

    for name, planet_id in PLANET_IDS.items():
        values, returned_flags = swe.calc_ut(jd, planet_id, flags)

        # Never silently accept Moshier fallback.
        assert returned_flags & swe.FLG_SWIEPH, (
            f"{name}: Swiss Ephemeris files were not used"
        )
        assert returned_flags & swe.FLG_SIDEREAL, (
            f"{name}: sidereal calculation was not returned"
        )

        longitude = float(values[0])
        assert 0.0 <= longitude < 360.0

        positions[name] = {"longitude": longitude}

    return positions


@pytest.mark.parametrize("year,month,day", EPOCHS)
def test_real_swiss_ephemeris_to_saptavargaja_end_to_end(
    year, month, day
):
    positions = _real_sidereal_positions(year, month, day)

    # Exercise the actual production varga builder.
    charts = app.build_vargas(positions)

    assert set(PLANETS).issubset(charts["D1"])

    for varga_name, division in REQUIRED_VARGAS.items():
        chart_name = f"D{division}"
        assert chart_name in charts

        chart = charts[chart_name]

        for planet in PLANETS:
            assert planet in chart

            placement = chart[planet]
            longitude = positions[planet]["longitude"]

            assert isinstance(placement["sign_index"], int)
            assert 0 <= placement["sign_index"] <= 11

            degree = placement["degree_in_sign"]
            assert isinstance(degree, (int, float))
            assert 0.0 <= degree < 30.0

            assert placement["source_longitude"] == pytest.approx(
                longitude, abs=1e-7
            )

            # The varga sign must agree with the production sign function.
            assert placement["sign_index"] == app.varga_sign(
                longitude, division
            )

            # D1 is the original sidereal Rasi placement.
            if division == 1:
                assert placement["degree_in_sign"] == pytest.approx(
                    longitude % 30.0, abs=1e-7
                )

    # Exercise the complete seven-varga Saptavargaja calculator.
    result = calculate_saptavargaja(charts)

    assert result["status"] == STATUS
    assert set(result["planets"]) == set(PLANETS)
    assert result["vargas"] == list(REQUIRED_VARGAS)

    for planet in PLANETS:
        planet_result = result["planets"][planet]

        assert planet_result["status"] == STATUS
        assert set(planet_result["dignity_by_varga"]) == set(
            REQUIRED_VARGAS
        )
        assert set(planet_result["per_varga"]) == set(REQUIRED_VARGAS)

        parts = planet_result["bala"]["parts_virupas"]
        assert set(parts) == set(REQUIRED_VARGAS)

        for varga_name in REQUIRED_VARGAS:
            row = planet_result["per_varga"][varga_name]

            assert row["division"] == REQUIRED_VARGAS[varga_name]
            assert row["dignity"] == planet_result[
                "dignity_by_varga"
            ][varga_name]
            assert row["virupas"] == parts[varga_name]
            assert isinstance(row["virupas"], int)
            assert row["virupas"] > 0

        assert planet_result["bala"]["total_virupas"] == sum(
            parts.values()
        )

    # Explicitly ensure this remains a component, not total Shadbala.
    assert "complete_shadbala" not in result
    assert "total_shadbala" not in result


def test_d1_moolatrikona_uses_exact_natal_degree_near_boundary():
    positions = _real_sidereal_positions(2000, 1, 1)
    positions["Moon"]["longitude"] = 30.0 + 3.999999999999

    charts = app.build_vargas(positions)
    moon_d1 = charts["D1"]["Moon"]

    assert moon_d1["sign_index"] == 1
    assert moon_d1["source_degree_in_sign_exact"] < 4.0
    assert moon_d1["source_degree_in_sign"] == pytest.approx(4.0)

    result = calculate_saptavargaja(charts)
    assert result["planets"]["Moon"]["dignity_by_varga"]["rasi"] != (
        "moolatrikona"
    )


def test_real_ephemeris_epochs_are_distinct():
    """Guard against accidentally reusing one static planetary fixture."""
    snapshots = []

    for year, month, day in EPOCHS:
        positions = _real_sidereal_positions(year, month, day)
        snapshots.append(
            tuple(
                round(positions[planet]["longitude"], 6)
                for planet in PLANETS
            )
        )

    assert len(set(snapshots)) == len(EPOCHS)
