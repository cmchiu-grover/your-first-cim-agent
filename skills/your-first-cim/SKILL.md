---
name: your-first-cim
description: Answer production questions about the Your First CIM app — equipment status, standard times, daily production records, and OEE — via its MCP tools. Use when the user asks about equipment, production output, standard times, or OEE in this CIM system.
---

# Your First CIM

Use the MCP tools from this repo; do not guess production numbers.

## Tool selection

- "Which equipment is down / running?" → `get_equipment_status`
- "What did we produce on <date>?" → `query_production` with that date
- "Standard time for <product>?" → `get_standard_times`
- "OEE this week?" → `get_oee_summary` with the date range
- "Compare OEE before/after, or line A vs B" → `compare_oee`, then state
  both values and the delta; never report only the delta.

## Rules

- Always state the date range and filters you queried.
- If a query returns no rows, say so plainly; do not fill in estimates.
- These tools are read-only. If asked to change standard times or equipment
  status, direct the user to the Your First CIM web UI.

## Answer contract (generate -> validate -> repair)

Before replying, structure the answer as data B following
`contracts/answer.schema.json` (contract_version, answer_type, scope,
facts, conclusion, row_count), then call the `validate_answer` MCP
tool with B and the tool rows you used as `source_rows`.

- Present the answer only when validation returns `valid: true`;
  render the reply from B's facts and conclusion.
- On errors, repair B using the structured error list (field, code,
  expected, actual) and re-validate. At most 3 repair rounds; if it
  still fails, say the result could not be validated and show the
  queried scope instead of an unvalidated answer.
- Every numeric fact must come from the tool rows; never add numbers
  that validation would reject as `value_not_in_source`.
- Compare answers must include facts labelled `avg_oee_a`,
  `avg_oee_b`, and `delta`.
- If the query returned no rows, use empty `facts`, `row_count: 0`,
  and state plainly that there is no data for the scope.
- Questions outside equipment status, production, standard times, and
  OEE are out of scope: decline briefly and say what you can answer.
