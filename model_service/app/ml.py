"""Model loading + prediction wrapper.

Defense 1: load a scikit-learn pipeline from a joblib file (MODEL_PATH).
Defense 2: load_from_mlflow() pulls models:/house-prices@champion from the registry
           and /reload-model swaps it in without a container restart.
"""
import os
from threading import Lock

import joblib
import pandas as pd

from .config import FEATURE_COLUMNS, MODEL_PATH


class ModelHolder:
    """Holds the active model + its version behind a lock for safe hot-reload."""

    def __init__(self) -> None:
        self._model = None
        self._version = "none"
        self._lock = Lock()

    @property
    def version(self) -> str:
        return self._version

    def is_loaded(self) -> bool:
        return self._model is not None

    def load_from_file(self, path: str = MODEL_PATH) -> None:
        if not os.path.exists(path):
            raise FileNotFoundError(
                f"Model file not found at {path}. Run training/train_baseline.py first."
            )
        bundle = joblib.load(path)
        with self._lock:
            self._model = bundle["model"]
            self._version = bundle.get("version", "file-v1")

    def load_from_mlflow(self) -> None:
        """Defense 2: load the @champion model from the MLflow registry."""
        import mlflow  # imported lazily so Defense 1 doesn't need mlflow installed

        from .config import MLFLOW_MODEL_URI, MLFLOW_TRACKING_URI

        if MLFLOW_TRACKING_URI:
            mlflow.set_tracking_uri(MLFLOW_TRACKING_URI)
        model = mlflow.pyfunc.load_model(MLFLOW_MODEL_URI)
        with self._lock:
            self._model = model
            self._version = MLFLOW_MODEL_URI

    def predict(self, rows: list[dict]) -> list[float]:
        if self._model is None:
            raise RuntimeError("Model is not loaded")
        frame = pd.DataFrame(rows)[FEATURE_COLUMNS]
        with self._lock:
            preds = self._model.predict(frame)
        return [float(p) for p in preds]


model_holder = ModelHolder()
