# Your First CIM Agent

SKILL and MCP service for [Your First CIM](https://github.com/cmchiu-grover/your-first-cim) —
a lightweight CIM (Computer Integrated Manufacturing) app for entry-level
Industrial Engineering engineers to practice, manage, and monitor production data.

This repo lets an AI agent answer production questions in natural language
instead of clicking through the dashboard: equipment status, standard times,
daily production records, and OEE summaries — including cross-comparisons
across dates or equipment.

## Layout

```
skills/your-first-cim/SKILL.md   # agent skill: when/how to use the tools
mcp_server/server.py             # MCP server exposing read-only query tools
mcp_server/db.py                 # MySQL access layer (env-configured)
tests/test_tools.py              # unit tests with a fake DB layer
.env.example                     # copy to .env and fill in
```

## MCP tools (read-only)

| Tool | What it answers |
|---|---|
| `query_production` | Production records filtered by date, equipment, or status (`prod_info`) |
| `get_equipment_status` | Current status of each equipment (`eqp_status`) |
| `get_standard_times` | Standard operation time per product (`standard_times`) |
| `get_oee_summary` | Aggregated OEE for a date range (`final_oee`) |
| `compare_oee` | Cross-compare OEE between two date ranges or equipment sets |

Writes are intentionally out of scope for now: maintaining standard times or
equipment status stays in the web UI until there is an approval flow.

## Run

The MCP server uses the **streamable HTTP** transport, so an agent connects
to it over HTTP instead of spawning it as a subprocess:

```bash
pip install -r requirements.txt
cp .env.example .env   # set CIM_DB_* to your Your First CIM MySQL
python -m mcp_server.server
# MCP endpoint: http://127.0.0.1:8000/mcp  (MCP_HOST / MCP_PORT in .env)
```

Point the agent's MCP client at that endpoint, for example:

```json
{
  "mcpServers": {
    "your-first-cim": { "url": "http://127.0.0.1:8000/mcp" }
  }
}
```

Then load `skills/your-first-cim/SKILL.md` into the agent so it knows when
to call each tool.

## Status

Scaffold: tool signatures, SQL, and skill instructions are in place;
verify column names against your live schema before first use.
