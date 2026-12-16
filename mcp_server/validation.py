"""Answer-contract validation: the runtime gate for agent replies.

Workflow (generate -> validate -> repair):
  1. Agent fetches data A via the read-only query tools.
  2. Agent processes A into a structured answer B that follows
     contracts/answer.schema.json.
  3. Agent calls the validate_answer MCP tool with B (and A as
     source_rows when available).
  4. Only a valid B may be presented; on errors the agent repairs B
     using the structured error list and re-validates (max 3 rounds,
     see skills/your-first-cim/SKILL.md).

Two layers:
  - format: JSON Schema (contracts/answer.schema.json)
  - semantic: B's numbers must be traceable to A; compare answers must
    carry both values and a consistent delta; empty results must not
    invent facts.

This module is pure and side-effect free so it can be unit-tested and
reused by evals/run_evals.py.
"""
from __future__ import annotations

import json
from pathlib import Path

from jsonschema import Draft202012Validator

_SCHEMA_PATH = Path(__file__).resolve().parent.parent / "contracts" / "answer.schema.json"
_VALIDATOR = Draft202012Validator(json.loads(_SCHEMA_PATH.read_text(encoding="utf-8")))

COMPARE_LABELS = ("avg_oee_a", "avg_oee_b", "delta")
TOLERANCE = 0.01


def _error(field: str, code: str, expected, actual) -> dict:
    return {"field": field, "code": code, "expected": expected, "actual": actual}


def _source_values(source_rows: list[dict]) -> set:
    values = set()
    for row in source_rows:
        for v in row.values():
            if isinstance(v, (int, float)) and not isinstance(v, bool):
                values.add(round(float(v), 4))
            elif isinstance(v, str):
                values.add(v)
    return values


def validate_answer(answer: dict, source_rows: list[dict] | None = None) -> dict:
    """Validate structured answer B, optionally against source data A.

    Returns {"valid": bool, "errors": [{field, code, expected, actual}]}.
    """
    errors: list[dict] = []

    for e in sorted(_VALIDATOR.iter_errors(answer), key=lambda e: list(e.path)):
        field = ".".join(str(p) for p in e.path) or "(root)"
        errors.append(_error(field, "schema", e.validator_value, e.instance
                             if not isinstance(e.instance, (dict, list)) else type(e.instance).__name__))
    if errors:
        return {"valid": False, "errors": errors}

    facts = {f["label"]: f["value"] for f in answer["facts"]}

    if answer["answer_type"] == "oee_compare":
        for label in COMPARE_LABELS:
            if label not in facts:
                errors.append(_error(f"facts.{label}", "missing_compare_fact",
                                     "present", None))
        if all(isinstance(facts.get(k), (int, float)) for k in COMPARE_LABELS):
            expected_delta = round(facts["avg_oee_b"] - facts["avg_oee_a"], 4)
            if abs(facts["delta"] - expected_delta) > TOLERANCE:
                errors.append(_error("facts.delta", "delta_mismatch",
                                     expected_delta, facts["delta"]))

    if answer["row_count"] == 0 and answer["facts"]:
        errors.append(_error("facts", "facts_without_rows",
                             "empty facts when row_count is 0",
                             len(answer["facts"])))

    if source_rows is not None:
        if answer["row_count"] != len(source_rows):
            errors.append(_error("row_count", "row_count_mismatch",
                                 len(source_rows), answer["row_count"]))
        known = _source_values(source_rows)
        for f in answer["facts"]:
            v = f["value"]
            if isinstance(v, (int, float)) and not isinstance(v, bool):
                # delta is derived from A, not present in A; checked above.
                if f["label"] == "delta":
                    continue
                if round(float(v), 4) not in known:
                    errors.append(_error(f"facts.{f['label']}", "value_not_in_source",
                                         "a value present in source_rows", v))

    return {"valid": not errors, "errors": errors}
