"""Ingestion DAG — runs every minute (Airflow 3.x).

Flow:
    read_data -> validate_data -> [ save_statistics, send_alerts, split_and_save_data ]

This is a SCAFFOLD: the Great Expectations validation, PostgresHook writes, and
Teams webhook are stubbed with TODOs. The pure logic (criticality, stats, split)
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


@dag(
    schedule="* * * * *",  # every minute
    start_date=datetime(2026, 1, 1),
    catchup=False,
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
        df = pd.read_json(payload["data"], orient="records")
        # TODO(GX): build an Expectation Suite + ValidationDefinition + Checkpoint
        #           (Great Expectations v1.x / GX Core) and derive the invalid mask
        #           + per-category error counts from the validation result.
        # Placeholder: treat rows with any null as invalid so the pipeline runs.
        invalid_mask = df.isnull().any(axis=1).tolist()
        missing_column = False  # TODO: set from GX schema expectation
        total = len(df)
        invalid = int(sum(invalid_mask))
        criticality = compute_criticality(total, invalid, missing_column)
        return {
            "path": payload["path"],
            "data": payload["data"],
            "invalid_mask": invalid_mask,
            "criticality": criticality,
            "stats": {
                "total_rows": total,
                "invalid_rows": invalid,
                "completeness_errors": invalid,  # TODO: real per-category counts from GX
                "validity_errors": 0,
                "consistency_errors": 0,
                "schema_errors": int(missing_column),
                "type_errors": 0,
            },
        }

    @task
    def save_statistics(result: dict | None) -> None:
        if result is None:
            return
        # TODO(PostgresHook): INSERT result["stats"] + criticality into ingestion_stats.
        # Use an Airflow Connection (postgres_default), not a hardcoded DSN.
        print("save_statistics:", result["criticality"], result["stats"])

    @task
    def send_alerts(result: dict | None) -> None:
        if result is None:
            return
        if not should_alert(result["criticality"]):
            return  # no alert for low/none — avoid alert fatigue
        # TODO(GX Data Docs): build the HTML report; TODO(Teams): post webhook to
        #                     the 'Data Quality Alerts' channel with criticality + summary.
        print(f"ALERT [{result['criticality']}] for {result['path']}")

    @task
    def split_and_save_data(result: dict | None) -> None:
        if result is None:
            return
        os.makedirs(GOOD_DIR, exist_ok=True)
        os.makedirs(BAD_DIR, exist_ok=True)
        df = pd.read_json(result["data"], orient="records")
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
