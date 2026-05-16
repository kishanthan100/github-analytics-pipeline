import duckdb
import shutil
import os
from datetime import datetime

WRITE_DB  = "/opt/airflow/data/duckdb/github.duckdb"
SERVE_DB  = "/opt/airflow/data/duckdb/github_serving.duckdb"
BACKUP_DB = "/opt/airflow/data/duckdb/github_serving_backup.duckdb"


def export_serving():
    print("Exporting serving database...")

    # Step 1 — backup current serving db
    if os.path.exists(SERVE_DB):
        shutil.copy2(SERVE_DB, BACKUP_DB)
        print("Backup created.")

    # Step 2 — copy write db to a temp file
    TEMP_DB = SERVE_DB + ".tmp"
    shutil.copy2(WRITE_DB, TEMP_DB)

    # Step 3 — atomic replace
    # this is instant — Streamlit never sees a broken file
    os.replace(TEMP_DB, SERVE_DB)

    print(f"Serving database updated at {datetime.now()}")


if __name__ == "__main__":
    export_serving()