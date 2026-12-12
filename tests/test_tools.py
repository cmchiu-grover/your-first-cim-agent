"""Tests that execute every tool's SQL against a SQLite mirror of the
actual Your First CIM schema (column names from backend/app/db/tables.py
in cmchiu-grover/your-first-cim), so a renamed or invented column fails
here instead of against a live MySQL."""
import sqlite3
from unittest.mock import patch

from mcp_server import server

SCHEMA = """
CREATE TABLE prod_info (id INTEGER PRIMARY KEY, prod_code TEXT,
    prod_name TEXT, category_id INTEGER, description TEXT,
    creation_time TEXT, updated_time TEXT);
CREATE TABLE work_orders (id INTEGER PRIMARY KEY, prod_id INTEGER,
    qty INTEGER, order_status TEXT, description TEXT, due_date TEXT,
    creation_time TEXT, updated_time TEXT);
CREATE TABLE eqp_types (id INTEGER PRIMARY KEY, eqp_type TEXT,
    description TEXT, creation_time TEXT, updated_time TEXT);
CREATE TABLE station_info (id INTEGER PRIMARY KEY, module_name TEXT,
    station_name TEXT, description TEXT, creation_time TEXT,
    updated_time TEXT);
CREATE TABLE status_types (id INTEGER PRIMARY KEY, status_name TEXT,
    description TEXT, creation_time TEXT, updated_time TEXT);
CREATE TABLE eqp_info (id INTEGER PRIMARY KEY, eqp_code TEXT,
    eqp_type_id INTEGER, station_id INTEGER, location TEXT,
    description TEXT, creation_time TEXT, updated_time TEXT);
CREATE TABLE eqp_status (id INTEGER PRIMARY KEY, eqp_id INTEGER,
    work_date TEXT, start_time TEXT, end_time TEXT, hours REAL,
    status_id INTEGER, comment TEXT, creation_time TEXT,
    updated_time TEXT);
CREATE TABLE standard_times (id INTEGER PRIMARY KEY, prod_id INTEGER,
    eqp_type_id INTEGER, station_id INTEGER,
    standard_time_value REAL, description TEXT, creation_time TEXT,
    updated_time TEXT);
CREATE TABLE final_oee (id INTEGER PRIMARY KEY, eqp_code TEXT,
    station_name TEXT, module_name TEXT, year INTEGER, month INTEGER,
    week TEXT, work_date TEXT, oee_rate REAL, avail_rate REAL,
    perf_rate REAL, creation_time TEXT);
"""

SEED = """
INSERT INTO prod_info VALUES (1, 'P001', 'Widget', 1, NULL,
    '2026-12-01 09:00:00', '2026-12-01 09:00:00');
INSERT INTO work_orders VALUES (1, 1, 100, 'running', NULL,
    '2026-12-15 00:00:00', '2026-12-12 08:00:00', '2026-12-12 08:00:00');
INSERT INTO eqp_types VALUES (1, 'CNC', NULL, NULL, NULL);
INSERT INTO station_info VALUES (1, 'MOD-A', 'ST-01', NULL, NULL, NULL);
INSERT INTO status_types VALUES (1, 'run', NULL, NULL, NULL),
    (2, 'down', NULL, NULL, NULL);
INSERT INTO eqp_info VALUES (1, 'EQP-01', 1, 1, NULL, NULL, NULL, NULL);
INSERT INTO eqp_status VALUES
    (1, 1, '2026-12-12', '2026-12-12 06:00:00', '2026-12-12 08:00:00',
     2.0, 1, NULL, NULL, NULL),
    (2, 1, '2026-12-12', '2026-12-12 08:00:00', NULL,
     NULL, 2, NULL, NULL, NULL);
INSERT INTO standard_times VALUES (1, 1, 1, 1, 12.5, NULL, NULL, NULL);
INSERT INTO final_oee VALUES
    (1, 'EQP-01', 'ST-01', 'MOD-A', 2026, 12, '50', '2026-12-05',
     80.0, 90.0, 88.0, NULL),
    (2, 'EQP-01', 'ST-01', 'MOD-A', 2026, 12, '50', '2026-12-10',
     85.0, 92.0, 92.0, NULL);
"""


def make_fetch_all():
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    conn.executescript(SEED)

    def fetch_all(sql, params=()):
        cur = conn.execute(sql.replace("%s", "?"), params)
        return [dict(row) for row in cur.fetchall()]

    return fetch_all


def run(tool, *args, **kwargs):
    with patch.object(server.db, "fetch_all", side_effect=make_fetch_all()):
        return tool(*args, **kwargs)


def test_query_production_filters():
    rows = run(server.query_production, date="2026-12-12",
               product="P001", status="running")
    assert len(rows) == 1
    assert rows[0]["prod_code"] == "P001" and rows[0]["qty"] == 100
    assert run(server.query_production, status="done") == []


def test_get_equipment_status_returns_latest_event():
    rows = run(server.get_equipment_status)
    assert len(rows) == 1
    assert rows[0]["eqp_code"] == "EQP-01"
    assert rows[0]["status_name"] == "down"


def test_get_standard_times():
    rows = run(server.get_standard_times, product="Widget")
    assert len(rows) == 1
    assert rows[0]["standard_time_value"] == 12.5
    assert rows[0]["station_name"] == "ST-01"


def test_get_oee_summary():
    rows = run(server.get_oee_summary, "2026-12-01", "2026-12-07")
    assert len(rows) == 1 and rows[0]["oee_rate"] == 80.0
    rows = run(server.get_oee_summary, "2026-12-01", "2026-12-31",
               equipment="EQP-01")
    assert len(rows) == 2


def test_compare_oee_delta():
    out = run(server.compare_oee, ("2026-12-01", "2026-12-07"),
              ("2026-12-08", "2026-12-12"))
    assert out["avg_oee_a"] == 80.0 and out["avg_oee_b"] == 85.0
    assert out["delta"] == 5.0
    assert out["rows_a"] == 1 and out["rows_b"] == 1
