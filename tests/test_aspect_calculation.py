from astrology.aspect_calculation import (
    ASPECT_RULES,
    calculate_parashari_aspects,
)


def test_all_twelve_source_signs_calculate_valid_targets():
    for source_sign in range(12):
        positions = {
            planet: {"sign_index": source_sign}
            for planet in ASPECT_RULES
        }
        result = calculate_parashari_aspects(positions, 0)

        assert result["calculation_status"] == "calculated"
        assert len(result["items"]) == sum(
            len(rules) for rules in ASPECT_RULES.values()
        )
        for item in result["items"]:
            assert 0 <= item["target_sign_index"] <= 11
            assert 1 <= item["target_house"] <= 12
            assert item["target_sign_index"] == (
                item["source_sign_index"] + item["aspect_number"] - 1
            ) % 12


def test_expected_planetary_aspect_positions():
    positions = {
        planet: {"sign_index": 0}
        for planet in ASPECT_RULES
    }
    result = calculate_parashari_aspects(positions, 0)

    by_planet = {}
    for item in result["items"]:
        by_planet.setdefault(item["source_planet"], []).append(
            item["aspect_number"]
        )

    for planet, expected in ASPECT_RULES.items():
        assert by_planet[planet] == expected


def test_invalid_signs_are_skipped():
    result = calculate_parashari_aspects({
        "Mars": {"sign_index": 12},
        "Jupiter": {"sign_index": 4},
    }, 0)

    assert {item["source_planet"] for item in result["items"]} == {
        "Jupiter"
    }



def test_nodes_are_excluded_from_verified_bphs_aspects():
    result = calculate_parashari_aspects({
        "Sun": {"sign_index": 0},
        "Rahu": {"sign_index": 4},
        "Ketu": {"sign_index": 8},
    }, 0)

    assert result["excluded_node_planets"] == ["Rahu", "Ketu"]
    assert result["node_aspect_status"] == (
        "excluded_insufficient_verified_bphs_basis"
    )
    assert {
        item["source_planet"] for item in result["items"]
    } == {"Sun"}
