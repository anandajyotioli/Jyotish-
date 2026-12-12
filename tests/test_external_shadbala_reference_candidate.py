import json
from pathlib import Path


def test_external_candidate_has_42_component_values():
    path = Path(__file__).parent / "fixtures" / "acharane_1985_reference_candidate.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    assert len(data["planets"]) == 7
    assert all(len(data["planets"][p]["components_6_virupas"]) == 6 for p in data["planet_order"])


def test_external_candidate_keeps_source_reconciliation_differences_visible():
    path = Path(__file__).parent / "fixtures" / "acharane_1985_reference_candidate.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    # This is a data-integrity check, not a pass/fail engine accuracy assertion.
    assert data["planets"]["Jupiter"]["component_sum_minus_published_total_virupas"] == 0.2
    assert "not_yet_accepted_as_independent_reference" in data["status"]
