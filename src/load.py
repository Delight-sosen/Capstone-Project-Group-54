import pandas as pd
from src.db import get_db_connection
from psycopg2.extras import execute_values

def _convert_df_for_postgres(df):
    """Convert DataFrame: NaN/NaT/pd.NA -> None, numpy types -> Python types."""
    df = df.astype(object).where(df.notna(), None)
    return [tuple(x) for x in df.to_numpy()]

def load_full_truncate(df, table_name, pk_col):
    cols = list(df.columns)
    query = f"INSERT INTO staging.{table_name} ({', '.join(cols)}) VALUES %s"
    with get_db_connection("WAREHOUSE_DB") as conn:
        try:
            with conn.cursor() as cur:
                cur.execute(f"TRUNCATE TABLE staging.{table_name}")
                execute_values(cur, query, _convert_df_for_postgres(df))
                conn.commit()
        except Exception:
            conn.rollback()
            raise
    return len(df)

def load_upsert_chunk(df, table_name, pk_col):
    cols = list(df.columns)
    upd = ', '.join([f"{c} = EXCLUDED.{c}" for c in cols if c != pk_col])
    query = f"INSERT INTO staging.{table_name} ({', '.join(cols)}) VALUES %s ON CONFLICT ({pk_col}) DO UPDATE SET {upd}"
    with get_db_connection("WAREHOUSE_DB") as conn:
        try:
            with conn.cursor() as cur:
                execute_values(cur, query, _convert_df_for_postgres(df))
                conn.commit()
        except Exception:
            conn.rollback()
            raise
    return len(df)