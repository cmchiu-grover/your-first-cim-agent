"""MySQL access layer for Your First CIM. Read-only queries only."""
import os

import mysql.connector


def _connect():
    return mysql.connector.connect(
        host=os.environ["CIM_DB_HOST"],
        port=int(os.environ.get("CIM_DB_PORT", "3306")),
        user=os.environ["CIM_DB_USER"],
        password=os.environ["CIM_DB_PASSWORD"],
        database=os.environ.get("CIM_DB_NAME", "your_first_cim"),
    )


def fetch_all(sql: str, params: tuple = ()) -> list[dict]:
    conn = _connect()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(sql, params)
        return cur.fetchall()
    finally:
        conn.close()
