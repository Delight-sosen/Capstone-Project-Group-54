import psycopg2
from psycopg2 import sql
from contextlib import contextmanager
from src.config import CONFIG
import time
from src.logger import setup_logger

@contextmanager
def get_db_connection(db_type="SOURCE_DB"):
    """
    Provide a database connection that auto-closes with retry logic.
    Retries 3 times with 3-second wait ONLY on connection failure.
    Errors raised inside the with-body propagate unchanged.
    """
    logger = setup_logger("DB_Connection")
    config = CONFIG[db_type]

    conn = None
    try:
        for attempt in range(1, 4):
            try:
                conn = psycopg2.connect(**config)
                break  # Connection successful, exit retry loop
            except Exception as e:
                logger.warning(f"Connection attempt {attempt}/3 failed for {db_type}: {e}")
                if attempt == 3:
                    logger.error(f"All 3 connection attempts failed for {db_type}")
                    raise
                time.sleep(3)
        yield conn
    finally:
        if conn:
            conn.close()