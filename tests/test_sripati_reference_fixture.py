import json
from pathlib import Path


def test_sripati_sample_contains_42_grouped_shadbala_values():
    path = Path(__file__).parent / "fixtures" / "sripati_1937_baladhyaya_reference.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    assert len(data["planets"]) == 7
    assert len(data["planet_order"]) == 7
    for planet in data["planet_order"]:
        assert len(data["planets"][planet]["components_6"]) == 6


def test_sripati_sample_transcribed_totals_reconcile_with_printed_table():
    path = Path(__file__).parent / "fixtures" / "sripati_1937_baladhyaya_reference.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    for planet in data["planet_order"]:
        record = data["planets"][planet]
        # Source values are printed to 3 decimals; allow a 0.001 rounding residual.
        assert abs(record["derived_component_sum"] - record["printed_final_shadbala"]) <= 0.0011
        assert abs(record["source_rows"]["printed_pre_drik_total"] + record["source_rows"]["subha_drishti_quarter"] - record["source_rows"]["papa_drishti_quarter"] - record["printed_final_shadbala"]) <= 0.0011
