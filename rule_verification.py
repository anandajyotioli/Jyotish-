"""Fail-closed evaluator for explicitly structured classical-rule predicates."""

from classical_rule_registry import (
    RULE_STATUSES,
    get_rule,
    validate_rule,
)

OPERATORS = {
    "eq", "ne", "in", "not_in",
    "gt", "gte", "lt", "lte",
    "truthy", "falsy",
}


def _result(status, limitations=None, missing=None, rule_id=None):
    applied = status == "applied"
    return {
        "rule_id": rule_id,
        "status": status,
        "applicable": applied,
        "applied": applied,
        "missing_evidence": list(missing or []),
        "limitations": list(limitations or []),
    }


def _read_fact(predicate, evidence):
    fact = predicate.get("fact")
    if not isinstance(fact, str) or not fact:
        return False, None, "predicate has no valid fact reference"

    entry = evidence.get(fact)
    if not isinstance(entry, dict):
        return False, None, f"evidence unavailable: {fact}"

    if entry.get("available") is not True or "value" not in entry:
        return False, None, f"evidence unavailable: {fact}"

    value = entry["value"]
    path = predicate.get("path", [])

    if isinstance(path, str):
        path = [part for part in path.split(".") if part]

    if not isinstance(path, list):
        return False, None, f"invalid fact path: {fact}"

    if any(
        not isinstance(part, (str, int)) or isinstance(part, bool)
        for part in path
    ):
        return False, None, f"invalid fact path component: {fact}"

    for part in path:
        if isinstance(value, dict) and part in value:
            value = value[part]
        elif isinstance(value, (list, tuple)) and isinstance(part, int):
            try:
                value = value[part]
            except IndexError:
                return False, None, f"fact path unavailable: {fact}"
        else:
            return False, None, f"fact path unavailable: {fact}"

    return True, value, None


def _evaluate_predicate(predicate, evidence):
    if not isinstance(predicate, dict):
        return None, "condition evaluator requires a structured predicate"

    operator = predicate.get("operator")
    if not isinstance(operator, str) or operator not in OPERATORS:
        return None, f"unsupported evaluator operator: {operator!r}"

    if operator not in ("truthy", "falsy") and "value" not in predicate:
        return None, "predicate is missing its comparison value"

    available, actual, error = _read_fact(predicate, evidence)
    if not available:
        return None, error

    expected = predicate.get("value")

    try:
        if operator == "eq":
            matched = actual == expected
        elif operator == "ne":
            matched = actual != expected
        elif operator == "in":
            matched = actual in expected
        elif operator == "not_in":
            matched = actual not in expected
        elif operator == "gt":
            matched = actual > expected
        elif operator == "gte":
            matched = actual >= expected
        elif operator == "lt":
            matched = actual < expected
        elif operator == "lte":
            matched = actual <= expected
        elif operator == "truthy":
            matched = bool(actual)
        else:
            matched = not bool(actual)
    except (TypeError, ValueError):
        return None, "predicate comparison could not be evaluated"

    return matched, None


def _evaluate_group(items, evidence, group_name, allow_empty=False, match_any=False):
    """Evaluate AND conditions or OR blockers; unknown evidence fails closed."""
    if not isinstance(items, list):
        return None, f"{group_name} must be a list"
    if not items:
        if allow_empty:
            return False, []
        return None, f"{group_name} has no verifiable structured predicates"

    outcomes = []
    limitations = []

    for item in items:
        matched, error = _evaluate_predicate(item, evidence)
        if error:
            limitations.append(error)
        else:
            outcomes.append(matched)

    if match_any:
        if True in outcomes:
            return True, limitations
        if limitations or len(outcomes) != len(items):
            return None, limitations or [
                f"{group_name} could not be fully evaluated"
            ]
        return False, []

    if False in outcomes:
        return False, limitations

    if limitations or len(outcomes) != len(items):
        return None, limitations or [
            f"{group_name} could not be fully evaluated"
        ]

    return True, []


def verify_rule(rule_id, evidence):
    """Evaluate an approved rule; uncertainty always prevents application."""
    def result(status, limitations=None, missing=None):
        return _result(status, limitations, missing, rule_id=rule_id)

    rule = get_rule(rule_id)

    if rule is None:
        return result(
            "insufficient_evidence",
            ["unknown rule; no classical rule is registered"],
        )

    valid, errors = validate_rule(rule)
    if not valid:
        return result("insufficient_evidence", errors)

    if rule["verification_status"] != "approved":
        return result(
            "insufficient_evidence",
            ["rule has not passed all classical verification stages"],
        )

    if not isinstance(evidence, dict):
        return result("insufficient_evidence", ["evidence must be a dictionary"])

    missing = []
    for fact in rule["required_chart_facts"]:
        entry = evidence.get(fact)
        if not isinstance(entry, dict) or entry.get("available") is not True or "value" not in entry:
            missing.append(fact)

    if missing:
        return result(
            "insufficient_evidence",
            ["required chart evidence is unavailable"],
            missing,
        )

    required, required_errors = _evaluate_group(
        rule["required_conditions"], evidence, "required_conditions"
    )

    if required is False:
        return result("not_applicable", required_errors)

    if required is None:
        return result(
            "insufficient_evidence",
            ["required conditions could not be verified", *required_errors],
        )

    for group_name in ("exceptions", "cancellations"):
        group = rule[group_name]
        outcome, errors = _evaluate_group(
            group, evidence, group_name,
            allow_empty=True, match_any=True
        )

        if outcome is True:
            return result(
                "not_applicable",
                [f"rule blocked by verified {group_name}"],
            )

        if outcome is None:
            return result(
                "insufficient_evidence",
                [f"{group_name} could not be verified", *errors],
            )

    return result("applied", ["all registered predicates passed"])


def validate_rule_status(status):
    """Preserve the public rule-status validation helper."""
    return status in RULE_STATUSES
