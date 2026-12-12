"""MCP server exposing read-only Your First CIM query tools.

Table names follow the Your First CIM ER diagram: prod_info, eqp_status,
standard_times, final_oee. Verify column names against the live schema
before first use.
"""
import os

from mcp.server.fastmcp import FastMCP

from . import db

mcp = FastMCP(
    "your-first-cim",
    host=os.environ.get("MCP_HOST", "127.0.0.1"),
    port=int(os.environ.get("MCP_PORT", "8000")),
)


@mcp.tool()
def query_production(date: str | None = None, equipment: str | None = None,
                     status: str | None = None) -> list[dict]:
    """Production records, optionally filtered by date (YYYY-MM-DD), equipment, or status."""
    sql = "SELECT * FROM prod_info WHERE 1=1"
    params: list = []
    if date:
        sql += " AND DATE(created_at) = %s"
        params.append(date)
    if equipment:
        sql += " AND equipment = %s"
        params.append(equipment)
    if status:
        sql += " AND status = %s"
        params.append(status)
    return db.fetch_all(sql + " ORDER BY created_at DESC LIMIT 200", tuple(params))


@mcp.tool()
def get_equipment_status() -> list[dict]:
    """Current status of each equipment."""
    return db.fetch_all("SELECT * FROM eqp_status ORDER BY equipment")


@mcp.tool()
def get_standard_times(product: str | None = None) -> list[dict]:
    """Standard operation time per product, optionally for one product."""
    if product:
        return db.fetch_all(
            "SELECT * FROM standard_times WHERE product = %s", (product,))
    return db.fetch_all("SELECT * FROM standard_times ORDER BY product")


@mcp.tool()
def get_oee_summary(start_date: str, end_date: str) -> list[dict]:
    """Aggregated OEE between two dates (YYYY-MM-DD, inclusive)."""
    return db.fetch_all(
        "SELECT * FROM final_oee WHERE DATE(created_at) BETWEEN %s AND %s "
        "ORDER BY created_at",
        (start_date, end_date),
    )


@mcp.tool()
def compare_oee(range_a: tuple[str, str], range_b: tuple[str, str]) -> dict:
    """Cross-compare average OEE between two date ranges."""
    def avg(rng: tuple[str, str]):
        rows = db.fetch_all(
            "SELECT AVG(oee) AS avg_oee FROM final_oee "
            "WHERE DATE(created_at) BETWEEN %s AND %s", rng)
        return rows[0]["avg_oee"] if rows else None

    a, b = avg(range_a), avg(range_b)
    delta = None if a is None or b is None else float(b) - float(a)
    return {"range_a": range_a, "avg_oee_a": a,
            "range_b": range_b, "avg_oee_b": b, "delta": delta}


if __name__ == "__main__":
    # Streamable HTTP: the agent connects to http://<host>:<port>/mcp
    mcp.run(transport="streamable-http")
