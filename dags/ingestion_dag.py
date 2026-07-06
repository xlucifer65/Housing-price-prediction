"""Ingestion DAG — runs every minute (Airflow 3.x).

Flow:
    read_data -> validate_data -> [ save_statistics, send_alerts, split_and_save_data ]

Validation uses Great Expectations (gx_validation.py), stats are written to
Postgres via PostgresHook (save_statistics), and Teams alerts are sent for
medium/high criticality (alerts.py). The pure logic (criticality, stats, split)
lives in ingestion_utils.py and is unit-tested in CI.
"""
from __future__ import annotations

import glob
import os
import random
from datetime import datetime

import pandas as pd

from airflow.sdk import dag, task  # Airflow 3.x TaskFlow API

from ingestion_utils import compute_criticality, should_alert, split_good_bad

RAW_DIR = os.getenv("RAW_DATA_DIR", "/opt/airflow/data/raw_data")
GOOD_DIR = os.getenv("GOOD_DATA_DIR", "/opt/airflow/data/good_data")
BAD_DIR = os.getenv("BAD_DATA_DIR", "/opt/airflow/data/bad_data")
# base URL where nginx serves the GX Data Docs (clickable link in Teams alerts)
DATA_DOCS_URL = os.getenv("DATA_DOCS_URL", "http://localhost:8081")


@dag(
    schedule="* * * * *",  # every minute
    start_date=datetime(2026, 1, 1),
    catchup=False,
    # serialize: one file per run, and avoid concurrent access to the GX file context
    max_active_runs=1,
    tags=["dsp", "ingestion"],
)
def ingestion_dag():

    @task
    def read_data() -> dict | None:
        files = glob.glob(os.path.join(RAW_DIR, "*.csv"))
        if not files:
            return None
        path = random.choice(files)
        df = pd.read_csv(path)
        os.remove(path)  # delete so it is not reprocessed
        return {"path": path, "data": df.to_json(orient="records")}

    @task
    def validate_data(payload: dict | None) -> dict | None:
        if payload is None:
            return None
        from io import StringIO

        from gx_validation import validate_dataframe  # GX 1.x (GX Core)

        df = pd.read_json(StringIO(payload["data"]), orient="records")
        # Real Great Expectations validation: Suite + Validation Definition +
        # Checkpoint, returning the per-row invalid mask + per-category counts.
        gx_result = validate_dataframe(df, run_name=os.path.basename(payload["path"]))
        invalid_mask = gx_result["invalid_mask"]
        missing_column = gx_result["missing_column"]
        total = gx_result["total_rows"]
        invalid = gx_result["invalid_rows"]
        cat = gx_result["category_errors"]
        criticality = compute_criticality(total, invalid, missing_column)
        return {
            "path": payload["path"],
            "data": payload["data"],
            "invalid_mask": invalid_mask,
            "criticality": criticality,
            "stats": {
                "total_rows": total,
                "invalid_rows": invalid,
                "completeness_errors": cat["completeness"],
                "validity_errors": cat["validity"],
                "consistency_errors": cat["consistency"],
                "schema_errors": cat["schema"],
                "type_errors": cat["type"],
            },
        }

    @task
    def save_statistics(result: dict | None) -> None:
        if result is None:
            return
        # Persist the GX summary to ingestion_stats via PostgresHook, using the
        # Airflow Connection `postgres_dsp` (AIRFLOW_CONN_POSTGRES_DSP) — no hardcoded DSN.
        from airflow.providers.postgres.hooks.postgres import PostgresHook

        s = result["stats"]
        hook = PostgresHook(postgres_conn_id="postgres_dsp")
        hook.run(
            """
            INSERT INTO ingestion_stats
                (file_name, criticality, total_rows, invalid_rows,
                 completeness_errors, validity_errors, consistency_errors,
                 schema_errors, type_errors, created_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, NOW())
            """,
            parameters=(
                os.path.basename(result["path"]),
                result["criticality"],
                s["total_rows"], s["invalid_rows"],
                s["completeness_errors"], s["validity_errors"], s["consistency_errors"],
                s["schema_errors"], s["type_errors"],
            ),
        )
        print("save_statistics: wrote ingestion_stats row", result["criticality"], s)

    @task
    def send_alerts(result: dict | None) -> None:
        if result is None:
            return
        if not should_alert(result["criticality"]):
            return  # no alert for low/none — avoid alert fatigue
        from alerts import build_dq_alert, post_alert

        webhook = os.getenv("TEAMS_DATA_QUALITY_WEBHOOK", "")
        file_name = os.path.basename(result["path"])
        report_url = f"{DATA_DOCS_URL}/index.html"
        payload = build_dq_alert(result["criticality"], result["stats"], file_name, report_url)
        if not webhook:
            # no webhook configured (e.g. local dev) — log instead of failing the DAG
            print(f"ALERT [{result['criticality']}] {file_name} (no TEAMS webhook set)")
            return
        status = post_alert(webhook, payload)
        print(f"Teams alert sent [{result['criticality']}] {file_name} -> HTTP {status}")

    @task
    def split_and_save_data(result: dict | None) -> None:
        if result is None:
            return
        from io import StringIO
        os.makedirs(GOOD_DIR, exist_ok=True)
        os.makedirs(BAD_DIR, exist_ok=True)
        df = pd.read_json(StringIO(result["data"]), orient="records")
        parts = split_good_bad(df, result["invalid_mask"])
        base = os.path.basename(result["path"])
        if len(parts["bad"]) == 0:
            df.to_csv(os.path.join(GOOD_DIR, base), index=False)
        elif len(parts["good"]) == 0:
            df.to_csv(os.path.join(BAD_DIR, base), index=False)
        else:
            parts["good"].to_csv(os.path.join(GOOD_DIR, base), index=False)
            parts["bad"].to_csv(os.path.join(BAD_DIR, base), index=False)

    data = read_data()
    result = validate_data(data)
    save_statistics(result)
    send_alerts(result)
    split_and_save_data(result)


ingestion_dag()
