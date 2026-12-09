import psycopg2
from psycopg2 import sql
from contextlib import contextmanager
from src.config import CONFIG

@contextmanager
def get_db_connection(db_type="SOURCE_DB"):
    """Provide a database connection that auto-closes"""
    conn = psycopg2.connect(**CONFIG[db_type])
    try:
        yield conn
    finally:
        conn.close()