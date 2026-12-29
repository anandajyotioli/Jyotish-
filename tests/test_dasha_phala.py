"""Evidence-only Dasha phala regression tests."""

from dasha_phal import get_dasha_phala


def sample_positions():
    return {
        "Sun": {
            "house": 1,
            "sign_index": 0,
            "longitude": 10.5,
            "dignity": "exalted",
            "retrograde": False,
            "combust": False,
        },
        "Moon": {
            "house": 2,
            "sign_index": 1,
            "longitude": 42.25,
            "dignity": "own",
            "retrograde": True,
            "combust": False,
        },
        "Mars": {
            "house": 7,
            "sign_index": 6,
            "longitude": 190.0,
            "dignity": "debilitated",
            "retrograde": False,
            "combust": True,
        },
    }


def test_all_three_period_lords_return_chart_facts():
    result = get_dasha_phala(
        sample_positions(),
        "Sun",
        antardasha_lord="Moon",
        pratyantardasha_lord="Mars",
    )

    assert result["success"] is True
    assert [item["key"] for item in result["period_planets"]] == [
        "Sun", "Moon", "Mars"
    ]
    assert [item["house"] for item in result["period_planets"]] == [1, 2, 7]
    assert result["interpretation_status"] == "verification_pending"


def test_unverified_favorable_and_challenge_predictions_are_empty():
    result = get_dasha_phala(sample_positions(), "Sun")

    assert result["success"] is True
    assert result["favorable"] == []
    assert result["challenges"] == []
    assert result["remedy"] == {}
    assert result["interpretation_message"]


def test_missing_subperiod_planet_is_reported_without_failing():
    result = get_dasha_phala(
        sample_positions(),
        "Sun",
        antardasha_lord="Jupiter",
    )

    assert result["success"] is True
    antara = result["period_planets"][1]
    assert antara["key"] == "Jupiter"
    assert antara["available"] is False
    assert antara["message"]


def test_all_four_languages_return_same_evidence_structure():
    for language in ("ne", "hi", "en", "sa"):
        result = get_dasha_phala(
            sample_positions(), "Sun", "Moon", "Mars", language
        )
        assert result["success"] is True
        assert len(result["period_planets"]) == 3
        assert result["favorable"] == []
        assert result["challenges"] == []


def test_invalid_period_lord_is_rejected():
    result = get_dasha_phala(sample_positions(), "Sun", "Pluto")
    assert result["success"] is False
