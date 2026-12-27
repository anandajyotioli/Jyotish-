import pytest

from aspect_interpretation import build_aspect_analysis


def test_d1_aspects_return_only_calculated_facts():
    positions = {
        "Sun": {"sign": "मेष", "sign_index": 0, "house": 1},
        "Mars": {"sign": "वृष", "sign_index": 1, "house": 2},
        "Rahu": {"sign": "मिथुन", "sign_index": 2, "house": 3},
        "Ketu": {"sign": "धनु", "sign_index": 8, "house": 9},
    }

    result = build_aspect_analysis(positions, 0)

    assert set(result["items"]) == {"Sun", "Mars"}
    assert result["items"]["Sun"][0]["target_sign"] == "तुला"
    assert result["items"]["Sun"][0]["target_house"] == 7
    assert [x["aspect"] for x in result["items"]["Mars"]] == [4, 7, 8]

    for entries in result["items"].values():
        for item in entries:
            assert "interpretation" not in item
            assert "conditional_reading" not in item
            assert "target_sign_index" in item
            assert "target_house" in item


def test_aspect_analysis_discloses_limits():
    result = build_aspect_analysis(
        {"Sun": {"sign_index": 0, "sign": "मेष"}},
        0,
    )

    notes = " ".join(result["notes"])
    assert "फलादेश" in notes
    assert "राहु–केतु" in notes


@pytest.mark.parametrize("positions", [None, [], "invalid"])
def test_invalid_positions_raise(positions):
    with pytest.raises(ValueError):
        build_aspect_analysis(positions, 0)


@pytest.mark.parametrize("ascendant", [-1, 12, None, True])
def test_invalid_ascendant_raises(ascendant):
    with pytest.raises(ValueError):
        build_aspect_analysis({}, ascendant)


@pytest.mark.parametrize("sign_index", [True, 1.0, "1", -1, 12])
def test_non_integer_or_out_of_range_planet_sign_is_skipped(sign_index):
    result = build_aspect_analysis(
        {"Mars": {"sign_index": sign_index}},
        0,
    )
    assert result["items"] == {}


@pytest.mark.parametrize("ascendant", [1.0, "1"])
def test_non_integer_ascendant_is_rejected(ascendant):
    with pytest.raises(ValueError):
        build_aspect_analysis({}, ascendant)


def test_source_house_is_derived_from_sign_and_ascendant():
    positions = {
        "Mars": {
            "sign_index": 2,
            "sign": "गलत पुरानो राशि",
            "house": 12,
            "degree_in_sign": 4.5,
        }
    }
    result = build_aspect_analysis(positions, 0)
    first = result["items"]["Mars"][0]
    assert first["source_sign"] == "मिथुन"
    assert first["source_house"] == 3
    assert first["target_house"] == 6
