"""FastAPI model service.

Endpoints:
  GET  /health           -> readiness probe for Docker
  POST /predict          -> single or batch prediction, persists rows to the DB
  GET  /past-predictions -> filtered history (source, date range, limit)
  POST /reload-model     -> Defense 2: hot-reload the @champion model from MLflow
"""
from contextlib import asynccontextmanager
from datetime import datetime
from typing import Optional

from fastapi import Depends, FastAPI, HTTPException, Query
from sqlalchemy.orm import Session

from . import models
from .database import Base, engine, get_db
from .ml import model_holder
from .schemas import (
    PastPrediction,
    PredictionItem,
    PredictionRequest,
    PredictionResponse,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # create tables (simple bootstrap; a real app would use Alembic migrations)
    Base.metadata.create_all(bind=engine)
    try:
        model_holder.load_from_file()
    except FileNotFoundError as exc:
        # don't crash the container; /health stays up, /predict returns 503
        print(f"[startup] {exc}")
    yield


app = FastAPI(title="House Prices Model Service", lifespan=lifespan)


@app.get("/health")
def health():
    return {"status": "healthy", "model_loaded": model_holder.is_loaded()}


@app.post("/predict", response_model=PredictionResponse)
def predict(request: PredictionRequest, db: Session = Depends(get_db)):
    if not model_holder.is_loaded():
        raise HTTPException(status_code=503, detail="Model not loaded")
    if not request.features:
        raise HTTPException(status_code=400, detail="No features provided")

    rows = [f.model_dump() for f in request.features]
    try:
        preds = model_holder.predict(rows)
    except Exception as exc:  # noqa: BLE001 - surface prediction failures as 500
        raise HTTPException(status_code=500, detail=f"Prediction failed: {exc}")

    version = model_holder.version
    items: list[PredictionItem] = []
    for row, pred in zip(rows, preds):
        record = models.Prediction(
            prediction=pred,
            model_version=version,
            source=request.source,
            features=row,
        )
        db.add(record)
        items.append(PredictionItem(prediction=pred, model_version=version, features=row))
    db.commit()
    return PredictionResponse(predictions=items)


@app.get("/past-predictions", response_model=list[PastPrediction])
def past_predictions(
    db: Session = Depends(get_db),
    source: str = Query("all", pattern="^(webapp|scheduled|all)$"),
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    limit: int = Query(100, ge=1, le=1000),
):
    query = db.query(models.Prediction)
    if source != "all":
        query = query.filter(models.Prediction.source == source)
    if start_date:
        query = query.filter(models.Prediction.created_at >= start_date)
    if end_date:
        query = query.filter(models.Prediction.created_at <= end_date)
    return query.order_by(models.Prediction.created_at.desc()).limit(limit).all()


@app.post("/reload-model")
def reload_model():
    """Defense 2: load the new champion from the MLflow registry."""
    try:
        model_holder.load_from_mlflow()
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=f"Reload failed: {exc}")
    return {"status": "reloaded", "model_version": model_holder.version}
