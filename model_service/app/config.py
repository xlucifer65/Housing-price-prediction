"""Curated feature contract + runtime config for the model service.

Mirrors scripts/features.py. Kept local to the service so the container has no
dependency on the repo-level scripts package.
"""
import os

TARGET = "SalePrice"

NUMERIC_FEATURES = {
    "OverallQual": (1, 10),
    "GrLivArea": (300, 6000),
    "GarageCars": (0, 4),
    "GarageArea": (0, 1500),
    "TotalBsmtSF": (0, 6200),
    "FullBath": (0, 4),
    "YearBuilt": (1870, 2010),
    "TotRmsAbvGrd": (2, 14),
    "LotArea": (1300, 220000),
    "WoodDeckSF": (0, 900),
}

CATEGORICAL_FEATURES = {
    "Neighborhood": [
        "Blmngtn", "Blueste", "BrDale", "BrkSide", "ClearCr", "CollgCr",
        "Crawfor", "Edwards", "Gilbert", "IDOTRR", "MeadowV", "Mitchel",
        "NAmes", "NPkVill", "NWAmes", "NoRidge", "NridgHt", "OldTown",
        "SWISU", "Sawyer", "SawyerW", "Somerst", "StoneBr", "Timber", "Veenker",
    ],
    "MSZoning": ["C (all)", "FV", "RH", "RL", "RM"],
    "HouseStyle": ["1.5Fin", "1.5Unf", "1Story", "2.5Fin", "2.5Unf", "2Story", "SFoyer", "SLvl"],
    "CentralAir": ["N", "Y"],
    "KitchenQual": ["Ex", "Fa", "Gd", "TA"],
}

FEATURE_COLUMNS = list(NUMERIC_FEATURES) + list(CATEGORICAL_FEATURES)

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://dsp:dsp@db:5432/dsp")
MODEL_PATH = os.getenv("MODEL_PATH", "/app/artifacts/model.joblib")
# Defense 2: load from the MLflow registry instead of a file
MLFLOW_TRACKING_URI = os.getenv("MLFLOW_TRACKING_URI", "")
MLFLOW_MODEL_URI = os.getenv("MLFLOW_MODEL_URI", "models:/house-prices@champion")
