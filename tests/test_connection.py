from src.db import get_db_connection

if __name__ == "__main__":
    print("Testing SOURCE_DB connection...")
    with get_db_connection("SOURCE_DB") as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM shop.customers;")
            count = cur.fetchone()[0]
            print(f"Success! Customer count: {count}")

    print("\nTesting WAREHOUSE_DB connection...")
    with get_db_connection("WAREHOUSE_DB") as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT version();")
            version = cur.fetchone()[0]
            print(f"Success! PostgreSQL version: {version}")