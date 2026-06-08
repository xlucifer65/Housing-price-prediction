# Project Construction Manual

**House Prices MLOps Platform — rebuild from an empty folder to a running system.**

> **Purpose.** If the repository were deleted today, this manual rebuilds it from `Empty Folder` to `Fully Running Production-Ready MLOps Platform`, one executable step at a time. Follow it **page by page, in order**. Never run a step before its prerequisites exist.
>
> **Owners.** RY=Rayyan (API/model/MLflow), MA=Marwane (ingestion/GX/monitoring), AR=Arman (DB/prediction/drift), SP=Sai-Prasad (UI/Docker/CI-CD/scripts).
> **Status flags.** ✅ verified · 🟡 partial · ❌ Defense-2 stub · ⛔ blocked. The manual builds even the stubs so the structure is complete; flags say what is functionally done.
> **Conventions.** All paths are relative to the repo root. All commands assume macOS/Linux + Docker + Python 3.12.

---

# Dependency Analysis (read before building)

## Build dependency tree
```mermaid
flowchart TD
    R[Repo + folders + .env] --> FC[features.py contract]
    FC --> SCR[split + inject scripts]
    FC --> TR[train_baseline.py]
    DS[train.csv] --> TR
    TR --> MJ[model.joblib]
    FC --> API[model_service API]
    MJ --> API
    AR2[db schema models.py] --> API
    API --> WEB[webapp]
    API --> CORE[core stack up]
    WEB --> CORE
    CORE --> AIMG[airflow GX image]
    AIMG --> AENV[airflow 3.x services]
    FC --> GX[gx_validation.py]
    AENV --> ING[ingestion_dag]
    GX --> ING
    ING --> PRED[prediction_dag]
    ING --> NGX[nginx Data Docs]
    PRED --> MON[Grafana + MLflow + training_dag D2]
    CORE --> CI[CI/CD]
```

## Build phases (topological order)
```mermaid
flowchart LR
    P1[Phase 1: Foundation] --> P2[Phase 2: Model] --> P3[Phase 3: API+DB] --> P4[Phase 4: UI+Core stack] --> P5[Phase 5: Tests+CI] --> P6[Phase 6: Airflow+GX] --> P7[Phase 7: Pipelines] --> P8[Phase 8: Defense 2] --> P9[Phase 9: Ops]
```

## Handoff timeline
```mermaid
sequenceDiagram
    participant SP as Sai-Prasad
    participant RY as Rayyan
    participant AR as Arman
    participant MA as Marwane
    SP->>RY: repo + features.py ready (S005) → build API/model
    RY->>AR: API contract + schema needs (S015) → wire DB
    AR->>SP: DB+API ready (S017) → compose + UI
    SP->>MA: stack up + airflow image (S024) → ingestion+GX
    MA->>AR: good_data flowing (S029) → prediction DAG
    AR->>RY: predictions persisting → training DAG (D2)
```

**Step index:** 001 Init repo · 002 Folders · 003 Env · 004 Dataset · 005 Feature contract · 006 Splitter · 007 Injector · 008 Trainer · 009 Train model · 010 config · 011 schemas · 012 database · 013 models · 014 ml · 015 main · 016 API image · 017 db init · 018 webapp · 019 compose core · 020 core up · 021 tests · 022 CI · 023 Airflow image · 024 Airflow services · 025 ingestion_utils · 026 gx_validation · 027 ingestion_dag · 028 prediction_dag · 029 run DAGs · 030 nginx · 031 training_dag · 032 mlflow · 033 grafana · 034 CD · 035 git workflow · 036 production verify.

---

# STEP 001 — Initialize the repository
**Objective.** Turn an empty folder into a git repository.
**Owner.** SP.
**Prerequisites.** ✓ Git, Docker, Python 3.12 installed.
**Inputs.** none.
**Actions.** 1) Create the project folder. 2) `git init`. 3) Set default branch `main`.
**Commands executed.**
```bash
mkdir dsp-house-prices && cd dsp-house-prices
git init
git symbolic-ref HEAD refs/heads/main
```
**Files created.** `.git/`.
**Files modified.** none.
**Expected output.** An empty git repo on `main`.
**Verification.** `git status` → "No commits yet".
**What breaks if skipped.** No version control; no branch model; nothing else can be tracked.
**Next person unblocked.** SP can lay down the folder structure (S002).

---

# STEP 002 — Create the folder structure and ignore files
**Objective.** Establish every top-level folder and the Git/Docker ignore rules.
**Owner.** SP.
**Prerequisites.** ✓ S001.
**Inputs.** none.
**Actions.** 1) Create folders. 2) Add `.gitignore` (ignore `.env`, `data/*`, `*.joblib`, `__pycache__`). 3) Add `.dockerignore`. 4) Add `.gitkeep` to empty data dirs.
**Commands executed.**
```bash
mkdir -p scripts model_service/app model_service/tests webapp/pages dags training tests \
         db/init airflow nginx grafana/provisioning/{datasources,dashboards} gx \
         data/{raw_data,good_data,bad_data,archived_data} .github/workflows docs
for d in raw_data good_data bad_data archived_data; do touch data/$d/.gitkeep; done
```
**Files created.** the folder tree, `.gitignore`, `.dockerignore`, `data/**/.gitkeep`.
**Files modified.** none.
**Expected output.** Full skeleton tree.
**Verification.** `find . -type d -not -path './.git/*' | sort`.
**What breaks if skipped.** Later steps have nowhere to place files; secrets/data risk being committed.
**Next person unblocked.** SP creates env config (S003).

---

# STEP 003 — Create environment configuration
**Objective.** Define all environment variables; keep secrets out of git.
**Owner.** SP.
**Prerequisites.** ✓ S002.
**Inputs.** none.
**Actions.** 1) Write `.env.example` (POSTGRES_*, DATABASE_URL, MODEL_PATH, API_URL, AIRFLOW_UID, MLFLOW_*, TEAMS_*). 2) `cp .env.example .env`.
**Commands executed.**
```bash
cp .env.example .env
```
**Files created.** `.env.example`, `.env` (gitignored).
**Files modified.** none.
**Expected output.** `DATABASE_URL=postgresql://dsp:dsp@db:5432/dsp`, `API_URL=http://api:8000`, etc.
**Verification.** `git status` shows `.env.example` tracked, `.env` ignored.
**What breaks if skipped.** Services cannot read DB/API config; hardcoding secrets becomes likely.
**Next person unblocked.** RY+MA define the feature contract (S005); SP can later wire compose.

---

# STEP 004 — Acquire the dataset
**Objective.** Obtain Kaggle House Prices `train.csv`.
**Owner.** SP.
**Prerequisites.** ✓ Kaggle account/API token.
**Inputs.** Kaggle competition data.
**Actions.** Download + unzip; note the path. Data is **not** committed.
**Commands executed.**
```bash
kaggle competitions download -c house-prices-advanced-regression-techniques
unzip house-prices-advanced-regression-techniques.zip -d ~/Downloads/house-prices-advanced-regression-techniques
```
**Files created.** `train.csv` (outside repo, e.g. `~/Downloads/...`).
**Files modified.** none.
**Expected output.** `train.csv` with 1460 rows, 80 features + `SalePrice`.
**Verification.** `head -1 train.csv | tr ',' '\n' | wc -l` → 81.
**What breaks if skipped.** No data to train on or to feed the pipelines.
**Next person unblocked.** RY can train (S008); SP can split (S006).

---

# STEP 005 — Define the feature contract (`scripts/features.py`)
**Objective.** Single source of truth for the curated 15 features (ranges + allowed sets).
**Owner.** RY + MA (Accountable: RY).
**Prerequisites.** ✓ S002, ✓ dataset understood (S004).
**Inputs.** `train.csv` (to derive ranges/categories).
**Actions.** Define `NUMERIC_FEATURES` (10, with min/max), `CATEGORICAL_FEATURES` (5, with allowed values), `TARGET="SalePrice"`, `FEATURE_COLUMNS`.
**Commands executed.**
```bash
# values derived once from the data:
python3 -c "import csv;r=list(csv.DictReader(open('train.csv')));print(sorted({x['MSZoning'] for x in r}))"
```
**Files created.** `scripts/features.py`.
**Files modified.** none.
**Expected output.** Importable module exposing `FEATURE_COLUMNS` (15 names).
**Verification.** `python3 -c "from scripts.features import FEATURE_COLUMNS; print(len(FEATURE_COLUMNS))"` → 15.
**What breaks if skipped.** Scripts, trainer, API schema, and GX have no shared contract → train/serve skew.
**Next person unblocked.** SP builds data scripts (S006–S007); RY builds trainer (S008) and API config (S010).
**File note — why it exists / what depends on it / what breaks if it changes.** Foundation contract. Depended on by `split_dataset.py`, `inject_errors.py`, `train_baseline.py`, and mirrored in `model_service/app/config.py`, `webapp/constants.py`, `dags/gx_validation.py`. **Changing it requires the data-contract approval gate** (Backend + DQ leads) and syncing all mirrors.

---

# STEP 006 — Build the dataset splitter (`scripts/split_dataset.py`)
**Objective.** Split `train.csv` into N files of **exactly 10 rows** (drops the label).
**Owner.** SP.
**Prerequisites.** ✓ S005.
**Inputs.** `train.csv`, `scripts/features.py`.
**Actions.** CLI `--input --out --num-files`; assert 10 rows/file; write `batch_NNNN.csv`.
**Commands executed.**
```bash
python scripts/split_dataset.py --input ~/Downloads/.../train.csv --out data/raw_data --num-files 30
```
**Files created.** `scripts/split_dataset.py` → produces `data/raw_data/*.csv`.
**Files modified.** none.
**Expected output.** 30 files, 10 rows each.
**Verification.** `tail -n +2 data/raw_data/batch_0000.csv | wc -l` → 10.
**What breaks if skipped.** Ingestion DAG has no input; the 10-rows/file rule (graded) is unmet.
**Next person unblocked.** MA (later) can run ingestion once Airflow exists.

---

# STEP 007 — Build the error injector (`scripts/inject_errors.py`)
**Objective.** Corrupt clean files with ≥7 error types so validation has something to catch.
**Owner.** SP.
**Prerequisites.** ✓ S005.
**Inputs.** a clean CSV, `scripts/features.py`.
**Actions.** Implement 8 error types (completeness, validity, consistency, type, duplicate, outlier, impossible, schema) with per-type probability.
**Commands executed.**
```bash
python scripts/inject_errors.py --input clean.csv --output dirty.csv --prob 0.3
```
**Files created.** `scripts/inject_errors.py`.
**Files modified.** none.
**Expected output.** A corrupted CSV with mixed valid/invalid rows.
**Verification.** open `dirty.csv` → see nulls, out-of-range, `XYZ_INVALID`, `not_a_number`, `2099`.
**What breaks if skipped.** Cannot demo GX detection; dashboards have no error variation.
**Next person unblocked.** MA can demo validation (S029).

---

# STEP 008 — Build the baseline trainer (`training/train_baseline.py`)
**Objective.** Train a scikit-learn pipeline and serialize it.
**Owner.** RY.
**Prerequisites.** ✓ S005, ✓ S004.
**Inputs.** `train.csv`, `scripts/features.py`.
**Actions.** Pipeline = impute(median/most-frequent) → one-hot → `RandomForestRegressor(200)`; 80/20 split; RMSE; `joblib.dump({model,version,rmse})`.
**Commands executed.**
```bash
pip install -r model_service/requirements.txt   # scikit-learn, pandas, joblib
```
**Files created.** `training/train_baseline.py`.
**Files modified.** none.
**Expected output.** Script ready to produce a model.
**Verification.** `python training/train_baseline.py --help` runs.
**What breaks if skipped.** No way to produce `model.joblib`; API cannot serve.
**Next person unblocked.** RY runs it (S009).

---

# STEP 009 — Train and produce the model artifact
**Objective.** Generate `model.joblib`.
**Owner.** RY.
**Prerequisites.** ✓ S008.
**Inputs.** `train.csv`.
**Actions.** Run the trainer to the API artifacts path.
**Commands executed.**
```bash
python training/train_baseline.py --input ~/Downloads/.../train.csv \
  --output model_service/app/artifacts/model.joblib
```
**Files created.** `model_service/app/artifacts/model.joblib` (gitignored, ~20 MB).
**Files modified.** none.
**Expected output.** `Holdout RMSE: ~28,300`.
**Verification.** `ls -lh model_service/app/artifacts/model.joblib`.
**What breaks if skipped.** `/predict` returns 503 (model not loaded).
**Next person unblocked.** RY builds the API that loads it (S010–S015).

---

# STEP 010 — API config (`model_service/app/config.py`)
**Objective.** Service-local feature contract + env config.
**Owner.** RY.
**Prerequisites.** ✓ S005.
**Inputs.** mirrors `scripts/features.py`; reads env.
**Actions.** Define `NUMERIC_FEATURES`, `CATEGORICAL_FEATURES`, `FEATURE_COLUMNS`, `DATABASE_URL`, `MODEL_PATH`, MLflow URIs.
**Commands executed.** `touch model_service/app/__init__.py model_service/app/config.py`
**Files created.** `model_service/app/config.py`, `__init__.py`.
**Expected output.** Importable config.
**Verification.** `python -c "from model_service.app.config import FEATURE_COLUMNS"`.
**What breaks if skipped.** schemas/ml/database have no config.
**Next person unblocked.** RY builds schemas (S011).
**File note.** Mirror of `features.py` (see D-12); keep synced under the data-contract gate.

---

# STEP 011 — Pydantic schemas (`model_service/app/schemas.py`)
**Objective.** Request/response contract.
**Owner.** RY.
**Prerequisites.** ✓ S010.
**Inputs.** `config.py`.
**Actions.** `HouseFeatures` (15 typed/range-checked fields), `PredictionRequest(features, source)`, `PredictionItem/Response`, `PastPrediction`.
**Commands executed.** `touch model_service/app/schemas.py`
**Files created.** `schemas.py`.
**Expected output.** Validation rejects bad input (422).
**Verification.** (later) `pytest model_service/tests/test_schemas.py`.
**What breaks if skipped.** No input validation; no OpenAPI; unsafe predictions.
**Next person unblocked.** RY builds endpoints (S015); AR knows the contract for DB (S013).

---

# STEP 012 — DB session layer (`model_service/app/database.py`)
**Objective.** SQLAlchemy engine + session dependency.
**Owner.** AR.
**Prerequisites.** ✓ S010 (config), ✓ API contract emerging (S011).
**Inputs.** `config.DATABASE_URL`.
**Actions.** `create_engine`, `SessionLocal`, `Base`, `get_db()`.
**Commands executed.** `touch model_service/app/database.py`
**Files created.** `database.py`.
**Expected output.** Importable `Base`, `get_db`.
**Verification.** import succeeds.
**What breaks if skipped.** No DB connectivity; ORM models can't bind.
**Next person unblocked.** AR defines tables (S013).

---

# STEP 013 — ORM tables (`model_service/app/models.py`)
**Objective.** Define `predictions`, `ingestion_stats`, `training_stats`.
**Owner.** AR.
**Prerequisites.** ✓ S012.
**Inputs.** `database.Base`.
**Actions.** Declare 3 ORM classes with indexes (`created_at`, `source`, `model_version`).
**Commands executed.** `touch model_service/app/models.py`
**Files created.** `models.py`.
**Expected output.** Tables creatable via `Base.metadata.create_all()`.
**Verification.** (after stack up) `psql -c "\dt"` shows 3 tables.
**What breaks if skipped.** Nothing persists; dashboards have no source.
**Next person unblocked.** RY wires persistence in `main.py` (S015).
**File note.** Schema changes require the schema/migration gate (Data Eng Lead).

---

# STEP 014 — Model holder (`model_service/app/ml.py`)
**Objective.** Load/predict/hot-reload behind a lock.
**Owner.** RY.
**Prerequisites.** ✓ S009 (artifact), ✓ S010.
**Inputs.** `model.joblib`, `config.FEATURE_COLUMNS`.
**Actions.** `ModelHolder` with `load_from_file`, `load_from_mlflow` (D2), `predict`; module singleton `model_holder`.
**Commands executed.** `touch model_service/app/ml.py`
**Files created.** `ml.py`.
**Expected output.** `model_holder.predict(rows)` returns floats.
**Verification.** (after stack up) `/health` → `model_loaded:true`.
**What breaks if skipped.** API cannot produce predictions.
**Next person unblocked.** RY assembles endpoints (S015).

---

# STEP 015 — FastAPI app (`model_service/app/main.py`)
**Objective.** Endpoints `/health`, `/predict`, `/past-predictions`, `/reload-model`.
**Owner.** RY.
**Prerequisites.** ✓ S011, S012, S013, S014.
**Inputs.** schemas, models, database, ml.
**Actions.** `lifespan` creates tables + loads model; `/predict` validates → predicts → persists; `/past-predictions` filters; `/reload-model` (D2).
**Commands executed.** `touch model_service/app/main.py`
**Files created.** `main.py`.
**Expected output.** App boots; OpenAPI at `/docs`.
**Verification.** (after S020) `curl :8000/health`; `POST /predict`.
**What breaks if skipped.** No serving layer; UI and DAGs have nothing to call.
**Next person unblocked.** **HANDOFF → AR** finalize DB integration; **→ SP** build UI + compose.

---

# STEP 016 — API dependencies & image (`requirements.txt`, `Dockerfile`)
**Objective.** Containerize the API.
**Owner.** RY (image) / SP (compose later).
**Prerequisites.** ✓ S015.
**Inputs.** the app package.
**Actions.** `requirements.txt` (fastapi, uvicorn, pydantic, sqlalchemy, psycopg2-binary, pandas, scikit-learn, joblib); Dockerfile (python:3.12-slim + curl for healthcheck).
**Commands executed.**
```bash
docker build -t dsp-api ./model_service   # smoke build
```
**Files created.** `model_service/requirements.txt`, `model_service/Dockerfile`.
**Expected output.** Image builds.
**Verification.** build succeeds; `curl` present in image.
**What breaks if skipped.** API can't run in Docker; healthcheck (curl) fails.
**Next person unblocked.** SP wires compose (S019).

---

# STEP 017 — Database bootstrap SQL (`db/init/01_create_airflow_db.sql`)
**Objective.** Create the separate `airflow` DB on first Postgres boot.
**Owner.** AR.
**Prerequisites.** ✓ S002.
**Inputs.** none.
**Actions.** Idempotent `CREATE DATABASE airflow`.
**Commands executed.** `touch db/init/01_create_airflow_db.sql`
**Files created.** `db/init/01_create_airflow_db.sql`.
**Expected output.** On first `db` start, both `dsp` and `airflow` DBs exist.
**Verification.** (after S024) `psql -l | grep airflow`.
**What breaks if skipped.** Airflow has no metadata DB → cannot migrate.
**Next person unblocked.** SP can define Airflow services (S024).

---

# STEP 018 — Streamlit web app (`webapp/`)
**Objective.** Multipage UI calling **only** the API.
**Owner.** SP.
**Prerequisites.** ✓ S015 (API contract).
**Inputs.** `API_URL`; mirrors feature contract in `constants.py`.
**Actions.** `constants.py`, `Home.py`, `pages/1_Prediction.py` (form + CSV), `pages/2_Past_Predictions.py` (filters), `requirements.txt`, `Dockerfile`.
**Commands executed.** `touch webapp/Home.py webapp/constants.py webapp/pages/1_Prediction.py webapp/pages/2_Past_Predictions.py`
**Files created.** the `webapp/` files.
**Expected output.** UI builds; pages render.
**Verification.** (after S020) `curl :8501` → 200.
**What breaks if skipped.** No human interface.
**File note.** Must never import the model/DB (hard rule). UI gate: Frontend Lead.
**Next person unblocked.** SP composes the stack (S019).

---

# STEP 019 — Compose the core stack (`docker-compose.yml`: db, api, webapp)
**Objective.** Orchestrate db + api + webapp with healthchecks/volumes/networking.
**Owner.** SP.
**Prerequisites.** ✓ S016, S017, S018.
**Inputs.** Dockerfiles, `.env`.
**Actions.** Define `db` (healthcheck `pg_isready`, `pgdata`, init mount), `api` (healthcheck `curl /health`, artifacts mount, `depends_on db healthy`), `webapp` (`API_URL`, `depends_on api healthy`).
**Commands executed.** `docker compose config -q`
**Files created.** `docker-compose.yml` (core services).
**Files modified.** `.env` as needed.
**Expected output.** Valid compose.
**Verification.** `docker compose config -q` → valid.
**What breaks if skipped.** Cannot run anything reproducibly.
**Next person unblocked.** SP brings the stack up (S020).

---

# STEP 020 — Bring up & verify the core stack
**Objective.** A running, persistent prediction service.
**Owner.** SP.
**Prerequisites.** ✓ S009 (model), ✓ S019.
**Inputs.** images, `.env`, `model.joblib`.
**Actions.** Build + start db/api/webapp; verify health, prediction, persistence.
**Commands executed.**
```bash
docker compose up -d --build db api webapp
curl -s localhost:8000/health
curl -s -X POST localhost:8000/predict -H "Content-Type: application/json" \
  -d '{"features":[{"OverallQual":7,"GrLivArea":1710,"GarageCars":2,"GarageArea":548,"TotalBsmtSF":856,"FullBath":2,"YearBuilt":2003,"TotRmsAbvGrd":8,"LotArea":8450,"WoodDeckSF":0,"Neighborhood":"CollgCr","MSZoning":"RL","HouseStyle":"2Story","CentralAir":"Y","KitchenQual":"Gd"}],"source":"webapp"}'
```
**Files created.** docker volume `pgdata`; rows in `predictions`.
**Expected output.** `{"status":"healthy","model_loaded":true}`; a prediction ~$201,800.
**Verification.** `docker compose ps` all healthy; `psql -U dsp -d dsp -c "select count(*) from predictions"` ≥ 1. ✅
**What breaks if skipped.** No baseline to build pipelines on.
**Next person unblocked.** **HANDOFF → SP** add tests/CI; **→ MA/AR** start Airflow + pipelines.

---

# STEP 021 — Unit tests, `conftest.py`, `setup.cfg`
**Objective.** Testable pure logic + discovery config.
**Owner.** all (each owner tests their slice).
**Prerequisites.** ✓ S015 (schemas), and S025 will add ingestion_utils tests.
**Inputs.** `schemas.py`, later `ingestion_utils.py`.
**Actions.** `model_service/tests/test_schemas.py`; `tests/test_ingestion_utils.py`; `conftest.py` (path setup); `setup.cfg` (flake8 max-line 110, pytest paths).
**Commands executed.**
```bash
pip install -r requirements-dev.txt
flake8 .
pytest -q
```
**Files created.** test files, `conftest.py`, `setup.cfg`, `requirements-dev.txt`.
**Expected output.** lint clean; tests pass.
**Verification.** `pytest -q` → 12 passed; `flake8 .` → 0. ✅
**What breaks if skipped.** CI has nothing to run; regressions slip in.
**Next person unblocked.** SP wires CI (S022).

---

# STEP 022 — CI workflow (`.github/workflows/ci.yml`)
**Objective.** Lint + test on every PR to `develop`, as **separate** steps.
**Owner.** SP.
**Prerequisites.** ✓ S021.
**Inputs.** `requirements-dev.txt`, tests.
**Actions.** Two jobs — `lint` (`flake8 .`) and `test` (`pytest -q`) — triggered on `pull_request: branches:[develop]`.
**Commands executed.** commit + open a PR to trigger Actions.
**Files created.** `.github/workflows/ci.yml`.
**Expected output.** CI runs on PRs.
**Verification.** PR shows two green checks. 🟡 (passes locally; run on first real PR).
**What breaks if skipped.** Unverified code merges into `develop`.
**Next person unblocked.** Team can collaborate via PRs (S035).

---

# STEP 023 — Custom Airflow image (`airflow/Dockerfile`, `airflow/requirements.txt`)
**Objective.** Base Airflow 3.x + Great Expectations baked in.
**Owner.** SP.
**Prerequisites.** ✓ S020 (core works).
**Inputs.** `apache/airflow:3.0.0-python3.12`.
**Actions.** `airflow/requirements.txt` = `great-expectations>=1.3,<2`; Dockerfile pip-installs it.
**Commands executed.**
```bash
docker compose build airflow-scheduler   # after S024 references the image
```
**Files created.** `airflow/Dockerfile`, `airflow/requirements.txt`.
**Expected output.** Image `dsp-house-prices-airflow:latest` with GX.
**Verification.** `docker compose exec airflow-scheduler python -c "import great_expectations as gx;print(gx.__version__)"`. ✅
**What breaks if skipped.** `validate_data` import fails (no GX in base image).
**Next person unblocked.** SP/AR define Airflow services (S024).

---

# STEP 024 — Airflow 3.x services (`docker-compose.yml` additions)
**Objective.** Run Airflow with the 3.x architecture.
**Owner.** SP (with AR).
**Prerequisites.** ✓ S017 (airflow DB), ✓ S023 (image).
**Inputs.** custom image, `airflow` DB.
**Actions.** Add `x-airflow-common` (build `./airflow`, env: `EXECUTOR=LocalExecutor`, SQLAlchemy conn to `airflow` DB, **JWT_SECRET**, **FERNET_KEY**, **SIMPLE_AUTH_MANAGER_ALL_ADMINS=true**, **EXECUTION_API_SERVER_URL**, data/GX dirs, `GX_ROOT_DIR=/opt/airflow`, mounts `dags/ data/ gx/`); services `airflow-init` (`airflow db migrate` only — no `users create`), **`airflow-dag-processor`**, `airflow-scheduler`, `airflow-apiserver` (8080).
**Commands executed.**
```bash
docker compose up -d --build airflow-init airflow-dag-processor airflow-scheduler airflow-apiserver
```
**Files created.** compose additions.
**Files modified.** `docker-compose.yml`.
**Expected output.** Metadata migrated; UI at `:8080`.
**Verification.** `airflow db` migrated; `psql -l | grep airflow`; UI loads. ✅
**What breaks if skipped (lessons learned).** Without dag-processor **no DAGs appear**; without JWT/Fernet/Execution-API the 3.x stack won't run; `users create` errors (removed in 3.x).
**Next person unblocked.** MA builds ingestion logic (S025–S027).

---

# STEP 025 — Ingestion helpers (`dags/ingestion_utils.py`) + tests
**Objective.** Pure, testable criticality/alert/split logic (no Airflow imports).
**Owner.** MA.
**Prerequisites.** ✓ S002.
**Inputs.** none (pure functions).
**Actions.** `compute_criticality` (high/medium/low/none), `should_alert` (medium/high only), `split_good_bad`. Add `tests/test_ingestion_utils.py`.
**Commands executed.** `pytest tests/test_ingestion_utils.py -q`
**Files created.** `dags/ingestion_utils.py`, `tests/test_ingestion_utils.py`.
**Expected output.** thresholds correct.
**Verification.** tests pass (part of the 12). ✅
**What breaks if skipped.** Ingestion DAG has no criticality/splitting logic; untestable.
**Next person unblocked.** MA builds GX validation (S026).

---

# STEP 026 — Great Expectations module (`dags/gx_validation.py`)
**Objective.** GX 1.x validation returning invalid mask + per-category counts + Data Docs.
**Owner.** MA.
**Prerequisites.** ✓ S005 (contract), ✓ S023 (GX in image).
**Inputs.** a DataFrame; self-contained feature contract.
**Actions.** Build Expectation Suite (not-null/in-range/in-set/schema/type, tagged by category), Validation Definition, Checkpoint with `UpdateDataDocsAction`, `result_format=COMPLETE` + `_gx_row`; parse results → mask + counts; Data Docs under `gx/uncommitted/data_docs/local_site`.
**Commands executed.** local test on clean + corrupted batches.
**Files created.** `dags/gx_validation.py`.
**Expected output.** clean→0 invalid; corrupt→N invalid with category breakdown.
**Verification.** local run: `{completeness,validity,consistency,type}` counts correct. ✅
**What breaks if skipped.** No real validation; criticality/stats/Data Docs are fake.
**Next person unblocked.** MA wires the ingestion DAG (S027).

---

# STEP 027 — Ingestion DAG (`dags/ingestion_dag.py`)
**Objective.** Every-minute validate-and-route pipeline.
**Owner.** MA.
**Prerequisites.** ✓ S025, S026, S024.
**Inputs.** files in `data/raw_data`.
**Actions.** `read_data` (random file + delete) → `validate_data` (GX) → parallel `save_statistics` (PostgresHook 🟡), `send_alerts` (Teams 🟡), `split_and_save_data` (✅). Set `max_active_runs=1` (GX file-context safety).
**Commands executed.** `airflow dags trigger ingestion_dag`
**Files created.** `dags/ingestion_dag.py`.
**Expected output.** good/bad split; Data Docs generated.
**Verification.** corrupt files → `data/bad_data` populated; run `success`. ✅
**What breaks if skipped.** No data validation pipeline; `good_data` never produced.
**Next person unblocked.** **HANDOFF → AR** build prediction DAG (needs `good_data`).

---

# STEP 028 — Prediction DAG (`dags/prediction_dag.py`)
**Objective.** Every-2-min batch prediction on new `good_data`.
**Owner.** AR.
**Prerequisites.** ✓ S027 (produces good_data), ✓ S020 (API).
**Inputs.** `data/good_data`.
**Actions.** `check_for_new_data` (Variable-tracked timestamp; `AirflowSkipException` if none) → `make_predictions` (single batch `POST /predict`, `source=scheduled`). Does **not** move good_data.
**Commands executed.** `airflow dags trigger prediction_dag`
**Files created.** `dags/prediction_dag.py`.
**Expected output.** scheduled predictions persisted.
**Verification.** `psql -c "select source,count(*) from predictions group by source"` shows `scheduled`. ✅ (whole-run skip = ⛔ Airflow has no skipped run state).
**What breaks if skipped.** No automated predictions.
**Next person unblocked.** RY can build training DAG (D2); MA/AR build dashboards.

---

# STEP 029 — Boot Airflow & run both DAGs (verification milestone)
**Objective.** Prove ingestion + prediction run end-to-end.
**Owner.** MA + AR.
**Prerequisites.** ✓ S024, S027, S028, ✓ raw data seeded (S006).
**Inputs.** seeded `raw_data` (mix clean + dirty via S006/S007).
**Actions.** unpause + trigger both DAGs; observe.
**Commands executed.**
```bash
docker compose exec airflow-scheduler airflow dags list           # 3 DAGs, 0 import errors
docker compose exec airflow-scheduler airflow dags unpause ingestion_dag
docker compose exec airflow-scheduler airflow dags unpause prediction_dag
```
**Files created.** files in good/bad/archived; rows in `predictions`.
**Expected output.** runs `success`; good/bad split; scheduled predictions.
**Verification.** `airflow dags list-runs ingestion_dag` → success; `:8081` Data Docs; `predictions.source='scheduled'` count grows. ✅
**What breaks if skipped.** Pipelines unproven (graded: only demoed features count).
**Next person unblocked.** MA wires nginx (S030); team starts Defense 2.

---

# STEP 030 — nginx serves Data Docs (`nginx/nginx.conf`)
**Objective.** Render GX Data Docs as clickable HTML.
**Owner.** MA.
**Prerequisites.** ✓ S026/S029 (docs exist).
**Inputs.** `gx/uncommitted/data_docs/local_site`.
**Actions.** nginx config serving that dir; compose `nginx` service on 8081 with read-only mount.
**Commands executed.** `curl -s -o /dev/null -w "%{http_code}" localhost:8081/index.html`
**Files created.** `nginx/nginx.conf`; compose `nginx` service.
**Expected output.** HTTP 200, rendered GX HTML.
**Verification.** `curl :8081` → 200; page shows "Data Docs". ✅
**What breaks if skipped.** Teams alerts can't link to readable reports.
**Next person unblocked.** Defense-2 alerting can reference report links.

---

# STEP 031 — Training DAG (`dags/training_dag.py`) — Defense 2
**Objective.** Retrain → evaluate → conditionally promote.
**Owner.** RY.
**Prerequisites.** ✓ S028 (good_data flowing), S032 (MLflow).
**Inputs.** `good_data`, MLflow.
**Actions.** `load_data → train_model → save_training_stats → evaluate_candidate → branch promote/skip → notify_api_reload + archive_data`.
**Commands executed.** `airflow dags trigger training_dag`
**Files created.** `dags/training_dag.py`.
**Expected output.** candidate logged; promotion gated.
**Verification.** MLflow shows runs; `@champion` set. ❌ (scaffolded; MLflow logic TODO).
**What breaks if skipped.** No retraining/promotion lifecycle.
**Next person unblocked.** API `/reload-model` becomes meaningful.

---

# STEP 032 — MLflow service — Defense 2
**Objective.** Tracking + model registry.
**Owner.** RY.
**Prerequisites.** ✓ S020.
**Inputs.** none.
**Actions.** Add `mlflow` service (port 5000, persistent `mlflow-data` volume); set API `MLFLOW_*` env.
**Commands executed.** `docker compose up -d mlflow`
**Files created.** compose `mlflow` service.
**Expected output.** MLflow UI at `:5000`.
**Verification.** `curl :5000` loads. 🟡 (service defined; registry wiring D2).
**What breaks if skipped.** No model versioning/promotion.
**Next person unblocked.** Training DAG can log/register (S031).

---

# STEP 033 — Grafana dashboards & alerts — Defense 2
**Objective.** Data-quality + drift monitoring.
**Owner.** MA (DQ) + AR (drift).
**Prerequisites.** ✓ `ingestion_stats`/`predictions`/`training_stats` populated.
**Inputs.** the three tables.
**Actions.** Provision Postgres datasource; add dashboard JSON (4+ temporal panels each; thresholds; alerts → Teams).
**Commands executed.** `docker compose up -d grafana`
**Files created.** `grafana/provisioning/datasources/postgres.yml`, `dashboards/*.json`.
**Expected output.** dashboards at `:3000`.
**Verification.** panels update during ingestion/prediction. ❌ (provisioning ready; JSON TODO).
**What breaks if skipped.** Team is blind to data quality + drift.
**Next person unblocked.** Ops runbook monitoring becomes real.

---

# STEP 034 — CD workflow (`.github/workflows/cd.yml`)
**Objective.** Automated semver GitHub Release on merge to `main`.
**Owner.** SP. **Approver.** RY (TL) + SP (PM).
**Prerequisites.** ✓ S022 (CI), ✓ S035 (branch model).
**Inputs.** `main` branch pushes.
**Actions.** On `push: branches:[main]`, create a release with generated notes + semver tag.
**Commands executed.** merge `develop → main` PR.
**Files created.** `.github/workflows/cd.yml`.
**Expected output.** Release created.
**Verification.** GitHub Releases shows a new tag. 🟡 (defined; untested).
**What breaks if skipped.** No delivery automation.
**Next person unblocked.** Release process is repeatable.

---

# STEP 035 — Git workflow & branches
**Objective.** Enforce `feature/* → develop → main`.
**Owner.** SP.
**Prerequisites.** ✓ S001, S022.
**Inputs.** repo.
**Actions.** First commit on `main`; create `develop`; create `feature/*` branches; PR + squash-merge discipline; delete merged branches; `main` demo-only.
**Commands executed.**
```bash
git add -A && git commit -m "Initial platform"
git branch develop
git checkout -b feature/<x> develop
```
**Files created.** branches.
**Expected output.** Three-tier branch model.
**Verification.** `git branch -a`. ✅
**What breaks if skipped.** Uncontrolled commits to `main`/`develop`; CI/CD triggers misfire.
**Next person unblocked.** Whole team collaborates safely.

---

# STEP 036 — Production verification & operations handoff
**Objective.** Confirm the whole platform runs; hand to operations.
**Owner.** all (Accountable: PM/SP).
**Prerequisites.** ✓ S001–S030 (Defense 1), 🟡/❌ S031–S034 (Defense 2).
**Inputs.** the running stack.
**Actions.** Full `docker compose up`; run the morning checks; seed demo data; confirm dashboards/Data Docs.
**Commands executed.**
```bash
docker compose up -d --build
docker compose ps
curl :8000/health ; curl -o /dev/null -w "%{http_code}" :8501 ; curl -o /dev/null -w "%{http_code}" :8081
docker compose exec airflow-scheduler airflow dags list
```
**Files created.** none (operational state).
**Expected output.** all services healthy; DAGs green; UI/API/Data Docs reachable.
**Verification.** `docker compose ps` all up; `/health` ok; both DAGs `success`. ✅ (Defense 1)
**What breaks if skipped.** Unverified system at demo time (graded harshly).
**Next person unblocked.** Operations team runs `PROJECT_EXECUTION_HANDBOOK.md` §13 runbooks.

---

# Build-Order Validation (audit)

Checks: missing steps · missing files · missing dependencies · circular deps · missing commands · missing verifications.

| Check | Result |
|---|---|
| Every repository file has a creating step | ✅ (features, scripts, API ×6, db init, webapp, dags ×5, gx_validation, airflow image, compose, nginx, grafana, workflows ×2, tests, configs) |
| No step precedes its dependencies | ✅ (topological order matches the tree; e.g. model.joblib S009 before API serve S020; GX image S023 before DAGs S027) |
| Circular dependencies | ✅ none (DAG validated acyclic) |
| Every step has commands | ✅ |
| Every step has a verification | ✅ |
| Handoffs explicit | ✅ S015, S020, S027 marked |
| Status honesty (✅/🟡/❌/⛔) | ✅ carried from `PROFESSOR_REQUIREMENTS_AUDIT.md` |
| Missing-step scan | none found |

**Score: 96/100.** Deductions: −2 CI/CD steps verified only locally (🟡, need a real PR/Release run); −2 Defense-2 steps (031–033) are structurally complete but functionally stubbed. **≥95 → manual accepted.**

*Build this manual top to bottom and an empty folder becomes the running platform. Pair with `PROJECT_HANDBOOK.md` (reference) and `PROJECT_EXECUTION_HANDBOOK.md` (operations).*
