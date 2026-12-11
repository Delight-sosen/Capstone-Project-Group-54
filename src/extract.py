import pandas as pd
from src.db import get_db_connection
from datetime import datetime, timezone

def get_watermark(table_name):
    query = "SELECT last_watermark FROM staging.etl_watermarks WHERE table_name = %s"
    with get_db_connection("WAREHOUSE_DB") as conn:
        with conn.cursor() as cur:
            cur.execute(query, (table_name,))
            res = cur.fetchone()
            return res[0] if res else None

def update_watermark(table_name, watermark):
    query = """INSERT INTO staging.etl_watermarks (table_name, last_watermark, updated_at)
        VALUES (%s, %s, CURRENT_TIMESTAMP)
        ON CONFLICT (table_name) DO UPDATE SET last_watermark = EXCLUDED.last_watermark, updated_at = EXCLUDED.updated_at"""
    with get_db_connection("WAREHOUSE_DB") as conn:
        with conn.cursor() as cur:
            cur.execute(query, (table_name, watermark))
            conn.commit()

def extract_table(table_name):
    query = f"SELECT * FROM shop.{table_name}"
    with get_db_connection("SOURCE_DB") as conn:
        with conn.cursor() as cur:
            cur.execute(query)
            df = pd.DataFrame(cur.fetchall(), columns=[desc[0] for desc in cur.description])
            if 'updated_at' in df.columns: df['updated_at'] = pd.to_datetime(df['updated_at'], utc=True)
    return df

def extract_chunks_incremental(table_name, updated_at_col, chunk_size=500):
    last_wm = get_watermark(table_name)
    query = f"SELECT * FROM shop.{table_name} WHERE {updated_at_col} >= %s ORDER BY {updated_at_col}" if last_wm else f"SELECT * FROM shop.{table_name} ORDER BY {updated_at_col}"
    params = (last_wm,) if last_wm else None

    with get_db_connection("SOURCE_DB") as conn:
        with conn.cursor(name='inc_cursor') as cur:
            cur.itersize = chunk_size
            cur.execute(query, params) if params else cur.execute(query)
            while True:
                chunk = cur.fetchmany(chunk_size)
                if not chunk: break
                df = pd.DataFrame(chunk, columns=[desc[0] for desc in cur.description])
                df[updated_at_col] = pd.to_datetime(df[updated_at_col], utc=True)
                yield df
