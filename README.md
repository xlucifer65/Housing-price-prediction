# House Prices — Data Science in Production (DSP)

End-to-end MLOps application for the EPITA DSP project, built around the Kaggle
[House Prices: Advanced Regression Techniques](https://www.kaggle.com/c/house-prices-advanced-regression-techniques)
dataset (tabular regression, target = `SalePrice`, metric = RMSE).

> **Status: Defense 1 complete.** All Defense 1 components are implemented (not
> stubbed): FastAPI + Streamlit + PostgreSQL, ingestion DAG with real Great
> Expectations validation + PostgresHook stats + Teams alerts, and the
> prediction DAG. Defense 2 (MLflow training/registry, Grafana dashboards,
> CD release automation) is tracked separately — see "What's left to implement".

## Use case

Predict a house's `SalePrice` from a **curated subset** of the 80 Kaggle features
(10 numeric + 5 categorical — see `scripts/features.py`). The full dataset is
deliberately trimmed to keep the model under ~1h of effort and focus on MLOps.

## Architecture

| Service | Tech | Port | Defense |
|---------|------|------|---------|
| `webapp` | Streamlit (multipage) | 8501 | 1 |
| `api` | FastAPI + SQLAlchemy | 8000 | 1 |
| `db` | PostgreSQL (app DB + `airflow` DB) | 5432 | 1 |
| `airflow-*` | Airflow 3.x (ingestion + prediction DAGs) | 8080 | 1 |
| `mlflow` | MLflow registry | 5000 | 2 |
| `grafana` | Monitoring dashboards | 3000 | 2 |
| `nginx` | Serves GX Data Docs | 8081 | 2 |

The webapp talks **only** to the API — never to the model or DB directly.

## Project layout

```
.
├── docker-compose.yml          # one file, all services
├── .env.example                # copy to .env
├── scripts/
│   ├── features.py             # curated feature contract (source of truth)
│   ├── split_dataset.py        # split into N files of exactly 10 rows
│   └── inject_errors.py        # inject 8 error types (spec needs >= 7)
├── model_service/              # FastAPI app (app/) + unit tests
├── webapp/                     # Streamlit multipage app
├── dags/                       # ingestion / prediction / training DAGs + pure utils
├── training/train_baseline.py  # trains the Defense-1 joblib model
├── tests/                      # DAG-utils unit tests (CI)
├── db/init/                    # creates the separate 'airflow' database
├── gx/                         # Great Expectations (Defense 1 — see gx/README.md)
├── grafana/provisioning/       # datasource + dashboard provisioning (Defense 2)
└── nginx/                      # serves Data Docs (Defense 2)
```

## Quick start

```bash
# 0a. get the dataset (NOT committed — download from Kaggle once)
#     https://www.kaggle.com/c/house-prices-advanced-regression-techniques/data
#     or with the Kaggle CLI:
pip install kaggle   # place your kaggle.json token in ~/.kaggle/
kaggle competitions download -c house-prices-advanced-regression-techniques
unzip house-prices-advanced-regression-techniques.zip \
  -d ~/Downloads/house-prices-advanced-regression-techniques
#     you only need train.csv; adjust the paths below if you saved it elsewhere.

# 0b. config
cp .env.example .env

# 1. train the baseline model (writes the joblib the API loads at startup)
pip install -r model_service/requirements.txt
python training/train_baseline.py \
  --input ~/Downloads/house-prices-advanced-regression-techniques/train.csv \
  --output model_service/app/artifacts/model.joblib

# 2. generate ingestion files (exactly 10 rows each)
python scripts/split_dataset.py \
  --input ~/Downloads/house-prices-advanced-regression-techniques/train.csv \
  --out data/raw_data --num-files 30

# 3. launch everything
docker compose up --build
```

Then open:
- Streamlit UI → http://localhost:8501
- API docs → http://localhost:8000/docs
- Airflow → http://localhost:8080 (SimpleAuthManager, `AIRFLOW__CORE__SIMPLE_AUTH_MANAGER_ALL_ADMINS=true` — check the `airflow-apiserver` container logs on first boot for the generated login if prompted)
- Grafana → http://localhost:3000 (admin / admin)

## Generating corrupted data (to demo validation)

```bash
# make a 10-row clean file first, then corrupt it
python scripts/inject_errors.py --input some_clean_batch.csv \
  --output data/raw_data/dirty_batch.csv --prob 0.3
```

## CI / CD

- **CI** (`.github/workflows/ci.yml`) — on PRs to `develop`: `flake8` then `pytest` (separate steps).
- **CD** (`.github/workflows/cd.yml`) — on merge to `main`: auto GitHub Release (Defense 2).

Run checks locally:

```bash
pip install -r requirements-dev.txt
flake8 .
pytest -q
```

## What's left to implement (Defense 2)

- **MLflow** training + registry + `@champion` promotion (`dags/training_dag.py`)
- **Grafana** dashboards (data-quality + drift/prediction panels) + alerts
- Wire `/reload-model` to the MLflow registry (logic is in `model_service/app/ml.py`)
- **CD**: verify the GitHub Release workflow (`.github/workflows/cd.yml`) on a real merge to `main`

## Git workflow (per spec)

`main` (defenses only) ← PR ← `develop` ← PR ← `feature/*`. Squash-merge, delete
feature branches after merge. Repo must be **private**; add `alaabakhti` as collaborator.
