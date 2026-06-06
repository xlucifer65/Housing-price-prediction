"""SQLAlchemy ORM table definitions.

Three tables per the spec:
  - predictions      : every prediction + the features used + model version + source
  - ingestion_stats  : per-ingestion data-quality summary (written by the Airflow DAG)
  - training_stats   : per-feature training baseline (Defense 2, drift dashboard)
"""
from datetime import datetime

from sqlalchemy import JSON, Column, DateTime, Float, Integer, String

from .database import Base


class Prediction(Base):
    __tablename__ = "predictions"

    id = Column(Integer, primary_key=True, index=True)
    prediction = Column(Float, nullable=False)
    model_version = Column(String, nullable=False, index=True)
    source = Column(String, nullable=False, index=True)  # 'webapp' | 'scheduled'
    features = Column(JSON, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)


class IngestionStat(Base):
    __tablename__ = "ingestion_stats"

    id = Column(Integer, primary_key=True, index=True)
    file_name = Column(String, nullable=False)
    criticality = Column(String, nullable=False, index=True)  # high | medium | low | none
    total_rows = Column(Integer, nullable=False)
    invalid_rows = Column(Integer, nullable=False)
    # per-category error counts: completeness/validity/consistency/schema/type
    completeness_errors = Column(Integer, default=0)
    validity_errors = Column(Integer, default=0)
    consistency_errors = Column(Integer, default=0)
    schema_errors = Column(Integer, default=0)
    type_errors = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)


class TrainingStat(Base):
    """Feature baseline saved after a successful (promoted) training run."""

    __tablename__ = "training_stats"

    id = Column(Integer, primary_key=True, index=True)
    model_version = Column(String, nullable=False, index=True)
    feature_name = Column(String, nullable=False, index=True)
    feature_type = Column(String, nullable=False)  # numeric | categorical
    # numeric baseline
    mean = Column(Float, nullable=True)
    std = Column(Float, nullable=True)
    # categorical baseline (value -> frequency) stored as JSON
    distribution = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
