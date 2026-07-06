"""Prediction DAG — runs every 2 minutes (Airflow 3.x).

    check_for_new_data -> make_predictions

If there is no new data in good_data, check_for_new_data itself raises
AirflowSkipException, so BOTH tasks show as skipped in the Grid view (not
just make_predictions downstream). Files in good_data are NOT moved here —
only the training DAG archives them.
"""
from __future__ import annotations

import glob
import os
from datetime import datetime

import pandas as pd
import requests

from airflow.exceptions import AirflowSkipException
from airflow.sdk import Variable, dag, task

GOOD_DIR = os.getenv("GOOD_DATA_DIR", "/opt/airflow/data/good_data")
API_URL = os.getenv("API_URL", "http://api:8000")
FEATURE_COLUMNS = [
    "OverallQual", "GrLivArea", "GarageCars", "GarageArea", "TotalBsmtSF",
    "FullBath", "YearBuilt", "TotRmsAbvGrd", "LotArea", "WoodDeckSF",
    "Neighborhood", "MSZoning", "HouseStyle", "CentralAir", "KitchenQual",
]


@dag(
    schedule="*/2 * * * *",  # every 2 minutes
    start_date=datetime(2026, 1, 1),
    catchup=False,
    tags=["dsp", "prediction"],
)
def prediction_dag():

    @task
    def check_for_new_data() -> list[str]:
        # track the last processed timestamp so we only predict on genuinely new files
        last = float(Variable.get("last_prediction_ts", default="0"))
        files = sorted(glob.glob(os.path.join(GOOD_DIR, "*.csv")))
        new = [f for f in files if os.path.getmtime(f) > last]
        if not new:
            # Raise from check_for_new_data itself (not just make_predictions) so this
            # task is also marked skipped, and make_predictions skips too via the default
            # trigger rule — both tasks show "skipped" in the Grid view, matching the spec.
            raise AirflowSkipException("No new data in good_data")
        Variable.set("last_prediction_ts", str(max(os.path.getmtime(f) for f in new)))
        return new

    @task
    def make_predictions(files: list[str]) -> None:
        frames = [pd.read_csv(f) for f in files]
        df = pd.concat(frames, ignore_index=True)
        rows = df[[c for c in FEATURE_COLUMNS if c in df.columns]].to_dict(orient="records")
        # ONE batch call to the API (not one per row/file)
        resp = requests.post(
            f"{API_URL}/predict",
            json={"features": rows, "source": "scheduled"},
            timeout=60,
        )
        resp.raise_for_status()
        print(f"Predicted {len(rows)} rows from {len(files)} files")

    files = check_for_new_data()
    make_predictions(files)


prediction_dag()
