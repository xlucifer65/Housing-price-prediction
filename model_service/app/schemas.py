"""Pydantic request/response models for the prediction API."""
from datetime import datetime
from typing import List

from pydantic import BaseModel, Field

from .config import CATEGORICAL_FEATURES, NUMERIC_FEATURES


class HouseFeatures(BaseModel):
    """A single inference sample (curated House Prices features)."""

    OverallQual: int = Field(..., ge=1, le=10)
    GrLivArea: float = Field(..., gt=0)
    GarageCars: int = Field(..., ge=0)
    GarageArea: float = Field(..., ge=0)
    TotalBsmtSF: float = Field(..., ge=0)
    FullBath: int = Field(..., ge=0)
    YearBuilt: int = Field(..., ge=1800, le=2100)
    TotRmsAbvGrd: int = Field(..., ge=1)
    LotArea: float = Field(..., gt=0)
    WoodDeckSF: float = Field(..., ge=0)
    Neighborhood: str
    MSZoning: str
    HouseStyle: str
    CentralAir: str
    KitchenQual: str

    model_config = {"extra": "ignore"}


class PredictionRequest(BaseModel):
    """Single or batch prediction request."""

    features: List[HouseFeatures]
    # 'webapp' for on-demand UI predictions, 'scheduled' for the Airflow prediction job
    source: str = Field(default="webapp", pattern="^(webapp|scheduled)$")


class PredictionItem(BaseModel):
    prediction: float
    model_version: str
    features: dict


class PredictionResponse(BaseModel):
    predictions: List[PredictionItem]


class PastPrediction(BaseModel):
    id: int
    prediction: float
    model_version: str
    source: str
    created_at: datetime
    features: dict

    model_config = {"from_attributes": True}


# exported so other modules / tests can introspect the contract
NUMERIC_FIELDS = list(NUMERIC_FEATURES)
CATEGORICAL_FIELDS = list(CATEGORICAL_FEATURES)
