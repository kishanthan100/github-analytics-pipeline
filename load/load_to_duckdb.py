import duckdb
import json
import os
from datetime import datetime

RAW_DATA_PATH = "/opt/airflow/data/raw"
DUCKDB_PATH = "/opt/airflow/data/duckdb/github.duckdb"


def get_connection():
    os.makedirs("/opt/airflow/data/duckdb", exist_ok=True)
    return duckdb.connect(DUCKDB_PATH)


def create_raw_schema(conn):
    conn.execute("CREATE SCHEMA IF NOT EXISTS raw")


def create_raw_tables(conn):
    conn.execute("""
        CREATE TABLE IF NOT EXISTS raw.commits (
            raw_data  JSON,
            loaded_at TIMESTAMP DEFAULT NOW()
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS raw.pull_requests (
            raw_data  JSON,
            loaded_at TIMESTAMP DEFAULT NOW()
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS raw.issues (
            raw_data  JSON,
            loaded_at TIMESTAMP DEFAULT NOW()
        )
    """)


def get_today_raw_folder():
    today = datetime.now().strftime("%Y-%m-%d")
    return f"{RAW_DATA_PATH}/{today}"


def load_json_to_table(conn, filepath, table_name):
    if not os.path.exists(filepath):
        print(f"File not found: {filepath}")
        return

    with open(filepath, "r") as f:
        records = json.load(f)

    if not records:
        print(f"No records found in {filepath}")
        return

    for record in records:
        conn.execute(
            f"INSERT INTO {table_name} (raw_data) VALUES (?)",
            [json.dumps(record)]
        )

    print(f"Loaded {len(records)} records into {table_name}")


def load_commits(conn, folder):
    print("--- Loading commits ---")
    load_json_to_table(
        conn,
        f"{folder}/commits.json",
        "raw.commits"
    )


def load_pull_requests(conn, folder):
    print("--- Loading pull requests ---")
    load_json_to_table(
        conn,
        f"{folder}/pull_requests.json",
        "raw.pull_requests"
    )


def load_issues(conn, folder):
    print("--- Loading issues ---")
    load_json_to_table(
        conn,
        f"{folder}/issues.json",
        "raw.issues"
    )


def load_all():
    print("Starting load to DuckDB...")

    conn = get_connection()
    create_raw_schema(conn)
    create_raw_tables(conn)

    folder = get_today_raw_folder()
    print(f"Reading from: {folder}")

    load_commits(conn, folder)
    load_pull_requests(conn, folder)
    load_issues(conn, folder)

    conn.close()
    print("Load complete.")


if __name__ == "__main__":
    load_all()