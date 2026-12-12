# Your First CIM Agent

SKILL and MCP service for [Your First CIM](https://github.com/cmchiu-grover/your-first-cim) —
a lightweight CIM (Computer Integrated Manufacturing) app for entry-level
Industrial Engineering engineers to practice, manage, and monitor production data.

This repo lets an AI agent answer production questions in natural language
instead of clicking through the dashboard: equipment status, standard times,
daily production records, and OEE summaries — including cross-comparisons
across dates or equipment.

## Architecture: the agentic workflow

This repo is a public demonstration of the agentic workflow pattern I use
at work: a project agent, guided by a domain SKILL, connects over
**streamable HTTP** to a **FastMCP** server whose read-only tools run the
SQL queries, and the agent turns the results into answers and
cross-comparisons. The internal version runs on proprietary systems and
cannot be published, so the same architecture is reproduced here on
Your First CIM — same pattern, public demo data, no internal code, data,
or system names.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"fontFamily": "Segoe UI, Noto Sans TC, sans-serif", "fontSize": "17px", "primaryTextColor": "#17233b", "lineColor": "#64748b"}, "flowchart": {"curve": "basis", "nodeSpacing": 45, "rankSpacing": 70, "padding": 18}}}%%
flowchart LR
    subgraph Z1["① AGENT + SKILL"]
        direction TB
        U["👤 User<br/><small>natural-language question</small>"]
        A["🤖 Project Agent<br/><small>chat interface</small>"]
        SK["📘 SKILL.md<br/><small>tool selection · answer rules</small>"]
        R["📊 Answer / Report<br/><small>values · delta · query scope</small>"]
        U -->|"1 · ask"| A
        SK -.->|"guides"| A
        A -->|"6 · cross-compare"| R
    end

    subgraph Z2["② MCP SERVER — this repo"]
        direction TB
        S["⚡ FastMCP Server<br/><small>streamable HTTP · /mcp</small>"]
        T["🧰 Read-only Tools<br/><small>query_production · get_equipment_status<br/>get_standard_times · get_oee_summary · compare_oee</small>"]
        Q["🗄️ SQL Query Layer<br/><small>mcp_server/db.py</small>"]
        S --> T --> Q
    end

    subgraph Z3["③ YOUR FIRST CIM"]
        direction TB
        APP["🏭 CIM Web App<br/><small>FastAPI · dashboard · Gantt</small>"]
        DB[("🐬 MySQL<br/><small>prod_info · eqp_status<br/>standard_times · final_oee</small>")]
        APP -->|"reads / writes"| DB
    end

    A ==>|"2 · tool call via MCP client"| S
    Q ==>|"3 · read-only SQL"| DB
    DB -.->|"4 · rows"| Q
    T -.->|"5 · tool result"| A

    classDef agent fill:#dbeafe,stroke:#2563eb,stroke-width:2px,color:#17233b
    classDef skill fill:#ede9fe,stroke:#7c3aed,stroke-width:2px,color:#17233b
    classDef mcp fill:#ccfbf1,stroke:#0f766e,stroke-width:2px,color:#17233b
    classDef cim fill:#ffedd5,stroke:#ea580c,stroke-width:2px,color:#17233b
    classDef db fill:#fef3c7,stroke:#d97706,stroke-width:2px,color:#17233b
    class U,A,R agent
    class SK skill
    class S,T,Q mcp
    class APP cim
    class DB db
    style Z1 fill:#eff6ff,stroke:#2563eb,stroke-width:2px,color:#1d4ed8
    style Z2 fill:#f0fdfa,stroke:#0f766e,stroke-width:2px,color:#0f766e
    style Z3 fill:#fff7ed,stroke:#ea580c,stroke-width:2px,color:#c2410c
```

How a request flows through it:

1. The user asks a production question in the agent's chat interface.
2. The SKILL tells the agent which tool fits the question and how to
   answer (state the date range and filters, never guess numbers,
   report both values and the delta for comparisons).
3. The agent calls the tool through its MCP client; the FastMCP server
   receives it over streamable HTTP.
4. The tool runs a read-only SQL query against the manufacturing
   database and returns rows — the agent never touches the database
   directly.
5. The agent cross-compares the results when asked and answers in
   natural language, in a form that can go straight into a report.

The mapping between the internal pattern and this demo:

| Internal pattern (not public) | This repo (Your First CIM) |
|---|---|
| Internal agent platform with a chat interface | Any MCP-capable agent / chat client |
| Domain SKILL written for the platform agent | `skills/your-first-cim/SKILL.md` |
| FastMCP server, streamable HTTP transport | `mcp_server/server.py`, same transport |
| Read-only SQL query tools over manufacturing data | 5 tools over the Your First CIM MySQL tables |
| Cross-comparison analysis for project reports | `compare_oee` across date ranges / equipment |
| Proprietary data sources | Simulated production data in Your First CIM |


## Layout

```
skills/your-first-cim/SKILL.md   # agent skill: when/how to use the tools
mcp_server/server.py             # MCP server exposing read-only query tools
mcp_server/db.py                 # MySQL access layer (env-configured)
tests/test_tools.py              # tool SQL executed on a schema mirror
.env.example                     # copy to .env and fill in
```

## MCP tools (read-only)

| Tool | What it answers |
|---|---|
| `query_production` | Work orders filtered by creation date, product code/name, or order status (`work_orders` + `prod_info`) |
| `get_equipment_status` | Latest status event of each equipment, with station/module (`eqp_status` + `eqp_info` + `station_info` + `status_types`) |
| `get_standard_times` | Standard operation time per product, equipment type, and station (`standard_times` + `prod_info` + `eqp_types` + `station_info`) |
| `get_oee_summary` | Daily OEE rows for a date range, optionally one equipment (`final_oee`) |
| `compare_oee` | Cross-compare average OEE between two date ranges, optionally one equipment, with row counts |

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

Tool SQL is aligned to the actual Your First CIM schema
(`backend/app/db/tables.py` in
[your-first-cim](https://github.com/cmchiu-grover/your-first-cim)).
The tests execute every tool's SQL against a SQLite mirror of that
schema, so an invented or renamed column fails in tests instead of
against a live MySQL. Point `CIM_DB_*` at a running Your First CIM
MySQL to query real data.
