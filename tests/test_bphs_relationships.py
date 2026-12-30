import pytest

from bphs_relationships import (
    PLANETS,
    natural_relationship,
    temporary_relationship,
    compound_relationship,
    resolve_bphs_relationships,
)


def test_known_natural_relationships():
    assert natural_relationship("Sun", "Moon") == "friend"
    assert natural_relationship("Sun", "Mercury") == "neutral"
    assert natural_relationship("Sun", "Venus") == "enemy"

    assert natural_relationship("Moon", "Mars") == "neutral"
    assert natural_relationship("Mars", "Mercury") == "enemy"
    assert natural_relationship("Mercury", "Jupiter") == "neutral"

    assert natural_relationship("Jupiter", "Venus") == "enemy"
    assert natural_relationship("Venus", "Saturn") == "friend"
    assert natural_relationship("Saturn", "Jupiter") == "neutral"


def test_temporary_relationship_house_positions():
    assert temporary_relationship(0, 1) == "friend"   # 2nd
    assert temporary_relationship(0, 2) == "friend"   # 3rd
    assert temporary_relationship(0, 3) == "friend"   # 4th
    assert temporary_relationship(0, 9) == "friend"   # 10th
    assert temporary_relationship(0, 10) == "friend"  # 11th
    assert temporary_relationship(0, 11) == "friend"  # 12th

    assert temporary_relationship(0, 0) == "enemy"    # 1st
    assert temporary_relationship(0, 4) == "enemy"    # 5th
    assert temporary_relationship(0, 5) == "enemy"    # 6th
    assert temporary_relationship(0, 6) == "enemy"    # 7th
    assert temporary_relationship(0, 7) == "enemy"    # 8th
    assert temporary_relationship(0, 8) == "enemy"    # 9th


def test_temporary_relationship_is_mutual():
    for first in range(12):
        for second in range(12):
            assert temporary_relationship(
                first, second
            ) == temporary_relationship(second, first)


@pytest.mark.parametrize(
    "natural,temporary,expected",
    [
        ("friend", "friend", "extreme_friend"),
        ("friend", "neutral", "friend"),
        ("neutral", "friend", "friend"),
        ("enemy", "neutral", "enemy"),
        ("neutral", "enemy", "enemy"),
        ("friend", "enemy", "neutral"),
        ("enemy", "friend", "neutral"),
        ("neutral", "neutral", "neutral"),
        ("enemy", "enemy", "extreme_enemy"),
    ],
)
def test_compound_relationship_matrix(natural, temporary, expected):
    assert compound_relationship(
        natural, temporary
    ) == expected


def test_complete_chart_relationship_matrix():
    signs = {
        "Sun": 0,
        "Moon": 1,
        "Mars": 2,
        "Mercury": 3,
        "Jupiter": 4,
        "Venus": 5,
        "Saturn": 6,
    }

    result = resolve_bphs_relationships(signs)

    assert set(result) == set(PLANETS)

    for planet in PLANETS:
        assert set(result[planet]) == {
            "natural", "temporary", "compound"
        }
        for category in ("natural", "temporary", "compound"):
            assert len(result[planet][category]) == 6


def test_complete_chart_rejects_missing_planet():
    signs = {planet: 0 for planet in PLANETS}
    del signs["Saturn"]

    with pytest.raises(ValueError, match="exactly seven"):
        resolve_bphs_relationships(signs)


@pytest.mark.parametrize("bad_sign", [-1, 12, 1.5, True, "3"])
def test_invalid_sign_is_rejected(bad_sign):
    with pytest.raises(ValueError):
        temporary_relationship(0, bad_sign)


def test_self_relationship_is_rejected():
    with pytest.raises(ValueError):
        natural_relationship("Sun", "Sun")
