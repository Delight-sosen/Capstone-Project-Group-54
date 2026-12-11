from dotenv import load_dotenv
import os

load_dotenv()

CONFIG = {
    "SOURCE_DB": {
        "host": os.getenv("SOURCE_DB_HOST"),
        "port": os.getenv("SOURCE_DB_PORT"),
        "dbname": os.getenv("SOURCE_DB_NAME"),
        "user": os.getenv("SOURCE_DB_USER"),
        "password": os.getenv("SOURCE_DB_PASSWORD"),
        "connect_timeout": 10,
        "sslmode": "require"
    },
    "WAREHOUSE_DB": {
        "host": os.getenv("WAREHOUSE_DB_HOST"),
        "port": os.getenv("WAREHOUSE_DB_PORT"),
        "dbname": os.getenv("WAREHOUSE_DB_NAME"),
        "user": os.getenv("WAREHOUSE_DB_USER"),
        "password": os.getenv("WAREHOUSE_DB_PASSWORD")
    }
}
