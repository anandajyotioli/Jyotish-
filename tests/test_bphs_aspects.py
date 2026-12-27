import pytest

from bphs_aspects import (
    SPECIAL_ASPECTS,
    quantitative_drishti,
    sign_aspect_fraction,
)


@pytest.mark.parametrize("planet", [
    "Sun", "Moon", "Mars", "Mercury", "Jupiter",
    "Venus", "Saturn",
])
def test_all_planets_have_full_seventh_aspect(planet):
    assert sign_aspect_fraction(planet, 7) == 1.0


@pytest.mark.parametrize("planet,positions", [
    ("Mars", (4, 8)),
    ("Jupiter", (5, 9)),
    ("Saturn", (3, 10)),
])
def test_bphs_special_aspects_are_full(planet, positions):
    for position in positions:
        assert sign_aspect_fraction(planet, position) == 1.0


@pytest.mark.parametrize("planet", [
    "Sun", "Moon", "Mars", "Mercury", "Jupiter",
    "Venus", "Saturn",
])
def test_ordinary_graded_aspects(planet):
    expected = {
        3: 0.25, 10: 0.25,
        5: 0.50, 9: 0.50,
        4: 0.75, 8: 0.75,
    }
    special = SPECIAL_ASPECTS.get(planet, {})
    for position, fraction in expected.items():
        if position not in special:
            assert sign_aspect_fraction(planet, position) == fraction


@pytest.mark.parametrize("planet", [
    "Sun", "Moon", "Mars", "Mercury", "Jupiter",
    "Venus", "Saturn",
])
def test_unlisted_aspects_are_zero(planet):
    special = SPECIAL_ASPECTS.get(planet, {})
    for position in (1, 2, 6, 11, 12):
        assert sign_aspect_fraction(planet, position) == 0.0


@pytest.mark.parametrize("planet", ["Rahu", "Ketu"])
def test_nodes_are_not_treated_as_bphs_verified_grahas(planet):
    with pytest.raises(ValueError):
        sign_aspect_fraction(planet, 7)


@pytest.mark.parametrize("value", [0, 13, -1, 1.5, True, None, "invalid"])
def test_invalid_counted_signs_are_rejected(value):
    with pytest.raises(ValueError):
        sign_aspect_fraction("Mars", value)


def test_quantitative_drishti_remains_experimental():
    result = quantitative_drishti("Mars", 100.0, 0.0)
    assert result["validation_status"] == (
        "experimental_only_not_reference_validated"
    )
    assert result["drik_bala_aggregation"] == "not_calculated"
