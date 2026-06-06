"""Single source of truth for the curated House Prices feature set.

The full Kaggle dataset has 80 features. Per the DSP "keep it simple" guidance we
model a curated subset: enough numeric + categorical signal for a decent baseline,
a manageable Streamlit form, and meaningful Great Expectations / Grafana drift panels.

Import this module wherever you need the feature contract (scripts, training, GX).
NOTE: the webapp must NOT import the model service; it has its own copy of these
constants (kept in sync manually) since the two run in separate containers.
"""

TARGET = "SalePrice"

# name -> (min, max) valid range, used by error injection + Great Expectations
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

# name -> allowed categorical values, derived from train.csv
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
ALL_COLUMNS = FEATURE_COLUMNS + [TARGET]
