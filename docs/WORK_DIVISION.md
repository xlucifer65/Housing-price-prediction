# Work Division — Group Project (4 members)

> Scope: the **group project** only (the MLOps app). PW0/PW1/PW2 are individual and
> are **not** part of this division.

Each member owns a vertical slice spanning **both defenses**, so the load is balanced
and every member has features to demo + explain in each defense Q&A. Branches are named
by **feature**, never by person (`feature/api-predict`, not `feature/rayyan`).

| Member | Area | Defense 1 weight | Defense 2 weight |
|--------|------|------------------|------------------|
| **Rayyan** | Model Service & ML Lifecycle (API + MLflow) | FastAPI + model | MLflow + Training DAG |
| **Marwane** | Data Ingestion & Quality (Airflow + Great Expectations) | Ingestion DAG + GX | DQ dashboard + nginx |
| **Arman** | Database, Prediction Job & Drift Monitoring | DB schema + Prediction DAG | Drift dashboard + baseline |
| **Sai-Prasad** | Webapp, Data Tooling & DevOps (Docker/CI/CD) | Streamlit + scripts + Docker + CI | CD + Teams alerts |

---

## Rayyan — Model Service & ML Lifecycle
**Owns:** `model_service/`, `training/train_baseline.py`, `dags/training_dag.py`

**Defense 1**
- FastAPI endpoints: `/health`, `/predict` (single + batch), `/past-predictions` (filters)
- Pydantic request/response models, `lifespan` model loading, `Depends()` DB session
- Baseline model training script → `model.joblib`
- Unit tests for the Pydantic contract (CI)

**Defense 2**
- MLflow server container + model registry, `@champion` alias
- Training DAG: `train_model`, `evaluate_candidate`, `promote_to_champion`, `notify_api_reload`
- `/reload-model` endpoint wired to the MLflow registry

**Branches:** `feature/api-predict`, `feature/api-past-predictions`, `feature/mlflow-registry`, `feature/training-dag`

---

## Marwane — Data Ingestion & Quality
**Owns:** `dags/ingestion_dag.py`, `dags/ingestion_utils.py`, `gx/`

**Defense 1**
- Ingestion DAG: `read_data`, `validate_data`, `save_statistics`, `send_alerts`, `split_and_save_data`
- **Great Expectations v1.x (GX Core):** Expectation Suite, Validation Definition, Checkpoint, Data Docs
- Criticality logic (high/medium/low) + per-category error counts
- Unit tests for criticality + stats (CI)

**Defense 2**
- nginx container serving GX Data Docs (clickable links in Teams alerts)
- Grafana **Data Quality dashboard** (4+ panels, temporal) + 2 alerts → `Data Quality Alerts`

**Branches:** `feature/ingestion-dag`, `feature/gx-validation`, `feature/dq-dashboard`

> ⚠️ Per the defense rules, **only Marwane is responsible for GX Q&A** — make sure he can explain every GX choice.

---

## Arman — Database, Prediction Job & Drift Monitoring
**Owns:** `model_service/app/models.py`, `model_service/app/database.py`, `dags/prediction_dag.py`, drift dashboard

**Defense 1**
- PostgreSQL + SQLAlchemy schema: `predictions`, `ingestion_stats` (designed for the Grafana queries)
- `db/init` separate `airflow` database setup
- Prediction DAG: `check_for_new_data` (skips the **whole run** when no data), `make_predictions` (single batch API call)

**Defense 2**
- `training_stats` table + saving the drift baseline (only the promoted model's stats)
- Grafana **Drift/Prediction dashboard**: ≥2 input-feature drift panels + ≥2 prediction-behavior panels + 2 alerts → `ML Alerts`

**Branches:** `feature/db-schema`, `feature/prediction-dag`, `feature/drift-dashboard`

---

## Sai-Prasad — Webapp, Data Tooling & DevOps
**Owns:** `webapp/`, `scripts/`, `docker-compose.yml`, `.github/workflows/`

**Defense 1**
- Streamlit multipage: Prediction page (form + CSV upload), Past Predictions page (source + date filters)
- `split_dataset.py` (exactly 10 rows/file) + `inject_errors.py` (≥7 error types)
- `docker-compose.yml` — healthchecks, `depends_on: service_healthy`, named volumes
- CI pipeline (flake8 + pytest as **separate** steps); set up the Git branch structure

**Defense 2**
- CD pipeline — auto GitHub Release (semver) on merge to `main`
- Shared **Teams webhook** helper (consumed by Marwane's ingestion alerts + Grafana alerts)

**Branches:** `feature/streamlit-ui`, `feature/data-scripts`, `feature/docker-compose`, `feature/ci`, `feature/cd`

---

## Shared by everyone (no single owner)
- **Git discipline:** PRs into `develop`, squash-merge, delete merged branches, `develop`→`main` only before defenses.
- **Docker & Airflow Q&A:** every member must be able to answer (covered in class).
- **Tests:** each member writes unit tests for their own components.
- **README:** keep setup/run instructions current (required for grading).

## Defense slide 2 ("who did what")
List **only the current defense's** tasks per member, from the sections above.
