"""Unit tests for the Pydantic request/response contract (CI: pytest step)."""
import pytest
from pydantic import ValidationError

from app.schemas import HouseFeatures, PredictionRequest

VALID = {
    "OverallQual": 7, "GrLivArea": 1710, "GarageCars": 2, "GarageArea": 548,
    "TotalBsmtSF": 856, "FullBath": 2, "YearBuilt": 2003, "TotRmsAbvGrd": 8,
    "LotArea": 8450, "WoodDeckSF": 0, "Neighborhood": "CollgCr", "MSZoning": "RL",
    "HouseStyle": "2Story", "CentralAir": "Y", "KitchenQual": "Gd",
}


def test_valid_sample_parses():
    f = HouseFeatures(**VALID)
    assert f.OverallQual == 7


def test_overallqual_out_of_range_rejected():
    bad = dict(VALID, OverallQual=99)
    with pytest.raises(ValidationError):
        HouseFeatures(**bad)


def test_negative_area_rejected():
    bad = dict(VALID, GrLivArea=-5)
    with pytest.raises(ValidationError):
        HouseFeatures(**bad)


def test_source_defaults_to_webapp():
    req = PredictionRequest(features=[VALID])
    assert req.source == "webapp"


def test_invalid_source_rejected():
    with pytest.raises(ValidationError):
        PredictionRequest(features=[VALID], source="cron")
