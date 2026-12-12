"""Smoke tests with the DB layer faked out."""
from unittest.mock import patch

from mcp_server import server


def test_query_production_builds_filters():
    with patch.object(server.db, "fetch_all", return_value=[]) as fake:
        server.query_production.fn(date="2026-12-12", status="running")
    sql, params = fake.call_args[0]
    assert "prod_info" in sql and params == ("2026-12-12", "running")


def test_compare_oee_delta():
    rows = [[{"avg_oee": 0.80}], [{"avg_oee": 0.85}]]
    with patch.object(server.db, "fetch_all", side_effect=rows):
        out = server.compare_oee.fn(("2026-12-01", "2026-12-07"),
                                    ("2026-12-08", "2026-12-12"))
    assert abs(out["delta"] - 0.05) < 1e-9
