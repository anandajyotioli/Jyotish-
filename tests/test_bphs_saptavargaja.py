import pytest

from bphs_relationships import PLANETS
from bphs_saptavargaja import (
    VARGA_DIVISIONS,
    STATUS,
    calculate_saptavargaja,
)


OWN_SIGNS = {
    "Sun": 4,
    "Moon": 3,
    "Mars": 0,
    "Mercury": 2,
    "Jupiter": 8,
    "Venus": 1,
    "Saturn": 9,
}


def make_charts():
    charts = {}

    for division in VARGA_DIVISIONS.values():
        chart = {}
        for planet in PLANETS:
            chart[planet] = {
                "sign_index": OWN_SIGNS[planet],
                "degree_in_sign": 25.0,
            }
        charts[f"D{division}"] = chart

    return charts


def test_seven_varga_charts_are_calculated():
    result = calculate_saptavargaja(make_charts())

    assert result["status"] == STATUS
    assert set(result["planets"]) == set(PLANETS)
    assert len(result["vargas"]) == 7


def test_own_and_moolatrikona_signs_are_distinguished():
    result = calculate_saptavargaja(make_charts())

    moolatrikona_signs = {
        "Sun": 4,
        "Moon": 1,
        "Mars": 0,
        "Mercury": 5,
        "Jupiter": 8,
        "Venus": 6,
        "Saturn": 10,
    }

    for planet in PLANETS:
        item = result["planets"][planet]
        expected = (
            "moolatrikona"
            if OWN_SIGNS[planet] == moolatrikona_signs[planet]
            else "own"
        )

        # D1 fixture uses 25 degrees, outside each applicable
        # Moolatrikona degree band.
        assert item["dignity_by_varga"]["rasi"] == "own"

        for name in ("hora", "drekkana", "saptamsa", "navamsa",
                     "dwadasamsa", "trimsamsa"):
            assert item["dignity_by_varga"][name] == expected


def test_sun_moolatrikona_degree_boundary():
    charts = make_charts()

    for division in VARGA_DIVISIONS.values():
        charts[f"D{division}"]["Sun"] = {
            "sign_index": 4,
            "degree_in_sign": 19.999,
        }

    result = calculate_saptavargaja(charts)
    assert all(
        row["dignity"] == "moolatrikona"
        for row in result["planets"]["Sun"]["per_varga"].values()
    )
    assert result["planets"]["Sun"]["bala"]["total_virupas"] == 315


def test_sun_at_twenty_degrees_is_own_in_d1():
    charts = make_charts()

    for division in VARGA_DIVISIONS.values():
        charts[f"D{division}"]["Sun"] = {
            "sign_index": 4,
            "degree_in_sign": 20.0,
        }

    result = calculate_saptavargaja(charts)

    assert result["planets"]["Sun"]["per_varga"]["rasi"]["dignity"] == "own"

    for name in ("hora", "drekkana", "saptamsa", "navamsa",
                 "dwadasamsa", "trimsamsa"):
        assert result["planets"]["Sun"]["per_varga"][name]["dignity"] == "moolatrikona"


def test_d30_moolatrikona_does_not_use_remapped_degree_band():
    charts = make_charts()
    charts["D30"]["Sun"] = {
        "sign_index": 4,
        "degree_in_sign": 29.9,
    }

    result = calculate_saptavargaja(charts)

    assert result["planets"]["Sun"]["per_varga"]["trimsamsa"]["dignity"] == "moolatrikona"


@pytest.mark.parametrize(
    "planet,sign,degree,expected_moola",
    [
        ("Moon", 1, 2.999, False),
        ("Moon", 1, 3.0, False),
        ("Moon", 1, 3.999, False),
        ("Moon", 1, 4.0, True),
        ("Mercury", 5, 14.999, False),
        ("Mercury", 5, 15.0, False),
        ("Mercury", 5, 15.999, False),
        ("Mercury", 5, 16.0, True),
        ("Mercury", 5, 19.999, True),
        ("Mercury", 5, 20.0, False),
    ],
)
def test_moon_and_mercury_d1_moolatrikona_boundaries(
    planet, sign, degree, expected_moola
):
    charts = make_charts()
    charts["D1"][planet] = {
        "sign_index": sign,
        "degree_in_sign": degree,
    }

    result = calculate_saptavargaja(charts)
    actual = (
        result["planets"][planet]["per_varga"]["rasi"]["dignity"]
        == "moolatrikona"
    )

    assert actual is expected_moola


def test_mercury_at_twenty_degrees_is_own_in_d1():
    charts = make_charts()
    charts["D1"]["Mercury"] = {
        "sign_index": 5,
        "degree_in_sign": 20.0,
    }

    result = calculate_saptavargaja(charts)

    assert (
        result["planets"]["Mercury"]["per_varga"]["rasi"]["dignity"]
        == "own"
    )


def test_divisional_moolatrikona_uses_sign_not_transformed_degree():
    charts = make_charts()

    charts["D2"]["Moon"] = {
        "sign_index": 1,
        "degree_in_sign": 1.0,
    }
    charts["D2"]["Mercury"] = {
        "sign_index": 5,
        "degree_in_sign": 1.0,
    }

    result = calculate_saptavargaja(charts)

    assert (
        result["planets"]["Moon"]["per_varga"]["hora"]["dignity"]
        == "moolatrikona"
    )
    assert (
        result["planets"]["Mercury"]["per_varga"]["hora"]["dignity"]
        == "moolatrikona"
    )


def test_mercury_moolatrikona_is_retained_in_divisional_signs():
    charts = make_charts()

    for division in VARGA_DIVISIONS.values():
        charts[f"D{division}"]["Mercury"] = {
            "sign_index": 5,
            "degree_in_sign": 17.0,
        }

    result = calculate_saptavargaja(charts)

    assert all(
        row["dignity"] == "moolatrikona"
        for row in result["planets"]["Mercury"]["per_varga"].values()
    )


def test_divisional_sign_lord_relationship_is_used():
    charts = make_charts()

    # D1 positions: Sun in Aries, Venus in Libra.
    # Natural and temporary Sun-Venus relationship is enemy.
    charts["D1"]["Sun"] = {
        "sign_index": 0,
        "degree_in_sign": 10.0,
    }
    charts["D1"]["Venus"] = {
        "sign_index": 6,
        "degree_in_sign": 20.0,
    }

    # In D2, Sun occupies Taurus, whose lord is Venus.
    charts["D2"]["Sun"] = {
        "sign_index": 1,
        "degree_in_sign": 10.0,
    }

    result = calculate_saptavargaja(charts)
    sun_d2 = result["planets"]["Sun"]["per_varga"]["hora"]

    assert sun_d2["sign_lord"] == "Venus"
    assert sun_d2["relationship_to_sign_lord"] == "extreme_enemy"
    assert sun_d2["dignity"] == "extreme_enemy"
    assert sun_d2["virupas"] == 2


def test_d30_is_included():
    result = calculate_saptavargaja(make_charts())

    assert "trimsamsa" in result["planets"]["Sun"]["per_varga"]
    assert result["planets"]["Sun"]["per_varga"]["trimsamsa"]["division"] == 30


def test_missing_varga_is_rejected():
    charts = make_charts()
    del charts["D30"]

    with pytest.raises(ValueError, match="Missing required varga"):
        calculate_saptavargaja(charts)


def test_missing_planet_is_rejected():
    charts = make_charts()
    del charts["D9"]["Saturn"]

    with pytest.raises(ValueError, match="missing classical planet"):
        calculate_saptavargaja(charts)


@pytest.mark.parametrize(
    "bad_sign",
    [-1, 12, 2.5, True, "3"],
)
def test_invalid_sign_is_rejected(bad_sign):
    charts = make_charts()
    charts["D1"]["Sun"]["sign_index"] = bad_sign

    with pytest.raises(ValueError, match="invalid sign_index"):
        calculate_saptavargaja(charts)


@pytest.mark.parametrize(
    "bad_degree",
    [-0.1, 30, float("nan"), float("inf"), True, "12"],
)
def test_invalid_degree_is_rejected(bad_degree):
    charts = make_charts()
    charts["D1"]["Sun"]["degree_in_sign"] = bad_degree

    with pytest.raises(ValueError, match="invalid degree_in_sign"):
        calculate_saptavargaja(charts)


@pytest.mark.parametrize(
    "planet,sign,degree,expected_moola",
    [
        # Sun: Leo 0°–20°
        ("Sun", 4, 0.0, True),
        ("Sun", 4, 19.999, True),
        ("Sun", 4, 20.0, False),

        # Moon: Taurus 4°–30°
        ("Moon", 1, 3.999, False),
        ("Moon", 1, 4.0, True),
        ("Moon", 1, 29.999, True),

        # Mars: Aries 0°–12°
        ("Mars", 0, 0.0, True),
        ("Mars", 0, 11.999, True),
        ("Mars", 0, 12.0, False),

        # Mercury: Virgo 16°–20°
        ("Mercury", 5, 15.999, False),
        ("Mercury", 5, 16.0, True),
        ("Mercury", 5, 19.999, True),
        ("Mercury", 5, 20.0, False),

        # Jupiter: Sagittarius 0°–10°
        ("Jupiter", 8, 0.0, True),
        ("Jupiter", 8, 9.999, True),
        ("Jupiter", 8, 10.0, False),

        # Venus: Libra 0°–15°
        ("Venus", 6, 0.0, True),
        ("Venus", 6, 14.999, True),
        ("Venus", 6, 15.0, False),

        # Saturn: Aquarius 0°–20°
        ("Saturn", 10, 0.0, True),
        ("Saturn", 10, 19.999, True),
        ("Saturn", 10, 20.0, False),
    ],
)
def test_all_seven_planets_d1_moolatrikona_degree_boundaries(
    planet, sign, degree, expected_moola
):
    charts = make_charts()
    charts["D1"][planet] = {
        "sign_index": sign,
        "degree_in_sign": degree,
    }

    result = calculate_saptavargaja(charts)
    actual = (
        result["planets"][planet]["per_varga"]["rasi"]["dignity"]
        == "moolatrikona"
    )

    assert actual is expected_moola

@pytest.mark.parametrize(
    "relationship_planet,d1_sign,divisional_sign,expected,virupas",
    [
        ("Moon", 1, 3, "extreme_friend", 20),
        ("Mercury", 1, 2, "friend", 15),
        ("Moon", 6, 3, "neutral", 10),
        ("Mercury", 4, 2, "enemy", 4),
        ("Venus", 6, 1, "extreme_enemy", 2),
    ],
)
def test_divisional_sign_lord_all_compound_categories(
    relationship_planet,
    d1_sign,
    divisional_sign,
    expected,
    virupas,
):
    charts = make_charts()

    # Sun is in Aries in D1.
    charts["D1"]["Sun"] = {
        "sign_index": 0,
        "degree_in_sign": 10.0,
    }

    # Set the D1 position of the divisional sign lord.
    charts["D1"][relationship_planet] = {
        "sign_index": d1_sign,
        "degree_in_sign": 10.0,
    }

    # Sun occupies a sign ruled by the selected planet in D2.
    charts["D2"]["Sun"] = {
        "sign_index": divisional_sign,
        "degree_in_sign": 10.0,
    }

    result = calculate_saptavargaja(charts)
    sun_d2 = result["planets"]["Sun"]["per_varga"]["hora"]

    assert sun_d2["sign_lord"] == relationship_planet
    assert sun_d2["relationship_to_sign_lord"] == expected
    assert sun_d2["dignity"] == expected
    assert sun_d2["virupas"] == virupas
