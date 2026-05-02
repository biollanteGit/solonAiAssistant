import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent.parent / "db" / "salon.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS daily_record (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    store_name  TEXT NOT NULL,
    department  TEXT NOT NULL,
    record_date TEXT NOT NULL,
    total_performance REAL,
    order_count INTEGER
);

CREATE TABLE IF NOT EXISTS customer_order (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    record_id           INTEGER NOT NULL REFERENCES daily_record(id),
    customer_name       TEXT NOT NULL,
    staff_id            TEXT,
    satisfaction        TEXT,
    membership_discount TEXT,
    customer_type       TEXT,
    performance_amount  REAL
);

CREATE TABLE IF NOT EXISTS service_item (
    id                    INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id              INTEGER NOT NULL REFERENCES customer_order(id),
    item_name             TEXT NOT NULL,
    package_price         REAL,
    package_total_count   INTEGER,
    remaining_count       INTEGER
);
"""


def get_connection() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH))
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def get_readonly_connection() -> sqlite3.Connection:
    """Open a read-only connection for safe query execution."""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def init_db(conn: sqlite3.Connection | None = None) -> None:
    own_conn = conn is None
    if own_conn:
        conn = get_connection()
    conn.executescript(SCHEMA)
    conn.commit()
    if own_conn:
        conn.close()


def save_record(data: dict) -> int:
    """Save parsed JSON data into the database. Returns the daily_record id."""
    conn = get_connection()
    try:
        cur = conn.execute(
            "INSERT INTO daily_record (store_name, department, record_date, total_performance, order_count) VALUES (?, ?, ?, ?, ?)",
            (data["store_name"], data["department"], data["date"],
             data.get("total_performance"), data.get("order_count")),
        )
        record_id = cur.lastrowid

        for order in data["orders"]:
            cur = conn.execute(
                """INSERT INTO customer_order
                   (record_id, customer_name, staff_id, satisfaction,
                    membership_discount, customer_type, performance_amount)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (
                    record_id,
                    order["customer_name"],
                    order.get("staff_id"),
                    order.get("satisfaction"),
                    order.get("membership_discount"),
                    order.get("customer_type"),
                    order.get("performance_amount"),
                ),
            )
            order_id = cur.lastrowid

            for item in order.get("service_items", []):
                conn.execute(
                    """INSERT INTO service_item
                       (order_id, item_name, package_price, package_total_count, remaining_count)
                       VALUES (?, ?, ?, ?, ?)""",
                    (
                        order_id,
                        item["item_name"],
                        item.get("package_price"),
                        item.get("package_total_count"),
                        item.get("remaining_count"),
                    ),
                )

        conn.commit()
        return record_id
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def execute_query(sql: str) -> list[tuple]:
    """Execute a read-only SELECT query and return rows with column names."""
    conn = get_readonly_connection()
    try:
        cursor = conn.execute(sql)
        rows = cursor.fetchall()
        columns = [desc[0] for desc in cursor.description] if cursor.description else []
        return columns, rows
    finally:
        conn.close()
