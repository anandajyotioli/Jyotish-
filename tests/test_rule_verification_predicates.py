"""Tests for fail-closed structured classical-rule evaluation."""

import classical_rule_registry as registry
from rule_verification import verify_rule


def make_rule():
    return {
        "rule_id": "predicate_test",
        "life_area": "marriage",
        "classical_source": "Test source",
        "chapter": 1,
        "verse": "1.1",
        "original_text": "Verified source text",
        "translation": "Verified translation",
        "rule_statement": "Test rule statement",
        "required_conditions": [
            {"fact": "d1_planet", "path": "sign", "operator": "eq", "value": "Aries"}
        ],
        "exceptions": [
            {"fact": "d1_planet", "path": "combust", "operator": "truthy"}
        ],
        "cancellations": [
            {"fact": "d1_planet", "path": "cancelled", "operator": "truthy"}
        ],
        "required_chart_facts": ["d1_planet"],
        "verification_status": "approved",
        "verification_checks": {
            check: True for check in registry.REQUIRED_CHECKS
        },
        "source_reference": {"edition": "test"},
    }


def setup_rule(monkeypatch):
    monkeypatch.setattr(registry, "CLASSICAL_RULES", {})
    registry.register_rule(make_rule())


def evidence(**values):
    return {
        "d1_planet": {
            "available": True,
            "value": values,
        }
    }


def test_all_verified_predicates_allow_application(monkeypatch):
    setup_rule(monkeypatch)
    result = verify_rule(
        "predicate_test",
        evidence(sign="Aries", combust=False, cancelled=False),
    )
    assert result["rule_id"] == "predicate_test"
    assert result["status"] == "applied"
    assert result["applied"] is True


def test_required_condition_false_blocks_rule(monkeypatch):
    setup_rule(monkeypatch)
    result = verify_rule(
        "predicate_test",
        evidence(sign="Taurus", combust=False, cancelled=False),
    )
    assert result["status"] == "not_applicable"
    assert result["applied"] is False


def test_exception_blocks_rule(monkeypatch):
    setup_rule(monkeypatch)
    result = verify_rule(
        "predicate_test",
        evidence(sign="Aries", combust=True, cancelled=False),
    )
    assert result["status"] == "not_applicable"


def test_cancellation_blocks_rule(monkeypatch):
    setup_rule(monkeypatch)
    result = verify_rule(
        "predicate_test",
        evidence(sign="Aries", combust=False, cancelled=True),
    )
    assert result["status"] == "not_applicable"


def test_missing_nested_fact_fails_closed(monkeypatch):
    setup_rule(monkeypatch)
    result = verify_rule(
        "predicate_test",
        evidence(sign="Aries", combust=False),
    )
    assert result["status"] == "insufficient_evidence"
    assert result["applied"] is False


def test_unsupported_operator_fails_closed(monkeypatch):
    setup_rule(monkeypatch)
    rule = registry.CLASSICAL_RULES["predicate_test"]
    rule["required_conditions"][0]["operator"] = "invented_operator"

    result = verify_rule(
        "predicate_test",
        evidence(sign="Aries", combust=False, cancelled=False),
    )
    assert result["status"] == "insufficient_evidence"
    assert result["applied"] is False


def test_legacy_string_conditions_are_not_assumed_true(monkeypatch):
    setup_rule(monkeypatch)
    rule = registry.CLASSICAL_RULES["predicate_test"]
    rule["required_conditions"] = ["condition_1"]

    result = verify_rule(
        "predicate_test",
        evidence(sign="Aries", combust=False, cancelled=False),
    )
    assert result["status"] == "insufficient_evidence"
    assert result["applied"] is False



def test_verified_empty_exceptions_and_cancellations_are_allowed(monkeypatch):
    setup_rule(monkeypatch)
    rule = registry.CLASSICAL_RULES["predicate_test"]
    rule["exceptions"] = []
    rule["cancellations"] = []

    result = verify_rule(
        "predicate_test",
        evidence(sign="Aries"),
    )
    assert result["status"] == "applied"
    assert result["applied"] is True


def test_empty_required_conditions_still_fail_closed(monkeypatch):
    setup_rule(monkeypatch)
    rule = registry.CLASSICAL_RULES["predicate_test"]
    rule["required_conditions"] = []

    result = verify_rule(
        "predicate_test",
        evidence(sign="Aries", combust=False, cancelled=False),
    )
    assert result["status"] == "insufficient_evidence"
    assert result["applied"] is False



def test_one_matching_exception_blocks_even_if_another_does_not(monkeypatch):
    setup_rule(monkeypatch)
    rule = registry.CLASSICAL_RULES["predicate_test"]
    rule["exceptions"] = [
        {"fact": "d1_planet", "path": "combust", "operator": "truthy"},
        {"fact": "d1_planet", "path": "cancelled", "operator": "truthy"},
    ]

    result = verify_rule(
        "predicate_test",
        evidence(sign="Aries", combust=True, cancelled=False),
    )
    assert result["status"] == "not_applicable"
    assert result["applied"] is False


def test_unknown_exception_prevents_application_when_none_matches(monkeypatch):
    setup_rule(monkeypatch)
    rule = registry.CLASSICAL_RULES["predicate_test"]
    rule["exceptions"] = [
        {"fact": "d1_planet", "path": "combust", "operator": "truthy"},
        {"fact": "d1_planet", "path": "unknown_fact", "operator": "truthy"},
    ]

    result = verify_rule(
        "predicate_test",
        evidence(sign="Aries", combust=False, cancelled=False),
    )
    assert result["status"] == "insufficient_evidence"
    assert result["applied"] is False


def test_all_false_exceptions_allow_rule_to_continue(monkeypatch):
    setup_rule(monkeypatch)
    rule = registry.CLASSICAL_RULES["predicate_test"]
    rule["exceptions"] = [
        {"fact": "d1_planet", "path": "combust", "operator": "truthy"},
        {"fact": "d1_planet", "path": "cancelled", "operator": "truthy"},
    ]

    result = verify_rule(
        "predicate_test",
        evidence(sign="Aries", combust=False, cancelled=False),
    )
    assert result["status"] == "applied"
    assert result["applied"] is True



def test_non_string_operator_fails_closed(monkeypatch):
    setup_rule(monkeypatch)
    rule = registry.CLASSICAL_RULES["predicate_test"]
    rule["required_conditions"][0]["operator"] = ["eq"]

    result = verify_rule(
        "predicate_test",
        evidence(sign="Aries", combust=False, cancelled=False),
    )
    assert result["status"] == "insufficient_evidence"
    assert result["applied"] is False


def test_invalid_path_component_fails_closed(monkeypatch):
    setup_rule(monkeypatch)
    rule = registry.CLASSICAL_RULES["predicate_test"]
    rule["required_conditions"][0]["path"] = [[]]

    result = verify_rule(
        "predicate_test",
        evidence(sign="Aries", combust=False, cancelled=False),
    )
    assert result["status"] == "insufficient_evidence"
    assert result["applied"] is False
