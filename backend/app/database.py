import psycopg2
from psycopg2.extras import RealDictCursor
from psycopg2.pool import ThreadedConnectionPool
from contextlib import contextmanager
from app.config import DATABASE_URL

# Connection pool (min 1, max 10 connections)
pool: ThreadedConnectionPool | None = None


def init_db():
    """Initialize the connection pool and run schema."""
    global pool
    pool = ThreadedConnectionPool(1, 10, DATABASE_URL)
    _run_schema()


def _run_schema():
    """Create tables if they don't exist."""
    import os
    schema_path = os.path.join(os.path.dirname(__file__), "..", "sql", "schema.sql")
    with open(schema_path, "r") as f:
        sql = f.read()
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(sql)
        conn.commit()


@contextmanager
def get_db():
    """Context manager that yields a connection from the pool."""
    conn = pool.getconn()
    try:
        yield conn
    except Exception:
        conn.rollback()
        raise
    finally:
        pool.putconn(conn)


def fetch_one(sql: str, params: tuple = ()) -> dict | None:
    with get_db() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(sql, params)
            row = cur.fetchone()
            return dict(row) if row else None


def fetch_all(sql: str, params: tuple = ()) -> list[dict]:
    with get_db() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(sql, params)
            rows = cur.fetchall()
            return [dict(r) for r in rows]


def execute(sql: str, params: tuple = (), returning: bool = False) -> dict | None:
    with get_db() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(sql, params)
            result = None
            if returning:
                row = cur.fetchone()
                result = dict(row) if row else None
        conn.commit()
        return result
