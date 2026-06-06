"""Feature contract for the webapp forms.

Kept in sync manually with scripts/features.py — the webapp runs in its own
container and must not import the model service.
"""
import os

API_URL = os.getenv("API_URL", "http://api:8000")

NUMERIC_DEFAULTS = {
    "OverallQual": 7,
    "GrLivArea": 1710,
    "GarageCars": 2,
    "GarageArea": 548,
    "TotalBsmtSF": 856,
    "FullBath": 2,
    "YearBuilt": 2003,
    "TotRmsAbvGrd": 8,
    "LotArea": 8450,
    "WoodDeckSF": 0,
}

CATEGORICAL_OPTIONS = {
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

FEATURE_COLUMNS = list(NUMERIC_DEFAULTS) + list(CATEGORICAL_OPTIONS)
