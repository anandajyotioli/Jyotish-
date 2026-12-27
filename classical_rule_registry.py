"""Fail-closed registry for source-verified classical Jyotisha rules.

No predictive rules are registered by default.
A rule must pass every verification gate before it can be applied.
"""

from copy import deepcopy

VERIFICATION_STAGES = (
    "draft",
    "source_located",
    "text_verified",
    "conditions_verified",
    "exceptions_verified",
    "applicability_verified",
    "approved",
)

REQUIRED_CHECKS = (
    "source_text_verified",
    "translation_verified",
    "conditions_verified",
    "exceptions_verified",
    "cancellations_verified",
    "applicability_verified",
)

RULE_STATUSES = (
    "applied",
    "insufficient_evidence",
    "not_applicable",
    "conflicting_evidence",
)


# Intentionally empty. Add a rule only after source-level verification.
CLASSICAL_RULES = {}


def validate_rule(rule):
    """Validate rule metadata without claiming its classical correctness."""
    if not isinstance(rule, dict):
        return False, ["rule must be a dictionary"]

    required_fields = (
        "rule_id",
        "life_area",
        "classical_source",
        "chapter",
        "verse",
        "original_text",
        "translation",
        "rule_statement",
        "required_conditions",
        "exceptions",
        "cancellations",
        "required_chart_facts",
        "verification_status",
        "verification_checks",
        "source_reference",
    )

    errors = [
        f"missing field: {field}"
        for field in required_fields
        if field not in rule
    ]

    if errors:
        return False, errors

    if rule["verification_status"] not in VERIFICATION_STAGES:
        errors.append("invalid verification_status")

    for field in (
        "rule_id",
        "life_area",
        "classical_source",
        "original_text",
        "translation",
        "rule_statement",
    ):
        if not isinstance(rule[field], str) or not rule[field].strip():
            errors.append(f"{field} must be a non-empty string")

    for field in (
        "required_conditions",
        "exceptions",
        "cancellations",
        "required_chart_facts",
    ):
        if not isinstance(rule[field], list):
            errors.append(f"{field} must be a list")

    if not isinstance(rule["chapter"], (str, int)):
        errors.append("chapter must be a string or integer")

    if not isinstance(rule["verse"], (str, int, list)):
        errors.append("verse must be a string, integer, or list")

    if not isinstance(rule["source_reference"], dict):
        errors.append("source_reference must be a dictionary")

    checks = rule["verification_checks"]
    if not isinstance(checks, dict):
        errors.append("verification_checks must be a dictionary")
    else:
        for check in REQUIRED_CHECKS:
            if checks.get(check) is not True:
                if rule["verification_status"] == "approved":
                    errors.append(
                        f"approved rule missing verification: {check}"
                    )

    if rule["verification_status"] == "approved":
        if not rule["required_conditions"]:
            errors.append("approved rule requires explicit conditions")
        if not rule["required_chart_facts"]:
            errors.append("approved rule requires chart evidence")

    return not errors, errors


def register_rule(rule):
    """Register only structurally valid, uniquely identified rules."""
    valid, errors = validate_rule(rule)
    if not valid:
        raise ValueError("; ".join(errors))

    rule_id = rule["rule_id"]
    if rule_id in CLASSICAL_RULES:
        raise ValueError(f"duplicate rule_id: {rule_id}")

    CLASSICAL_RULES[rule_id] = deepcopy(rule)
    return deepcopy(CLASSICAL_RULES[rule_id])


def get_rule(rule_id):
    """Return a defensive copy of a registered rule."""
    rule = CLASSICAL_RULES.get(rule_id)
    return deepcopy(rule) if rule is not None else None


def list_rules(life_area=None):
    """List registered rules, optionally filtered by life area."""
    rules = CLASSICAL_RULES.values()

    if life_area is not None:
        rules = (
            rule for rule in rules
            if rule["life_area"] == life_area
        )

    return [deepcopy(rule) for rule in rules]
