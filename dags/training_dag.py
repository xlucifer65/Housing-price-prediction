"""Training DAG — Defense 2 (SCAFFOLD / stubs).

    load_data -> train_model -> save_training_stats -> evaluate_candidate
              -> (conditional) promote_to_champion -> [ notify_api_reload, archive_data ]

Promotion criteria: candidate RMSE <= champion RMSE AND inference time < threshold.
All MLflow / promotion / archive logic is left as TODOs for Defense 2.
"""
from __future__ import annotations

import os
from datetime import datetime

from airflow.exceptions import AirflowSkipException
from airflow.sdk import dag, task

GOOD_DIR = os.getenv("GOOD_DATA_DIR", "/opt/airflow/data/good_data")
ARCHIVE_DIR = os.getenv("ARCHIVED_DATA_DIR", "/opt/airflow/data/archived_data")
API_URL = os.getenv("API_URL", "http://api:8000")
MIN_NEW_FILES = int(os.getenv("TRAINING_MIN_NEW_FILES", "10"))


@dag(
    schedule="0 * * * *",  # hourly — adjust to taste
    start_date=datetime(2026, 1, 1),
    catchup=False,
    tags=["dsp", "training"],
)
def training_dag():

    @task
    def load_data() -> dict:
        import glob
        files = glob.glob(os.path.join(GOOD_DIR, "*.csv"))
        if len(files) < MIN_NEW_FILES:
            raise AirflowSkipException("Not enough new data to retrain")
        # TODO: load good_data into a training frame; combine with archived baseline
        return {"files": files}

    @task
    def train_model(payload: dict) -> dict:
        # TODO(MLflow): train pipeline, mlflow.log_metrics + mlflow.sklearn.log_model,
        #               register a new model version (no alias yet).
        return {"candidate_version": "candidate-1", "rmse": 0.0, "inference_ms": 0.0}

    @task
    def save_training_stats(candidate: dict) -> dict:
        # TODO: compute per-feature mean/std (numeric) + value frequencies (categorical)
        #       and INSERT into training_stats — but only the PROMOTED model's stats
        #       should serve as the drift baseline.
        return candidate

    @task
    def evaluate_candidate(candidate: dict) -> dict:
        # TODO(MLflow): compare candidate vs @champion on a shared test set;
        #               check inference time < threshold. Handle "no champion yet".
        candidate["promote"] = True  # placeholder decision
        return candidate

    @task.branch
    def promotion_gate(candidate: dict) -> str:
        return "promote_to_champion" if candidate.get("promote") else "skip_promotion"

    @task
    def promote_to_champion(candidate: dict) -> None:
        # TODO(MLflow): set @champion alias on the candidate version.
        print("Promoted", candidate["candidate_version"])

    @task
    def skip_promotion() -> None:
        # TODO(Teams): alert 'ML Alerts' channel with the reason promotion failed.
        print("Candidate not promoted")

    @task
    def notify_api_reload() -> None:
        import requests
        requests.post(f"{API_URL}/reload-model", timeout=30)

    @task
    def archive_data() -> None:
        import glob
        import shutil
        os.makedirs(ARCHIVE_DIR, exist_ok=True)
        for f in glob.glob(os.path.join(GOOD_DIR, "*.csv")):
            shutil.move(f, os.path.join(ARCHIVE_DIR, os.path.basename(f)))

    data = load_data()
    candidate = save_training_stats(train_model(data))
    evaluated = evaluate_candidate(candidate)
    gate = promotion_gate(evaluated)
    promoted = promote_to_champion(evaluated)
    gate >> [promoted, skip_promotion()]
    promoted >> [notify_api_reload(), archive_data()]


training_dag()
