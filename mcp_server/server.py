"""MCP server exposing read-only Your First CIM query tools.

Table and column names follow the actual Your First CIM schema in
``backend/app/db/tables.py`` of cmchiu-grover/your-first-cim
(prod_info, work_orders, eqp_info, eqp_status, status_types,
standard_times, eqp_types, station_info, final_oee).
"""
import os

from mcp.server.fastmcp import FastMCP

from . import db
from .validation import validate_answer as _validate_answer

mcp = FastMCP(
    "your-first-cim",
    host=os.environ.get("MCP_HOST", "127.0.0.1"),
    port=int(os.environ.get("MCP_PORT", "8000")),
)


@mcp.tool()
def query_production(date: str | None = None, product: str | None = None,
                     status: str | None = None) -> list[dict]:
    """Work orders, optionally filtered by creation date (YYYY-MM-DD),
    product code/name, or order status."""
    sql = (
        "SELECT wo.id, p.prod_code, p.prod_name, wo.qty, wo.order_status, "
        "wo.due_date, wo.creation_time "
        "FROM work_orders wo JOIN prod_info p ON p.id = wo.prod_id WHERE 1=1"
    )
    params: list = []
    if date:
        sql += " AND DATE(wo.creation_time) = %s"
        params.append(date)
    if product:
        sql += " AND (p.prod_code = %s OR p.prod_name = %s)"
        params.extend([product, product])
    if status:
        sql += " AND wo.order_status = %s"
        params.append(status)
    return db.fetch_all(sql + " ORDER BY wo.creation_time DESC LIMIT 200",
                        tuple(params))


@mcp.tool()
def get_equipment_status() -> list[dict]:
    """Latest status event for each equipment."""
    return db.fetch_all(
        "SELECT e.eqp_code, s.station_name, s.module_name, "
        "st.status_name, es.work_date, es.start_time, es.end_time, es.hours "
        "FROM eqp_status es "
        "JOIN eqp_info e ON e.id = es.eqp_id "
        "JOIN station_info s ON s.id = e.station_id "
        "JOIN status_types st ON st.id = es.status_id "
        "WHERE es.id IN (SELECT MAX(id) FROM eqp_status GROUP BY eqp_id) "
        "ORDER BY e.eqp_code"
    )


@mcp.tool()
def get_standard_times(product: str | None = None) -> list[dict]:
    """Standard operation time per product/equipment type/station,
    optionally for one product code or name."""
    sql = (
        "SELECT p.prod_code, p.prod_name, t.eqp_type, s.station_name, "
        "s.module_name, st.standard_time_value "
        "FROM standard_times st "
        "JOIN prod_info p ON p.id = st.prod_id "
        "JOIN eqp_types t ON t.id = st.eqp_type_id "
        "JOIN station_info s ON s.id = st.station_id"
    )
    params: tuple = ()
    if product:
        sql += " WHERE p.prod_code = %s OR p.prod_name = %s"
        params = (product, product)
    return db.fetch_all(sql + " ORDER BY p.prod_code, s.station_name", params)


@mcp.tool()
def get_oee_summary(start_date: str, end_date: str,
                    equipment: str | None = None) -> list[dict]:
    """Daily OEE rows between two dates (YYYY-MM-DD, inclusive),
    optionally for one equipment code."""
    sql = (
        "SELECT work_date, eqp_code, station_name, module_name, "
        "oee_rate, avail_rate, perf_rate FROM final_oee "
        "WHERE work_date BETWEEN %s AND %s"
    )
    params: list = [start_date, end_date]
    if equipment:
        sql += " AND eqp_code = %s"
        params.append(equipment)
    return db.fetch_all(sql + " ORDER BY work_date, eqp_code", tuple(params))


@mcp.tool()
def compare_oee(range_a: tuple[str, str], range_b: tuple[str, str],
                equipment: str | None = None) -> dict:
    """Cross-compare average OEE between two date ranges,
    optionally for one equipment code."""
    def avg(rng: tuple[str, str]):
        sql = ("SELECT AVG(oee_rate) AS avg_oee, COUNT(*) AS row_count "
               "FROM final_oee WHERE work_date BETWEEN %s AND %s")
        params: list = list(rng)
        if equipment:
            sql += " AND eqp_code = %s"
            params.append(equipment)
        rows = db.fetch_all(sql, tuple(params))
        return rows[0] if rows else {"avg_oee": None, "row_count": 0}

    a, b = avg(range_a), avg(range_b)
    avg_a, avg_b = a["avg_oee"], b["avg_oee"]
    delta = None if avg_a is None or avg_b is None else float(avg_b) - float(avg_a)
    return {"range_a": range_a, "avg_oee_a": avg_a, "rows_a": a["row_count"],
            "range_b": range_b, "avg_oee_b": avg_b, "rows_b": b["row_count"],
            "equipment": equipment, "delta": delta}


@mcp.tool()
def validate_answer(answer: dict, source_rows: list[dict] | None = None) -> dict:
    """Validate a structured answer (data B) against the answer contract
    in contracts/answer.schema.json before presenting it.

    Pass source_rows (data A returned by the query tools) so numeric
    facts can be traced back to the source. Returns
    {"valid": bool, "errors": [{field, code, expected, actual}]}.
    Repair the answer from the error list and re-validate; present
    only a valid answer. Read-only, no side effects.
    """
    return _validate_answer(answer, source_rows)


if __name__ == "__main__":
    # Streamable HTTP: the agent connects to http://<host>:<port>/mcp
    mcp.run(transport="streamable-http")
