"""Train the Defense-1 baseline model and save it to a joblib file.

    python training/train_baseline.py --input <kaggle train.csv> \
        --output model_service/app/artifacts/model.joblib

A simple sklearn Pipeline (impute + one-hot + RandomForest) on the curated
features. Target metric is RMSE (regression). Keep it under ~1 hour of effort —
the point of this project is the MLOps plumbing, not the model.
"""
import argparse
import os
import sys

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.metrics import mean_squared_error
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
from features import CATEGORICAL_FEATURES, FEATURE_COLUMNS, NUMERIC_FEATURES, TARGET  # noqa: E402


def build_pipeline() -> Pipeline:
    numeric = list(NUMERIC_FEATURES)
    categorical = list(CATEGORICAL_FEATURES)
    pre = ColumnTransformer(
        transformers=[
            ("num", SimpleImputer(strategy="median"), numeric),
            (
                "cat",
                Pipeline([
                    ("impute", SimpleImputer(strategy="most_frequent")),
                    ("onehot", OneHotEncoder(handle_unknown="ignore")),
                ]),
                categorical,
            ),
        ]
    )
    return Pipeline([("pre", pre), ("rf", RandomForestRegressor(n_estimators=200, random_state=42))])


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", default="model_service/app/artifacts/model.joblib")
    parser.add_argument("--version", default="file-v1")
    args = parser.parse_args()

    df = pd.read_csv(args.input)
    X = df[FEATURE_COLUMNS]
    y = df[TARGET]
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    model = build_pipeline()
    model.fit(X_train, y_train)
    rmse = float(np.sqrt(mean_squared_error(y_test, model.predict(X_test))))
    print(f"Holdout RMSE: {rmse:,.0f}")

    os.makedirs(os.path.dirname(args.output), exist_ok=True)
    joblib.dump({"model": model, "version": args.version, "rmse": rmse}, args.output)
    print(f"Saved model -> {args.output}")


if __name__ == "__main__":
    main()
