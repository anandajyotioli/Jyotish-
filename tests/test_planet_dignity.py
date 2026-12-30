import pytest

from app import planet_dignity


@pytest.mark.parametrize(
    "planet,sign,degree,expected",
    [
        ("Sun", 4, 10, "मूलत्रिकोण"),
        ("Sun", 4, 19.999, "मूलत्रिकोण"),
        ("Sun", 4, 20, "स्वगृही"),

        ("Moon", 1, 2.999, "उच्च"),
        ("Moon", 1, 3, "उच्च"),
        ("Moon", 1, 3.999, "उच्च"),
        ("Moon", 1, 4, "मूलत्रिकोण"),
        ("Moon", 1, 29.999, "मूलत्रिकोण"),

        ("Mars", 0, 0, "मूलत्रिकोण"),
        ("Mars", 0, 11.999, "मूलत्रिकोण"),
        ("Mars", 0, 12, "स्वगृही"),

        ("Mercury", 5, 14.999, "उच्च"),
        ("Mercury", 5, 15, "उच्च"),
        ("Mercury", 5, 15.999, "उच्च"),
        ("Mercury", 5, 16, "मूलत्रिकोण"),
        ("Mercury", 5, 19.999, "मूलत्रिकोण"),
        ("Mercury", 5, 20, "स्वगृही"),

        ("Jupiter", 8, 9.999, "मूलत्रिकोण"),
        ("Jupiter", 8, 10, "स्वगृही"),

        ("Venus", 6, 14.999, "मूलत्रिकोण"),
        ("Venus", 6, 15, "स्वगृही"),

        ("Saturn", 10, 19.999, "मूलत्रिकोण"),
        ("Saturn", 10, 20, "स्वगृही"),

        ("Sun", 0, 10, "उच्च"),
        ("Saturn", 0, 10, "नीच"),
        ("Mars", 3, 10, "नीच"),
    ],
)
def test_planet_dignity_degree_ranges(planet, sign, degree, expected):
    assert planet_dignity(planet, sign, degree) == expected


def test_legacy_two_argument_call_remains_compatible():
    assert planet_dignity("Sun", 0) == "उच्च"
    assert planet_dignity("Moon", 1) == "उच्च"
    assert planet_dignity("Mars", 0) == "स्वगृही"


@pytest.mark.parametrize("bad_degree", [-0.01, 30, float("nan"), float("inf"), "bad"])
def test_invalid_degree_is_rejected(bad_degree):
    with pytest.raises(ValueError):
        planet_dignity("Sun", 4, bad_degree)


def test_nodes_remain_neutral_under_unresolved_node_dignity_rules():
    assert planet_dignity("Rahu", 1, 10) == "तटस्थ"
    assert planet_dignity("Ketu", 7, 10) == "तटस्थ"
