import pytest

from app import build_vargas


@pytest.mark.parametrize(
    ("division", "expected_degree"),
    [
        (1, 10.25),
        (2, 20.50),
        (3, 0.75),
        (4, 11.00),
        (9, 2.25),
        (60, 15.00),
    ],
)
def test_varga_degree_metadata(division, expected_degree):
    result = build_vargas({
        "Sun": {"longitude": 10.25},
    })

    planet = result[f"D{division}"]["Sun"]

    assert planet["degree_in_sign"] == pytest.approx(expected_degree)
    assert planet["longitude"] == pytest.approx(
        planet["sign_index"] * 30 + expected_degree
    )
    assert planet["source_longitude"] == pytest.approx(10.25)
    assert planet["source_degree_in_sign"] == pytest.approx(10.25)


def test_varga_metadata_preserves_exact_source_degree_near_boundary():
    longitude = 30.0 + 3.999999999999
    planet = build_vargas({
        "Moon": {"longitude": longitude},
    })["D1"]["Moon"]

    # Existing rounded API fields remain unchanged.
    assert planet["source_degree_in_sign"] == pytest.approx(4.0)
    assert planet["degree_in_sign"] == pytest.approx(4.0)

    # Exact metadata preserves the correct side of the boundary.
    assert planet["source_degree_in_sign_exact"] < 4.0
    assert planet["source_degree_in_sign_exact"] == pytest.approx(
        3.999999999999
    )


def test_varga_metadata_preserves_existing_sign_fields():
    result = build_vargas({
        "Sun": {"longitude": 10.25},
    })

    for division in (1, 2, 3, 9, 60):
        planet = result[f"D{division}"]["Sun"]
        assert isinstance(planet["sign"], str)
        assert isinstance(planet["sign_en"], str)
        assert isinstance(planet["sign_index"], int)


def test_unsupported_varga_remains_unavailable():
    result = build_vargas({
        "Sun": {"longitude": 10.25},
    })

    assert result["D13"] == {}


def test_d30_midpoints_map_to_middle_of_each_divisional_sign():
    cases = (
        (0, (2.5, 7.5, 14.0, 21.5, 27.5), (0, 10, 8, 2, 6)),
        (30, (2.5, 8.5, 16.0, 22.5, 27.5), (1, 5, 11, 9, 7)),
    )

    for start, midpoints, signs in cases:
        for degree, expected_sign in zip(midpoints, signs):
            planet = build_vargas({
                "Sun": {"longitude": start + degree}
            })["D30"]["Sun"]

            assert planet["sign_index"] == expected_sign
            assert planet["degree_in_sign"] == pytest.approx(15.0)


def test_d30_boundaries_start_at_zero_degrees():
    cases = (
        (0, (5.0, 10.0, 18.0, 25.0), (10, 8, 2, 6)),
        (30, (5.0, 12.0, 20.0, 25.0), (5, 11, 9, 7)),
    )

    for start, boundaries, signs in cases:
        for degree, expected_sign in zip(boundaries, signs):
            planet = build_vargas({
                "Sun": {"longitude": start + degree}
            })["D30"]["Sun"]

            assert planet["sign_index"] == expected_sign
            assert planet["degree_in_sign"] == pytest.approx(0.0)
