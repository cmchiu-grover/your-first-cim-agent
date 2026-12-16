"""Golden cases for the answer-contract validator.

Correct answers must pass; deliberately broken ones (missing fields,
invented numbers, wrong delta, facts without rows) must be rejected
with structured errors the agent can repair from.
"""
from mcp_server.validation import validate_answer

SOURCE = [
    {"eqp_code": "EQP-01", "work_date": "2026-12-12", "oee_rate": 51.66},
    {"eqp_code": "EQP-02", "work_date": "2026-12-12", "oee_rate": 46.53},
]


def answer(**over):
    base = {
        "contract_version": "1.0",
        "answer_type": "oee_summary",
        "scope": {"start_date": "2026-12-12", "end_date": "2026-12-12"},
        "facts": [{"label": "oee_rate", "value": 51.66, "unit": "%",
                   "source": "get_oee_summary"}],
        "conclusion": "EQP-01 OEE on 2026-12-12 was 51.66%.",
        "row_count": 2,
    }
    base.update(over)
    return base


def codes(result):
    return {e["code"] for e in result["errors"]}


def test_valid_answer_passes_with_source():
    assert validate_answer(answer(), SOURCE) == {"valid": True, "errors": []}


def test_missing_field_rejected():
    bad = answer(); del bad["conclusion"]
    assert "schema" in codes(validate_answer(bad, SOURCE))


def test_wrong_contract_version_rejected():
    assert "schema" in codes(validate_answer(answer(contract_version="0.9"), SOURCE))


def test_invented_number_rejected():
    bad = answer(facts=[{"label": "oee_rate", "value": 99.99}])
    assert "value_not_in_source" in codes(validate_answer(bad, SOURCE))


def test_row_count_mismatch_rejected():
    assert "row_count_mismatch" in codes(validate_answer(answer(row_count=5), SOURCE))


def test_facts_without_rows_rejected():
    bad = answer(row_count=0)
    assert "facts_without_rows" in codes(validate_answer(bad, []))


def test_empty_result_answer_passes():
    empty = answer(facts=[], row_count=0,
                   conclusion="No OEE rows for the queried range.")
    assert validate_answer(empty, [])["valid"]


def _compare(delta):
    return answer(
        answer_type="oee_compare", row_count=2,
        facts=[{"label": "avg_oee_a", "value": 46.53},
               {"label": "avg_oee_b", "value": 51.66},
               {"label": "delta", "value": delta}],
        conclusion="Average OEE rose from 46.53 to 51.66 (delta +5.13).")


def test_compare_with_consistent_delta_passes():
    assert validate_answer(_compare(5.13), SOURCE)["valid"]


def test_compare_with_wrong_delta_rejected():
    assert "delta_mismatch" in codes(validate_answer(_compare(9.99), SOURCE))


def test_compare_missing_delta_rejected():
    bad = _compare(5.13); bad["facts"] = bad["facts"][:2]
    assert "missing_compare_fact" in codes(validate_answer(bad, SOURCE))
