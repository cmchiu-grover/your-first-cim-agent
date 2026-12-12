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
