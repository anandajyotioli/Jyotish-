"""Fail-closed verification gate for classical Jyotisha rules.

This module does not interpret chart facts or invent astrological rules.
It only checks whether a registered rule has passed its verification gates
and whether its declared evidence references are available.
"""

from classical_rule_registry import (
    REQUIRED_CHECKS,
    RULE_STATUSES,
    get_rule,
    validate_rule,
)


def _evidence_available(fact_reference, evidence):
    """Check an explicitly named evidence item."""
    if not isinstance(fact_reference, str) or not fact_reference:
        return False

    if not isinstance(evidence, dict):
        return False

    item = evidence.get(fact_reference)
    if not isinstance(item, dict):
        return False

    return item.get("available") is True and "value" in item


def verify_rule(rule_id, evidence):
    """Verify rule readiness and evidence availability.

    This first version deliberately does not evaluate astrological
    conditions, exceptions, or cancellations. Those require individually
    verified rule semantics before they can be implemented safely.
    """
    rule = get_rule(rule_id)

    if rule is None:
        return {
            "rule_id": rule_id,
            "status": "insufficient_evidence",
            "applicable": False,
            "applied": False,
            "missing_evidence": [],
            "limitations": ["Registry मा नियम उपलब्ध छैन।"],
        }

    valid, errors = validate_rule(rule)
    if not valid:
        return {
            "rule_id": rule_id,
            "status": "insufficient_evidence",
            "applicable": False,
            "applied": False,
            "missing_evidence": [],
            "limitations": errors,
        }

    checks = rule.get("verification_checks", {})
    unverified_checks = [
        name for name in REQUIRED_CHECKS
        if checks.get(name) is not True
    ]

    if (
        rule.get("verification_status") != "approved"
        or unverified_checks
    ):
        return {
            "rule_id": rule_id,
            "status": "insufficient_evidence",
            "applicable": False,
            "applied": False,
            "missing_evidence": [],
            "limitations": [
                "शास्त्रीय नियमको पूर्ण प्रमाणीकरण भएको छैन।",
                *[
                    f"अप्रमाणित चरण: {name}"
                    for name in unverified_checks
                ],
            ],
        }

    required_facts = rule.get("required_chart_facts", [])
    missing = [
        fact for fact in required_facts
        if not _evidence_available(fact, evidence)
    ]

    if missing:
        return {
            "rule_id": rule_id,
            "status": "insufficient_evidence",
            "applicable": False,
            "applied": False,
            "missing_evidence": missing,
            "limitations": [
                "नियमका आवश्यक कुण्डली तथ्य उपलब्ध छैनन्।",
            ],
        }

    return {
        "rule_id": rule_id,
        "status": "insufficient_evidence",
        "applicable": False,
        "applied": False,
        "missing_evidence": [],
        "limitations": [
            "स्रोत र प्रमाण उपलब्ध छन्, तर नियमका सर्त, अपवाद "
            "र रद्द हुने अवस्था जाँच्ने evaluator अझै लागू गरिएको छैन।",
            "त्यसैले यस चरणमा नियम लागू गरिएको छैन।",
        ],
    }


def validate_rule_status(status):
    return status in RULE_STATUSES
