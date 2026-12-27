import pytest

import classical_rule_registry as registry
from rule_verification import verify_rule


@pytest.fixture(autouse=True)
def empty_registry(monkeypatch):
    monkeypatch.setattr(registry, "CLASSICAL_RULES", {})


def make_rule(rule_id="test_rule", status="draft"):
    return {
        "rule_id": rule_id,
        "life_area": "marriage",
        "classical_source": "Test source",
        "chapter": 1,
        "verse": "1.1",
        "original_text": "Verified source text",
        "translation": "Verified translation",
        "rule_statement": "Test rule statement",
        "required_conditions": ["condition_1"],
        "exceptions": ["exception_1"],
        "cancellations": ["cancellation_1"],
        "required_chart_facts": ["d1_planet"],
        "verification_status": status,
        "verification_checks": {
            check: True for check in registry.REQUIRED_CHECKS
        } if status == "approved" else {},
        "source_reference": {"edition": "test"},
    }


def test_registry_starts_empty():
    assert registry.CLASSICAL_RULES == {}
    assert registry.list_rules() == []


def test_unknown_rule_fails_closed():
    result = verify_rule("unknown_rule", {})

    assert result["status"] == "insufficient_evidence"
    assert result["applicable"] is False
    assert result["applied"] is False


def test_invalid_rule_is_rejected():
    rule = make_rule()
    del rule["original_text"]

    valid, errors = registry.validate_rule(rule)

    assert valid is False
    assert "missing field: original_text" in errors


def test_approved_rule_requires_all_verification_checks():
    rule = make_rule(status="approved")
    rule["verification_checks"]["exceptions_verified"] = False

    valid, errors = registry.validate_rule(rule)

    assert valid is False
    assert any("exceptions_verified" in error for error in errors)


def test_duplicate_rule_id_is_rejected():
    registry.register_rule(make_rule())

    with pytest.raises(ValueError, match="duplicate rule_id"):
        registry.register_rule(make_rule())


def test_registered_rule_is_defensively_copied():
    original = make_rule()
    stored = registry.register_rule(original)

    original["required_conditions"].append("external_change")
    stored["source_reference"]["edition"] = "modified"

    saved = registry.get_rule("test_rule")

    assert saved["required_conditions"] == ["condition_1"]
    assert saved["source_reference"]["edition"] == "test"


def test_list_rules_filters_by_life_area():
    registry.register_rule(make_rule("marriage_rule"))
    career_rule = make_rule("career_rule")
    career_rule["life_area"] = "career"
    registry.register_rule(career_rule)

    assert len(registry.list_rules()) == 2
    assert [
        rule["rule_id"]
        for rule in registry.list_rules(life_area="marriage")
    ] == ["marriage_rule"]


def test_approved_rule_is_not_applied_without_condition_evaluator():
    rule = make_rule(status="approved")
    registry.register_rule(rule)

    result = verify_rule(
        "test_rule",
        {
            "d1_planet": {
                "available": True,
                "value": {"sign": "Aries"},
            }
        },
    )

    assert result["status"] == "insufficient_evidence"
    assert result["applicable"] is False
    assert result["applied"] is False
    assert result["missing_evidence"] == []
    assert any(
        "evaluator" in limitation
        for limitation in result["limitations"]
    )
