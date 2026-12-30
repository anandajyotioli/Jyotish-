import math

from app import calculate_planets


def test_planets_include_swiss_equatorial_declination():
    positions = calculate_planets(2451545.0)

    expected = {
        "Sun", "Moon", "Mars", "Mercury",
        "Jupiter", "Venus", "Saturn",
        "Rahu", "Ketu",
    }
    assert set(positions) == expected

    for name, data in positions.items():
        value = data["equatorial_declination_degrees"]
        assert isinstance(value, (int, float)), name
        assert math.isfinite(value), name
        assert -30.0 <= value <= 30.0, (name, value)

    assert (
        positions["Ketu"]["equatorial_declination_degrees"]
        == round(
            -positions["Rahu"]["equatorial_declination_degrees"],
            6,
        )
    )


def test_equatorial_declination_is_not_replacing_ecliptic_latitude():
    positions = calculate_planets(2451545.0)

    for data in positions.values():
        assert "latitude" in data
        assert "longitude" in data
        assert "equatorial_declination_degrees" in data
