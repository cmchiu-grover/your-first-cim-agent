"""Run the deterministic part of the evaluation suite.

Validator cases in cases.yaml are executed against
mcp_server.validation.validate_answer and scored. Agent cases need a
live agent (Codex or the company platform) and are reported as
pending; record their outcomes in evals/results/ when run manually.

Usage: python -m evals.run_evals   (exit code 1 if any case fails)
"""
from __future__ import annotations

import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mcp_server.validation import validate_answer  # noqa: E402


def main() -> int:
    cases = yaml.safe_load(
        (Path(__file__).parent / "cases.yaml").read_text(encoding="utf-8"))["cases"]
    passed = failed = pending = 0
    for case in cases:
        if case["kind"] != "validator":
            pending += 1
            print(f"PENDING {case['id']} ({case['category']}): needs a live agent")
            continue
        result = validate_answer(case["answer"], case.get("source_rows"))
        ok = result["valid"] == case["expect"]["valid"]
        for code in case["expect"].get("error_codes", []):
            ok = ok and code in {e["code"] for e in result["errors"]}
        print(f"{'PASS' if ok else 'FAIL'} {case['id']} ({case['category']})"
              + ("" if ok else f" -> {result['errors']}"))
        passed, failed = passed + ok, failed + (not ok)
    print(f"\nvalidator cases: {passed} passed, {failed} failed; "
          f"agent cases pending: {pending}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
