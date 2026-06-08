# House Prices MLOps Platform — Project Handbook

**A complete engineering handbook for the EPITA "Data Science in Production" group project.**

| | |
|---|---|
| **Project** | House Prices Prediction — End-to-End MLOps Platform |
| **Repository** | `git@github.com:xlucifer65/Housing-price-prediction.git` (private) |
| **Dataset** | Kaggle *House Prices: Advanced Regression Techniques* |
| **ML problem** | Tabular regression — predict `SalePrice` (metric: RMSE) |
| **Team** | Rayyan · Marwane · Arman · Sai-Prasad |
| **Status** | Defense 1 core running; Defense 2 scaffolded |

> **How to read this book.** Every chapter starts in **plain English** ("what is this and why do we care?") and then goes into the **technical detail**. If you have never seen this project, read Chapters 1, 2, and 6 first, then run the system, then come back for the deep chapters.

---

## Table of Contents

1. [Executive Summary](#1-executive-summary)
2. [Complete System Architecture](#2-complete-system-architecture)
3. [Folder-by-Folder Explanation](#3-folder-by-folder-explanation)
4. [File-by-File Documentation](#4-file-by-file-documentation)
5. [End-to-End Workflow](#5-end-to-end-workflow)
6. [Developer Setup Guide](#6-developer-setup-guide)
7. [Git Workflow Guide](#7-git-workflow-guide)
8. [Docker Guide](#8-docker-guide)
9. [Database Guide](#9-database-guide)
10. [API Documentation](#10-api-documentation)
11. [Airflow Documentation](#11-airflow-documentation)
12. [Machine Learning Documentation](#12-machine-learning-documentation)
13. [Monitoring & Observability](#13-monitoring--observability)
14. [Testing Guide](#14-testing-guide)
15. [CI/CD Documentation](#15-cicd-documentation)
16. [Troubleshooting Handbook](#16-troubleshooting-handbook)
17. [Team Ownership Matrix](#17-team-ownership-matrix)
18. [New Developer Onboarding Guide](#18-new-developer-onboarding-guide)
19. [Security & Best Practices](#19-security--best-practices)
20. [Future Improvements](#20-future-improvements)
- [Appendix A — Glossary](#appendix-a--glossary)
- [Appendix B — Project Status & Implementation Maturity](#appendix-b--project-status--implementation-maturity)
- [Appendix C — Documentation Coverage Report](#appendix-c--documentation-coverage-report)
- [Appendix D — Missing Items Report](#appendix-d--missing-items-report)
- [Appendix E — Review Loop Log](#appendix-e--review-loop-log)

---

# 1. Executive Summary

## 1.1 In plain English

Imagine you want to sell your house and you ask: *"How much is it worth?"* Normally you'd ask an estate agent who eyeballs the size, the neighbourhood, the number of bathrooms, the year it was built, and gives you a number. This project does the same thing — automatically, instantly, and consistently — using a **machine learning model** trained on thousands of real house sales.

But a good prediction model is the *easy* 10% of the job. The hard 90% is everything *around* the model that keeps it useful in the real world:

- New data arrives constantly. **Is that data clean?** (No negative house sizes, no typos in the neighbourhood name.)
- The model was trained last month. **Is the world still the same?** (Have house prices drifted? Are the new houses unlike the ones we trained on?)
- The model needs to improve over time. **How do we retrain it safely** without breaking the version customers rely on?
- When something goes wrong at 3 a.m., **how does the team find out and fix it?**

This project is a small but complete **MLOps platform** (MLOps = "Machine Learning Operations") that handles all of that. It is the kind of system real companies build so that a data-science model can run reliably as a product.

## 1.2 What this project does

| Capability | What it means for a user |
|---|---|
| **On-demand prediction** | A user fills a web form (or uploads a CSV) and instantly gets a predicted house price. |
| **Batch / scheduled prediction** | The system automatically predicts on new incoming data every few minutes. |
| **History** | Every prediction is stored and can be browsed by date and source. |
| **Data quality validation** | Incoming data is automatically checked; bad rows are quarantined and alerts are sent. |
| **Automated retraining** | The model is retrained on new data and only promoted to "production" if it is actually better. |
| **Monitoring** | Dashboards show data-quality trends and model drift in near real-time. |

## 1.3 Why it exists

This is the **EPITA "Data Science in Production"** group project. Its educational goal is **not** to build the most accurate model — it is to learn the *operational* tooling around ML: Docker, Airflow, Great Expectations, MLflow, Grafana, FastAPI, PostgreSQL, CI/CD, and a disciplined Git workflow. The dataset is deliberately simple so that the model takes under an hour to build and all the energy goes into the infrastructure.

## 1.4 What business problem it solves

In a real estate or fintech context, the platform answers: *"Given a set of property features, what is its expected market price, and can we trust that answer today?"* It turns a one-off notebook model into a **continuously-served, continuously-validated, continuously-improving service**.

## 1.5 Who uses it

| Persona | How they use the platform |
|---|---|
| **End user / analyst** | Uses the Streamlit web app to get predictions and review history. |
| **Data operations team** | Watches the Great Expectations + Grafana **data-quality** dashboard; reacts to ingestion alerts. |
| **ML engineers / data scientists** | Watch the **drift** dashboard; manage retraining and model promotion via MLflow. |
| **Developers (you)** | Build, run, debug, and extend the system. |

## 1.6 Expected workflow (the 30-second version)

```
A user opens the web app → enters house features → gets a price.
Meanwhile, in the background:
  • new data files are validated every minute,
  • clean data is predicted on every 2 minutes,
  • the model retrains on a schedule and self-promotes if better,
  • dashboards and alerts keep the team informed.
```

## 1.7 The technical explanation

Technically, this is a **micro-service architecture** orchestrated by a single `docker-compose.yml`. A **Streamlit** front-end calls a **FastAPI** back-end over HTTP. FastAPI loads a **scikit-learn** model, serves predictions, and persists them to **PostgreSQL** via **SQLAlchemy**. **Apache Airflow** runs three scheduled pipelines (DAGs) for data ingestion, batch prediction, and model retraining. **Great Expectations** validates incoming data, **MLflow** manages model versions, **Grafana** visualises metrics from PostgreSQL, and **nginx** serves validation reports. **GitHub Actions** provides CI (lint + test) and CD (automated releases).

---

# 2. Complete System Architecture

## 2.1 The big picture (plain English)

Think of the system as a small town:

- The **web app** is the shop front where customers walk in.
- The **API** is the clerk who actually knows how to do the work.
- The **model** is the clerk's expert brain.
- The **database** is the filing cabinet that remembers everything.
- **Airflow** is the night-shift robot that keeps working when the shop is closed (validating deliveries, doing bulk work, retraining the clerk).
- **MLflow** is the HR department that keeps every version of the clerk's brain and decides which one is "the official one".
- **Grafana** is the wall of monitors in the manager's office.
- **Docker** is the set of identical shipping containers that let us run this exact town on any computer.

## 2.2 Master architecture diagram

```mermaid
flowchart TB
    User([👤 User / Analyst])

    subgraph FE["Front-End (port 8501)"]
        ST[Streamlit Web App<br/>Prediction + Past Predictions pages]
    end

    subgraph BE["Back-End (port 8000)"]
        API[FastAPI Model Service<br/>/health /predict /past-predictions /reload-model]
        ML[(model.joblib<br/>scikit-learn pipeline)]
    end

    subgraph DATA["Data Layer (port 5432)"]
        PG[(PostgreSQL<br/>predictions / ingestion_stats / training_stats<br/>+ airflow metadata DB)]
    end

    subgraph ORCH["Orchestration — Apache Airflow (port 8080)"]
        ING[ingestion_dag<br/>every 1 min]
        PRED[prediction_dag<br/>every 2 min]
        TRAIN[training_dag<br/>scheduled]
    end

    subgraph MLOPS["MLOps & Monitoring"]
        MLF[MLflow Registry<br/>port 5000]
        GRAF[Grafana Dashboards<br/>port 3000]
        NGX[nginx — GX Data Docs<br/>port 8081]
        GX{{Great Expectations}}
    end

    User --> ST
    ST -->|HTTP JSON| API
    API --> ML
    API -->|SQLAlchemy| PG

    ING -->|reads| RAW[/data/raw_data/]
    ING --> GX
    ING -->|good/bad split| GOOD[/data/good_data/]
    ING -->|PostgresHook| PG
    ING -->|Data Docs| NGX
    ING -->|alert| TEAMS1[Teams: Data Quality]

    PRED -->|reads| GOOD
    PRED -->|batch HTTP| API

    TRAIN -->|reads| GOOD
    TRAIN --> MLF
    TRAIN -->|/reload-model| API
    TRAIN -->|archive| ARCH[/data/archived_data/]

    GRAF -->|SQL| PG
    GRAF -->|alert| TEAMS2[Teams: ML Alerts]
    MLF --> ML
```

## 2.3 The core request path

This is the single most important flow to understand:

```
User → Streamlit → FastAPI → (scikit-learn model) → PostgreSQL → back to user
```

Step by step:

1. **User → Streamlit.** The user enters features in the browser (`http://localhost:8501`).
2. **Streamlit → FastAPI.** Streamlit makes an HTTP `POST /predict` to `http://api:8000` (inside the Docker network). It sends the feature values as JSON. **Streamlit never loads the model or touches the database** — this separation is a hard project requirement.
3. **FastAPI → model.** FastAPI validates the input with Pydantic, then calls the in-memory scikit-learn pipeline to produce a number.
4. **FastAPI → PostgreSQL.** FastAPI writes the prediction + the features used + the model version + the source (`webapp`) into the `predictions` table via SQLAlchemy.
5. **Response → user.** FastAPI returns the prediction; Streamlit renders it as a table.

## 2.4 Why each component exists

| Component | Why it exists | What breaks if removed |
|---|---|---|
| **Streamlit** | Gives non-technical users a UI without writing front-end code. | No human-facing interface. |
| **FastAPI** | Central place for business logic; one model served to many clients. | Model logic duplicated; no single source of truth. |
| **PostgreSQL** | Durable memory of predictions + stats; powers dashboards. | No history, no monitoring data. |
| **Airflow** | Runs work on a schedule reliably, with retries and visibility. | No automation; everything manual. |
| **Great Expectations** | Declarative, versioned data-quality rules + auto HTML reports. | Bad data silently corrupts predictions. |
| **MLflow** | Tracks experiments and stores/serves model versions. | No safe way to retrain & roll back. |
| **Grafana** | Visual, real-time monitoring with alerting. | Team is blind to problems. |
| **nginx** | Serves validation HTML so alerts can link to reports. | Reports not viewable in a browser. |
| **Docker** | Identical, reproducible environment on any machine. | "Works on my machine" chaos. |

## 2.5 Networking model

All services run on a single Docker **bridge network** created automatically by Compose (`dsp-house-prices_default`). Inside this network, **services find each other by service name**, not by `localhost`:

- Streamlit reaches the API at `http://api:8000`.
- The API reaches the database at `db:5432`.
- Grafana reaches the database at `db:5432`.

Only a few ports are **published to your host machine** (so you can open them in a browser): `8501` (web app), `8000` (API), `8080` (Airflow), `5000` (MLflow), `3000` (Grafana), `8081` (nginx), `5432` (Postgres, for debugging).

> **Key beginner gotcha:** inside a container, `localhost` means *that container itself*, not your laptop and not another container. Always use the **service name** for container-to-container traffic.

## 2.6 Architectural decision: the feature contract lives in three places

The curated 15-feature set is defined in **three** files that must stay in sync:

| File | Used by | Why a separate copy |
|---|---|---|
| `scripts/features.py` | data scripts + training | source of truth (ranges + allowed values) |
| `model_service/app/config.py` | the API container | the API image must not depend on repo-level scripts |
| `webapp/constants.py` | the Streamlit container | the web app must not import the API (hard requirement) |

**Why duplicated?** Each container is built independently and must be self-contained, and the project forbids the web app from importing the model service. **This is a known trade-off**: a change to the feature set must be applied in all three places. *Future improvement:* publish the contract as a small shared, versioned package installed into each image (see Chapter 20).

> **Coursework note:** the API's training pipeline uses scikit-learn's `ColumnTransformer`/`Pipeline`. This is correct for the **group project**, but those abstractions are **banned in PW2**. Never copy this training code into a PW.

## 2.7 Concurrency model: safe hot-reload of the model

The API serves many requests concurrently while the training DAG may swap the model. `ModelHolder` guards the model reference with a `threading.Lock`, so a reload never exposes a half-loaded model:

```mermaid
sequenceDiagram
    participant T as Training DAG
    participant A as API (/reload-model)
    participant H as ModelHolder (lock)
    participant U as User request (/predict)
    T->>A: POST /reload-model
    A->>H: acquire lock → load champion → release
    U->>A: POST /predict (concurrent)
    A->>H: acquire lock → predict → release
    Note over H: lock serialises swap vs predict — no torn reads
```

---

# 3. Folder-by-Folder Explanation

The repository root is `dsp-house-prices/`. Below, every folder is documented with the same template: **Purpose · Owner · Dependencies · Inputs · Outputs · Common modifications**.

## `model_service/`

- **Purpose:** The FastAPI back-end that serves predictions and persists them.
- **Owner:** Rayyan (API + ML serving). Arman owns the DB schema inside it (`app/models.py`).
- **Dependencies:** PostgreSQL (must be healthy), a trained `model.joblib`, Python libs in `requirements.txt`.
- **Inputs:** HTTP requests (prediction requests from Streamlit and the prediction DAG).
- **Outputs:** JSON prediction responses; rows written to the `predictions` table.
- **Used by:** Streamlit front-end, the Airflow prediction DAG, the training DAG (`/reload-model`).
- **Common modifications:** adding an endpoint, changing the feature set, adjusting DB persistence.

**Files:** `Dockerfile`, `requirements.txt`, `app/` (the application package), `tests/` (unit tests). Each file is documented in Chapter 4.

## `webapp/`

- **Purpose:** The Streamlit front-end (the only user-facing UI).
- **Owner:** Sai-Prasad.
- **Dependencies:** A reachable FastAPI service (`API_URL`). **No** direct DB or model access — by design.
- **Inputs:** User form entries; uploaded CSV files.
- **Outputs:** HTTP calls to the API; rendered tables in the browser.
- **Common modifications:** adding form fields, new pages, formatting prediction output.

## `dags/`

- **Purpose:** Apache Airflow pipelines (DAGs) + their pure helper logic.
- **Owner:** Marwane (`ingestion_dag.py`, `ingestion_utils.py`), Arman (`prediction_dag.py`), Rayyan (`training_dag.py`).
- **Dependencies:** Airflow runtime, the API, PostgreSQL, the shared `data/` folders.
- **Inputs:** Files in `data/raw_data` and `data/good_data`.
- **Outputs:** Files moved between data folders, rows in `ingestion_stats`/`training_stats`, API calls, alerts.
- **Common modifications:** changing schedules, adding tasks, wiring real Great Expectations/MLflow logic.

## `scripts/`

- **Purpose:** Standalone data-tooling scripts (not part of any running service).
- **Owner:** Sai-Prasad.
- **Dependencies:** pandas, numpy; the Kaggle dataset as input.
- **Inputs:** The Kaggle `train.csv`.
- **Outputs:** 10-row CSV files in `data/raw_data` (`split_dataset.py`); a corrupted CSV (`inject_errors.py`).
- **Common modifications:** changing the feature contract (`features.py`), adding error types.

## `training/`

- **Purpose:** Train the Defense-1 baseline model and write the joblib artifact.
- **Owner:** Rayyan.
- **Dependencies:** scikit-learn, pandas, joblib; the Kaggle `train.csv`.
- **Inputs:** `train.csv`.
- **Outputs:** `model_service/app/artifacts/model.joblib`.
- **Common modifications:** changing the algorithm, hyper-parameters, or evaluation.

## `tests/`

- **Purpose:** Unit tests for the pure DAG helper logic (criticality, splitting).
- **Owner:** Marwane (these cover ingestion utils); shared discipline for all.
- **Dependencies:** pytest, pandas.
- **Inputs:** None (pure functions).
- **Outputs:** Pass/fail used by CI.
- **Common modifications:** add a test whenever you add logic.

## `db/init/`

- **Purpose:** SQL run **once** when PostgreSQL first initialises — creates the separate `airflow` database.
- **Owner:** Arman.
- **Dependencies:** PostgreSQL official image init mechanism.
- **Inputs:** Runs automatically on first container start.
- **Outputs:** An empty `airflow` database alongside the app database.
- **Common modifications:** rarely — only to add another bootstrap database.

## `gx/`

- **Purpose:** Great Expectations project (data-quality rules + generated Data Docs).
- **Owner:** Marwane.
- **Dependencies:** great-expectations v1.x (GX Core).
- **Inputs:** Ingested data batches.
- **Outputs:** Validation results + HTML Data Docs (served by nginx).
- **Common modifications:** adding/changing expectations.

## `grafana/provisioning/`

- **Purpose:** Auto-configures Grafana's PostgreSQL datasource and loads dashboards on startup.
- **Owner:** Marwane (data-quality dashboard) + Arman (drift dashboard).
- **Dependencies:** Grafana, PostgreSQL.
- **Inputs:** Datasource YAML + dashboard JSON.
- **Outputs:** Live dashboards at `http://localhost:3000`.
- **Common modifications:** adding panels, alerts, dashboard JSON files.

## `nginx/`

- **Purpose:** Serves the Great Expectations Data Docs HTML so Teams alerts can link to readable reports.
- **Owner:** Marwane.
- **Dependencies:** nginx image; the GX Data Docs output directory.
- **Inputs:** HTML files mounted into the container.
- **Outputs:** Web pages at `http://localhost:8081`.
- **Common modifications:** path/root changes in `nginx.conf`.

## `.github/workflows/`

- **Purpose:** CI/CD automation.
- **Owner:** Sai-Prasad.
- **Dependencies:** GitHub Actions runners.
- **Inputs:** Pull requests (CI) and pushes to `main` (CD).
- **Outputs:** Lint/test results; automated GitHub Releases.
- **Common modifications:** adding jobs, changing triggers.

## `data/`

- **Purpose:** The shared filesystem "conveyor belt" between the scripts, the API, and Airflow.
- **Owner:** Shared (Sai-Prasad seeds it; Marwane/Arman move data through it).
- **Subfolders:** `raw_data/` (incoming), `good_data/` (validated), `bad_data/` (quarantined), `archived_data/` (consumed by training).
- **Inputs/Outputs:** files moved between subfolders by the DAGs.
- **Note:** contents are **gitignored**; only `.gitkeep` files are committed so the empty folders exist.

## `docs/`

- **Purpose:** Project documentation (this handbook + the work-division plan).
- **Owner:** Shared.

---

# 4. File-by-File Documentation

Template per file: **Why it exists · What it does · Who uses it · Inputs · Outputs · Dependencies · How it communicates.**

## 4.1 `model_service/app/main.py`

- **Why:** The HTTP entry point — defines all API endpoints.
- **What it does:** On startup (`lifespan`) it creates DB tables and loads `model.joblib`. It exposes `/health`, `/predict`, `/past-predictions`, `/reload-model`.
- **Who uses it:** Streamlit, the prediction DAG, the training DAG.
- **Inputs:** JSON request bodies validated by Pydantic; query params for filtering.
- **Outputs:** JSON responses; DB writes.
- **Dependencies:** `schemas.py`, `models.py`, `database.py`, `ml.py`.
- **Communication:** receives HTTP from clients; calls `model_holder.predict()`; uses a SQLAlchemy `Session` (via `Depends(get_db)`) to read/write Postgres.

**Call flow:**

```
Streamlit (1_Prediction.py)
   │ POST /predict {features:[...], source:"webapp"}
   ▼
main.py: predict()
   │ validate → model_holder.predict(rows)   ──► ml.py
   │ persist  → db.add(Prediction) / commit  ──► models.py → PostgreSQL
   ▼
returns PredictionResponse (JSON)
```

## 4.2 `model_service/app/schemas.py`

- **Why:** Defines the **contract** for requests and responses using Pydantic.
- **What it does:** `HouseFeatures` (15 typed, range-checked fields), `PredictionRequest` (`features`, `source`), `PredictionItem`, `PredictionResponse`, `PastPrediction`.
- **Who uses it:** `main.py` for validation/serialisation.
- **Inputs/Outputs:** Python dicts ↔ validated model objects.
- **Dependencies:** `pydantic`, `config.py` (feature lists).
- **Communication:** imported by `main.py`; FastAPI auto-generates the Swagger docs from these.

## 4.3 `model_service/app/models.py`

- **Why:** Defines the database tables as Python classes (SQLAlchemy ORM).
- **What it does:** Declares `Prediction`, `IngestionStat`, `TrainingStat`.
- **Who uses it:** `main.py` (writes/reads predictions); the ingestion DAG (writes stats, in production via PostgresHook); Grafana reads these tables.
- **Dependencies:** `database.py` (the `Base`).
- **Communication:** `Base.metadata.create_all()` in `main.py` turns these classes into real tables.

## 4.4 `model_service/app/database.py`

- **Why:** Centralises the database connection.
- **What it does:** Creates the SQLAlchemy `engine`, `SessionLocal` factory, `Base`, and the `get_db()` dependency that yields and closes a session per request.
- **Who uses it:** `main.py`, `models.py`.
- **Dependencies:** `sqlalchemy`, `config.DATABASE_URL`.

## 4.5 `model_service/app/ml.py`

- **Why:** Isolates all model-loading and prediction logic.
- **What it does:** `ModelHolder` keeps the active model + version behind a `Lock` so it can be **hot-swapped** safely. `load_from_file()` (Defense 1), `load_from_mlflow()` (Defense 2), `predict()`.
- **Who uses it:** `main.py` (`model_holder` singleton).
- **Inputs:** list of feature dicts. **Outputs:** list of float predictions.
- **Dependencies:** `joblib`, `pandas`, (lazily) `mlflow`.

## 4.6 `model_service/app/config.py`

- **Why:** Single place for the service's feature contract + environment config.
- **What it does:** Defines `NUMERIC_FEATURES` (with valid ranges), `CATEGORICAL_FEATURES` (allowed values), `FEATURE_COLUMNS`, and env-driven `DATABASE_URL`, `MODEL_PATH`, MLflow URIs.
- **Who uses it:** `schemas.py`, `ml.py`, `database.py`.

## 4.7 `webapp/Home.py`

- **Why:** Streamlit multipage entry point / landing page.
- **What it does:** Sets page config and explains navigation.
- **Who uses it:** The browser (it's the default page).
- **Communication:** none directly; the pages do the API calls.

## 4.8 `webapp/constants.py`

- **Why:** The webapp's own copy of the feature contract (it cannot import the API).
- **What it does:** `API_URL`, `NUMERIC_DEFAULTS`, `CATEGORICAL_OPTIONS`, `FEATURE_COLUMNS`.
- **Who uses it:** both pages.
- **⚠️ Maintenance note:** must be kept **in sync** with `scripts/features.py` / `config.py` by hand.

## 4.9 `webapp/pages/1_Prediction.py`

- **Why:** The prediction page (single + batch).
- **What it does:** Renders a form and a CSV uploader; calls `POST /predict`; shows predictions next to the features used.
- **Inputs:** form values / uploaded CSV. **Outputs:** HTTP calls + rendered dataframe.
- **Communication:** `requests.post(f"{API_URL}/predict", ...)`.

**Call flow:**
```
1_Prediction.py  ── POST /predict ──►  main.py ── ml.py ──► model ──► PostgreSQL
        ▲                                   │
        └───────────  JSON predictions ◄────┘
```

## 4.10 `webapp/pages/2_Past_Predictions.py`

- **Why:** Browse historical predictions.
- **What it does:** Source dropdown (`all`/`webapp`/`scheduled`) + start/end date pickers; calls `GET /past-predictions`; renders a table.
- **Communication:** `requests.get(f"{API_URL}/past-predictions", params=...)`.

## 4.11 `dags/ingestion_dag.py`

- **Why:** Validate and route incoming data every minute.
- **What it does:** `read_data → validate_data → [save_statistics, send_alerts, split_and_save_data]`.
- **Inputs:** a random file from `data/raw_data`. **Outputs:** files in good/bad, stats in DB, alerts.
- **Dependencies:** `ingestion_utils.py`, Great Expectations (to be wired), PostgresHook (to be wired).

## 4.12 `dags/ingestion_utils.py`

- **Why:** Pure, testable logic extracted from the DAG (no Airflow imports).
- **What it does:** `compute_criticality()`, `should_alert()`, `split_good_bad()`.
- **Who uses it:** `ingestion_dag.py` and `tests/test_ingestion_utils.py`.

## 4.13 `dags/prediction_dag.py`

- **Why:** Batch-predict on newly validated data every 2 minutes.
- **What it does:** `check_for_new_data` (raises `AirflowSkipException` to skip the **whole run** when nothing is new) → `make_predictions` (one batch `POST /predict` with `source="scheduled"`).
- **Dependencies:** API, `data/good_data`, an Airflow `Variable` to track the last processed timestamp.

## 4.14 `dags/training_dag.py`

- **Why:** Retrain and safely promote the model (Defense 2).
- **What it does:** `load_data → train_model → save_training_stats → evaluate_candidate → (branch) promote_to_champion → [notify_api_reload, archive_data]`.
- **Dependencies:** MLflow, the API `/reload-model`, `data/good_data` → `data/archived_data`.

## 4.15 `scripts/features.py`

- **Why:** The single source of truth for the curated 15-feature contract.
- **What it does:** `NUMERIC_FEATURES` (ranges), `CATEGORICAL_FEATURES` (allowed values), `TARGET`, `FEATURE_COLUMNS`.
- **Who uses it:** the scripts and the training pipeline; mirrored (by hand) in `config.py` and `webapp/constants.py`.

## 4.16 `scripts/split_dataset.py`

- **Why:** Turn the big Kaggle CSV into many small ingestion files.
- **What it does:** Splits into N files of **exactly 10 rows**, dropping the label.
- **CLI:** `--input --out --num-files [--seed]`.

## 4.17 `scripts/inject_errors.py`

- **Why:** Create corrupted data so the validation pipeline has something to catch.
- **What it does:** Injects **8 error types** (completeness, validity, consistency, type, duplicate, outlier, impossible, schema) with configurable probability.
- **CLI:** `--input --output --prob [--schema-prob --seed]`.

## 4.18 `training/train_baseline.py`

- **Why:** Produce the model the API loads.
- **What it does:** Builds a scikit-learn `Pipeline` (median/most-frequent imputation → one-hot → `RandomForestRegressor`), evaluates RMSE on a hold-out split, and `joblib.dump`s `{model, version, rmse}`.
- **Output:** `model_service/app/artifacts/model.joblib`.

## 4.19 Test files

- `tests/test_ingestion_utils.py` — criticality thresholds, alert gating, good/bad split.
- `model_service/tests/test_schemas.py` — Pydantic validation (valid sample, out-of-range, negative area, source rules).

## 4.20 Configuration & infra files

| File | Role |
|---|---|
| `docker-compose.yml` | Defines and wires all services. |
| `.env` / `.env.example` | Environment variables (secrets gitignored). |
| `db/init/01_create_airflow_db.sql` | Creates the `airflow` DB on first boot. |
| `nginx/nginx.conf` | Serves GX Data Docs. |
| `grafana/provisioning/*` | Datasource + dashboard provisioning. |
| `.github/workflows/ci.yml` | Lint + test on PRs to `develop`. |
| `.github/workflows/cd.yml` | Release on merge to `main`. |
| `conftest.py` | Makes `dags` and `app` importable in pytest. |
| `setup.cfg` | flake8 + pytest configuration. |
| `requirements-dev.txt` | Lint/test dependencies. |
| `.gitignore` / `.dockerignore` | Exclusions for Git and Docker builds. |

---

# 5. End-to-End Workflow

## 5.1 The complete lifecycle

```mermaid
flowchart LR
    A[Raw Data<br/>raw_data/] --> B{Great Expectations<br/>validate_data}
    B -->|all clean| C[good_data/]
    B -->|all bad| D[bad_data/]
    B -->|mixed| C
    B -->|mixed| D
    B --> S[(ingestion_stats)]
    B -->|medium/high| AL[Teams Alert + Data Docs]
    C --> P{prediction_dag<br/>every 2 min}
    P -->|batch| API[FastAPI /predict]
    API --> PRED[(predictions)]
    C --> T{training_dag<br/>scheduled}
    T --> MLF[MLflow: register candidate]
    MLF --> EV{candidate ≥ champion?}
    EV -->|yes| PR[Promote @champion]
    EV -->|no| MLA[Teams: ML Alert]
    PR --> RL[API /reload-model]
    PR --> ARCH[archived_data/]
    PRED --> G[Grafana dashboards]
    S --> G
```

## 5.2 Stage-by-stage

1. **Raw data arrives.** `scripts/split_dataset.py` produces 10-row files into `data/raw_data/` (in production this would be a real feed).
2. **Validation (every minute).** `ingestion_dag` picks one random file, deletes it (so it's processed once), and validates it with Great Expectations. It computes a **criticality** (high/medium/low/none) and per-category error counts.
3. **Good/Bad split.** Clean rows → `good_data/`, invalid rows → `bad_data/`; mixed files are split into both.
4. **Stats + alerts.** A summary row is written to `ingestion_stats`; **medium/high** criticality triggers a Teams alert with a link to the Data Docs HTML (served by nginx). Low/none = no alert (avoid fatigue).
5. **Scheduled prediction (every 2 minutes).** `prediction_dag` checks `good_data/` for new files; if none, **the whole run is skipped**. Otherwise it makes a **single batch** `POST /predict` (`source="scheduled"`); results land in `predictions`.
6. **Training (scheduled).** `training_dag` checks whether enough new data has accumulated, trains a candidate, logs it to MLflow, and saves training feature statistics (the drift baseline).
7. **Evaluation + promotion.** The candidate is compared to the current `@champion` (RMSE + inference-time threshold). If it passes, it becomes the new `@champion`; otherwise an ML alert is sent.
8. **Model reload + archive.** On promotion, the DAG calls `/reload-model` (API swaps in the new champion without restart) and moves consumed files to `archived_data/`.
9. **Monitoring.** Grafana reads `ingestion_stats` (data-quality dashboard) and `predictions` + `training_stats` (drift dashboard) in near real-time, with alerts to the right Teams channels.
10. **User interface.** At any time a user can make on-demand predictions and browse history via Streamlit.

---

# 6. Developer Setup Guide

> Goal: take a **brand-new machine** to a fully running system.

## 6.1 What you need (and what each tool is)

| Tool | Plain-English purpose |
|---|---|
| **Git** | Downloads the code and tracks changes. |
| **Docker Desktop** | Runs all the services in isolated containers. |
| **Python 3.12** | Needed to train the model and run scripts/tests locally. |
| **VS Code** | The code editor. |

## 6.2 Install Git

- **macOS:** `xcode-select --install` (or `brew install git`).
- **Windows:** download from <https://git-scm.com>.
- **Linux:** `sudo apt-get install git`.
- Verify: `git --version`.

## 6.3 Install Docker

- Install **Docker Desktop** from <https://www.docker.com/products/docker-desktop>.
- **Start Docker Desktop** and wait until the whale icon is steady.
- Verify: `docker --version` and `docker info` (the latter must succeed — it confirms the daemon is running).

## 6.4 Install Python 3.12

- **macOS:** `brew install python@3.12`.
- **Windows:** from <https://www.python.org/downloads> (tick "Add to PATH").
- Verify: `python3 --version`.

## 6.5 Install VS Code + extensions

Install <https://code.visualstudio.com>, then these extensions:

| Extension | Why |
|---|---|
| **Python** (Microsoft) | IntelliSense, running/debugging Python. |
| **Pylance** | Fast type checking. |
| **Docker** (Microsoft) | Manage containers/images from the sidebar. |
| **YAML** (Red Hat) | Edit compose/CI files safely. |
| **GitLens** | Visualise Git history/branches. |
| **Even Better TOML** | For `pyproject`/config files. |

## 6.5.1 Prerequisite: get the dataset (it is NOT in the repo)

The Kaggle dataset is **deliberately not committed** (data is gitignored). You must download it once:

1. Create a free account at <https://www.kaggle.com>.
2. Go to *House Prices: Advanced Regression Techniques* → **Data** tab, or run the Kaggle CLI:
   ```bash
   pip install kaggle           # then place your kaggle.json API token in ~/.kaggle/
   kaggle competitions download -c house-prices-advanced-regression-techniques
   unzip house-prices-advanced-regression-techniques.zip -d ~/Downloads/house-prices-advanced-regression-techniques
   ```
3. You only need **`train.csv`** (1460 rows, 80 features + `SalePrice`). Note its path — every command below uses it.

> Throughout this book the dataset path is written as `~/Downloads/house-prices-advanced-regression-techniques/train.csv`. Substitute your own path if different.

## 6.6 Clone and run

```bash
# 1. clone
git clone git@github.com:xlucifer65/Housing-price-prediction.git
cd Housing-price-prediction

# 2. config
cp .env.example .env

# 3. train the baseline model (creates the joblib the API loads)
pip install -r model_service/requirements.txt
python training/train_baseline.py \
  --input ~/Downloads/house-prices-advanced-regression-techniques/train.csv \
  --output model_service/app/artifacts/model.joblib

# 4. generate ingestion data (10-row files)
python scripts/split_dataset.py \
  --input ~/Downloads/house-prices-advanced-regression-techniques/train.csv \
  --out data/raw_data --num-files 30

# 5. start the core services
docker compose up -d --build db api webapp
```

Then open:

- Web app → <http://localhost:8501>
- API docs → <http://localhost:8000/docs>

To start the **full** stack (Airflow, MLflow, Grafana, nginx) add: `docker compose up -d --build`.

## 6.6.1 Default logins & how to verify each service

| Service | URL | Default login | "It works" check |
|---|---|---|---|
| Streamlit | <http://localhost:8501> | none | landing page loads; a prediction returns a number |
| API | <http://localhost:8000/docs> | none | `curl localhost:8000/health` → `model_loaded:true` |
| Airflow | <http://localhost:8080> | `admin` / `admin` | three DAGs visible, not "broken" |
| Grafana | <http://localhost:3000> | `admin` / `admin` | DSP Postgres datasource shows "connected" |
| MLflow | <http://localhost:5000> | none | UI loads (empty until first training run) |
| nginx | <http://localhost:8081> | none | directory listing of Data Docs |

> **Change the Airflow/Grafana defaults** before any non-local use — see Chapter 19.

## 6.6.2 How to confirm the model actually trained

```bash
ls -lh model_service/app/artifacts/model.joblib    # ~20 MB file should exist
# the trainer also prints e.g. "Holdout RMSE: 28,300" — a number in the ~25k–35k range is healthy
```
If the file is missing, the API stays up but `/predict` returns `503 Model not loaded`.

## 6.7 What happens internally during `docker compose up`

1. Compose reads `.env` and `docker-compose.yml`.
2. It **builds** the `api` and `webapp` images from their Dockerfiles (installs Python deps).
3. It **pulls** official images (`postgres`, `airflow`, `mlflow`, `grafana`, `nginx`).
4. It creates the network and named volumes.
5. It starts `db` first; the **healthcheck** (`pg_isready`) gates dependents.
6. Once `db` is healthy, `api` starts, loads the model, and creates tables; its healthcheck (`curl /health`) gates the webapp.
7. `webapp` starts and connects to the API.

---

# 7. Git Workflow Guide

## 7.1 Why Git, in one paragraph

Git records every change as a snapshot ("commit"), lets multiple people work in parallel on "branches", and merges their work safely. We use a **three-tier branch model** so that `main` always stays clean and demo-ready.

## 7.2 Branch model

```
main      ← stable, demo-only. Updated ONLY before a defense.
  ▲ (PR, just before defense)
develop   ← integration branch. Everyone's finished features land here.
  ▲ (PR per feature, squash-merged)
feature/* ← one branch per feature (feature/api-predict, feature/ingestion-dag, ...)
```

- **Never commit directly** to `main` or `develop`.
- Branch names describe the **feature**, not the person (`feature/api-predict`, not `feature/rayyan`).

## 7.3 The everyday loop

```bash
# start a feature from the latest develop
git checkout develop
git pull
git checkout -b feature/my-feature

# work, then stage + commit
git add .
git commit -m "Add X that does Y"

# push and open a Pull Request into develop on GitHub
git push -u origin feature/my-feature
```

Then on GitHub: open a **Pull Request → base `develop`**, get a review, **squash-merge** (one clean commit), and **delete the branch**.

## 7.4 Releasing (before a defense)

```bash
# integrate everything into main via a PR develop → main
# (this triggers the CD workflow → automated GitHub Release)
```

## 7.5 What to commit and what NOT to commit

| Commit ✅ | Never commit ❌ |
|---|---|
| Source code, Dockerfiles, compose, CI/CD | `.env` (secrets) |
| Tests, docs, `.env.example` | `data/*` contents (only `.gitkeep`) |
| `requirements*.txt`, configs | `model.joblib` (large, regenerable) |
| | `__pycache__/`, `.venv/`, `.DS_Store` |

## 7.6 `.gitignore` explained

The `.gitignore` lists patterns Git should ignore. We ignore **secrets** (`.env`), **generated data** (`data/**` except `.gitkeep`), and **model artifacts** (`*.joblib`, `mlflow-artifacts/`).

**Why ignore model artifacts?** They are (a) large (~20 MB), (b) binary (Git can't diff them usefully), and (c) **regenerable** by re-running training. Git is for source, not build outputs. Models belong in the **MLflow registry**, not in Git.

---

# 8. Docker Guide

## 8.1 What Docker is (plain English)

A **container** is a lightweight, isolated box that holds an app *and everything it needs to run* (OS libraries, Python, dependencies). An **image** is the frozen blueprint; a **container** is a running instance of it. Because the box is identical everywhere, "it works on my machine" becomes "it works on every machine".

- **Dockerfile** = recipe to build one image.
- **docker-compose.yml** = orchestrates many containers as one application.

## 8.2 Our images

| Service | Source | Notes |
|---|---|---|
| `api` | built from `model_service/Dockerfile` | python:3.12-slim + curl + deps |
| `webapp` | built from `webapp/Dockerfile` | python:3.12-slim + Streamlit |
| `db` | `postgres:16` | official |
| `airflow-*` | `apache/airflow:3.0.0-python3.12` | official (3.x required) |
| `mlflow` | `ghcr.io/mlflow/mlflow` | official |
| `grafana` | `grafana/grafana` | official |
| `nginx` | `nginx:alpine` | official |

## 8.3 Per-service configuration

| Service | Host port | Volumes | Key env vars |
|---|---|---|---|
| `db` | 5432 | `pgdata`, `./db/init` | `POSTGRES_USER/PASSWORD/DB` |
| `api` | 8000 | `./model_service/app/artifacts` | `DATABASE_URL`, `MODEL_PATH` |
| `webapp` | 8501 | — | `API_URL` |
| `airflow-scheduler` | — | `./dags`, `./data`, `airflow-logs` | `AIRFLOW__*`, `API_URL` |
| `airflow-apiserver` | 8080 | same | same |
| `mlflow` | 5000 | `mlflow-data` | — |
| `grafana` | 3000 | `./grafana/provisioning`, `grafana-data` | `POSTGRES_*` |
| `nginx` | 8081 | `./nginx/nginx.conf`, `./gx/data_docs` | — |

## 8.4 Volumes, networks, healthchecks

- **Volumes** persist data across restarts. `pgdata` keeps your database; `mlflow-data` keeps experiments; `grafana-data` keeps dashboards. Bind mounts (`./dags`, `./data`) let code/files change without rebuilding.
- **Network:** one bridge network; services talk by name.
- **Healthchecks:** `db` uses `pg_isready`; `api` uses `curl /health`. `depends_on: condition: service_healthy` makes dependents wait until a service is *actually ready*, not just started.

## 8.5 Startup sequence

```
db (healthy) ──► api (healthy) ──► webapp
   │                  ▲
   └──► airflow-init ─┘ (migrates Airflow DB) ──► airflow-scheduler + airflow-apiserver
db (healthy) ──► grafana
mlflow, nginx start independently
```

## 8.6 Daily Docker commands

```bash
docker compose up -d --build      # build + start (detached)
docker compose ps                 # status
docker compose logs -f api        # follow one service's logs
docker compose exec api sh        # shell into a container
docker compose down               # stop + remove containers
docker compose down -v            # also delete volumes (full reset!)
```

## 8.7 Environment variable reference (complete)

All variables live in `.env` (copied from `.env.example`). Complete list:

| Variable | Default | Used by | Purpose |
|---|---|---|---|
| `POSTGRES_USER` | `dsp` | db, grafana, airflow | DB username |
| `POSTGRES_PASSWORD` | `dsp` | db, grafana, airflow | DB password (**secret**) |
| `POSTGRES_DB` | `dsp` | db, grafana | app database name |
| `AIRFLOW_DB` | `airflow` | db init | separate Airflow metadata DB |
| `DATABASE_URL` | `postgresql://dsp:dsp@db:5432/dsp` | api | SQLAlchemy connection (host = `db`) |
| `MODEL_PATH` | `/app/artifacts/model.joblib` | api | where the model is loaded from |
| `API_URL` | `http://api:8000` | webapp, airflow | base URL of the API (service name!) |
| `AIRFLOW_UID` | `50000` | airflow | file-permission UID for mounted volumes |
| `MLFLOW_TRACKING_URI` | `http://mlflow:5000` | api (Defense 2) | MLflow server |
| `MLFLOW_MODEL_URI` | `models:/house-prices@champion` | api (Defense 2) | which model to load |
| `TEAMS_DATA_QUALITY_WEBHOOK` | *(empty)* | ingestion DAG | Teams alert URL (**secret**) |
| `TEAMS_ML_WEBHOOK` | *(empty)* | training DAG / Grafana | Teams alert URL (**secret**) |

## 8.8 Dependency manifest (what each requirements file installs and why)

| File | Key packages | Why |
|---|---|---|
| `model_service/requirements.txt` | fastapi, uvicorn, pydantic, sqlalchemy, psycopg2-binary, pandas, scikit-learn, joblib | run the API + load/serve the model |
| `webapp/requirements.txt` | streamlit, requests, pandas | the UI + HTTP calls to the API |
| `requirements-dev.txt` | flake8, pytest, pandas, pydantic | linting + tests (CI and local) |

Airflow, Postgres, MLflow, Grafana, and nginx use **official images**, so their dependencies are baked in (no requirements file needed).

## 8.9 Restart policies & running subsets

- Long-lived services use `restart: unless-stopped` (auto-recover after crash/reboot). `airflow-init` uses `on-failure` (it's a one-shot migration job).
- Run only what you need: `docker compose up -d db api webapp` (core) vs `docker compose up -d` (everything). Stop one service: `docker compose stop grafana`.

---

# 9. Database Guide

## 9.1 Why PostgreSQL

We need durable, queryable memory: every prediction, every data-quality summary, every training baseline. PostgreSQL is a robust relational database, and Grafana can query it directly to draw dashboards.

> **One instance, two databases:** the same Postgres container holds the **app** database (predictions/stats) and a separate **airflow** database (Airflow's own bookkeeping). The split keeps application data clean and is created by `db/init/01_create_airflow_db.sql`.

## 9.2 Tables

### `predictions`
Every prediction made (by the web app or the scheduled job).

| Column | Type | Meaning |
|---|---|---|
| `id` | int PK | row id |
| `prediction` | float | predicted `SalePrice` |
| `model_version` | string (indexed) | which model produced it |
| `source` | string (indexed) | `webapp` or `scheduled` |
| `features` | JSON | the exact features used |
| `created_at` | datetime (indexed) | when |

### `ingestion_stats`
One summary row per ingested file (powers the data-quality dashboard).

| Column | Type | Meaning |
|---|---|---|
| `id` | int PK | row id |
| `file_name` | string | source file |
| `criticality` | string (indexed) | high/medium/low/none |
| `total_rows` | int | rows in file |
| `invalid_rows` | int | rows failing validation |
| `completeness_errors` … `type_errors` | int | per-category counts |
| `created_at` | datetime (indexed) | when |

### `training_stats`
Per-feature baseline saved after a promoted training run (powers the drift dashboard).

| Column | Type | Meaning |
|---|---|---|
| `id` | int PK | row id |
| `model_version` | string (indexed) | which model |
| `feature_name` | string (indexed) | feature |
| `feature_type` | string | numeric/categorical |
| `mean`, `std` | float | numeric baseline |
| `distribution` | JSON | categorical value frequencies |
| `created_at` | datetime (indexed) | when |

## 9.3 ER diagram

```mermaid
erDiagram
    PREDICTIONS {
        int id PK
        float prediction
        string model_version
        string source
        json features
        datetime created_at
    }
    INGESTION_STATS {
        int id PK
        string file_name
        string criticality
        int total_rows
        int invalid_rows
        datetime created_at
    }
    TRAINING_STATS {
        int id PK
        string model_version
        string feature_name
        string feature_type
        float mean
        float std
        json distribution
        datetime created_at
    }
```

> These tables are **logically related** by `model_version` (a prediction's behaviour can be compared to the training baseline of the same model version), but there are **no hard foreign keys** — the design favours append-only analytics tables that Grafana aggregates over time windows.

## 9.4 Migrations

Currently tables are auto-created at API startup via `Base.metadata.create_all()` — simple and fine for the course. **In production**, switch to **Alembic**: generate versioned migration scripts (`alembic revision --autogenerate`) and apply them (`alembic upgrade head`) so schema changes are tracked and reversible. Never rely on `create_all` to *alter* existing tables — it only creates missing ones.

---

# 10. API Documentation

Base URL (host): `http://localhost:8000` · Interactive docs: `http://localhost:8000/docs`.

## 10.1 `GET /health`

- **Purpose:** Readiness probe (used by Docker healthcheck and clients).
- **Response:** `{"status":"healthy","model_loaded":true}`.
- **Errors:** none (always 200 if the process is up).

```bash
curl http://localhost:8000/health
```

## 10.2 `POST /predict`

- **Purpose:** Single or batch prediction; persists each result.
- **Request:**
```json
{
  "features": [
    {"OverallQual":7,"GrLivArea":1710,"GarageCars":2,"GarageArea":548,
     "TotalBsmtSF":856,"FullBath":2,"YearBuilt":2003,"TotRmsAbvGrd":8,
     "LotArea":8450,"WoodDeckSF":0,"Neighborhood":"CollgCr","MSZoning":"RL",
     "HouseStyle":"2Story","CentralAir":"Y","KitchenQual":"Gd"}
  ],
  "source": "webapp"
}
```
- **Response:**
```json
{"predictions":[{"prediction":201800.64,"model_version":"file-v1","features":{...}}]}
```
- **Errors:** `422` invalid/typed input (Pydantic); `400` empty `features`; `503` model not loaded; `500` prediction failure.

```bash
curl -X POST http://localhost:8000/predict -H "Content-Type: application/json" -d @request.json
```

**Python:**
```python
import requests
r = requests.post("http://localhost:8000/predict",
                  json={"features":[{...}], "source":"webapp"}, timeout=30)
print(r.json()["predictions"])
```

**Streamlit (as used in `1_Prediction.py`):**
```python
resp = requests.post(f"{API_URL}/predict",
                     json={"features": rows, "source": "webapp"}, timeout=30)
```

## 10.3 `GET /past-predictions`

- **Purpose:** Retrieve history with filters.
- **Query params:** `source` (`all`/`webapp`/`scheduled`), `start_date`, `end_date` (ISO), `limit` (1–1000).
- **Response:** array of records (id, prediction, model_version, source, created_at, features).
- **Errors:** `422` bad params.

```bash
curl "http://localhost:8000/past-predictions?source=webapp&limit=50"
```

## 10.4 `POST /reload-model`

- **Purpose:** Hot-swap the production model from the MLflow registry (Defense 2) — no restart.
- **Response:** `{"status":"reloaded","model_version":"models:/house-prices@champion"}`.
- **Errors:** `500` if MLflow/registry unreachable.
- **Caller:** the training DAG's `notify_api_reload` task.

## 10.5 HTTP status-code reference

| Code | Meaning here | Raised by |
|---|---|---|
| `200` | success | all endpoints on success |
| `400` | bad request (empty `features`) | `/predict` |
| `422` | validation error (wrong type/range, bad enum) | FastAPI/Pydantic automatically |
| `503` | model not loaded (no joblib at startup) | `/predict` |
| `500` | prediction failure / reload failure | `/predict`, `/reload-model` |

## 10.6 Startup resilience

On boot, `lifespan` calls `Base.metadata.create_all()` then tries to load the model. **If the model file is missing, the API does NOT crash** — it logs the error, stays up, and `/health` reports `model_loaded:false`. This lets the container pass orchestration health checks while you fix the artifact; only `/predict` is affected (returns `503`).

---

# 11. Airflow Documentation

## 11.1 What Airflow is (plain English)

Airflow is a **scheduler for workflows**. You describe work as a **DAG** (Directed Acyclic Graph) — a set of **tasks** with dependencies (do A, then B and C in parallel). Airflow runs them on a schedule, retries failures, and shows everything in a web UI (`http://localhost:8080`, login `admin`/`admin`).

## 11.2 `ingestion_dag.py`

- **Trigger:** every 1 minute (`* * * * *`).
- **Tasks:** `read_data → validate_data → [save_statistics, send_alerts, split_and_save_data]`.
- **Outputs:** good/bad files, `ingestion_stats` rows, Teams alerts, Data Docs.

```mermaid
flowchart LR
    R[read_data] --> V[validate_data]
    V --> S[save_statistics]
    V --> A[send_alerts]
    V --> SP[split_and_save_data]
```

## 11.3 `prediction_dag.py`

- **Trigger:** every 2 minutes (`*/2 * * * *`).
- **Tasks:** `check_for_new_data → make_predictions`.
- **Skip behaviour:** if no new files, `AirflowSkipException` skips the **entire run**.

```mermaid
flowchart LR
    C[check_for_new_data<br/>skip whole run if none] --> M[make_predictions<br/>single batch POST /predict]
```

## 11.4 `training_dag.py`

- **Trigger:** hourly (configurable).
- **Tasks:** `load_data → train_model → save_training_stats → evaluate_candidate → (branch) promote_to_champion → [notify_api_reload, archive_data]`; failed evaluation → `skip_promotion` (ML alert).

```mermaid
flowchart LR
    L[load_data] --> T[train_model] --> SS[save_training_stats] --> E[evaluate_candidate] --> G{promote?}
    G -->|yes| P[promote_to_champion] --> N[notify_api_reload]
    P --> AR[archive_data]
    G -->|no| SK[skip_promotion → ML alert]
```

## 11.5 Airflow features we use

| Feature | Why |
|---|---|
| **XComs** | Pass small data (file paths, results) between tasks. |
| **Connections** | Store DB credentials securely (not hardcoded). |
| **PostgresHook** | Native Airflow way to write `ingestion_stats`. |
| **Variables** | Track the last processed timestamp in the prediction DAG. |
| **Branching** | Conditional promotion in the training DAG. |

---

# 12. Machine Learning Documentation

## 12.1 The problem

Supervised **regression**: predict the continuous `SalePrice` from property features. Primary metric: **RMSE** (root mean squared error — the typical error in dollars).

## 12.2 Feature engineering

From the 80 Kaggle columns we use a **curated 15**: 10 numeric (e.g. `OverallQual`, `GrLivArea`, `GarageCars`, `YearBuilt`) and 5 categorical (`Neighborhood`, `MSZoning`, `HouseStyle`, `CentralAir`, `KitchenQual`). The contract lives in `scripts/features.py` with valid ranges and allowed categories — reused for validation and drift monitoring.

## 12.3 Training process

In `training/train_baseline.py`:
1. Load `train.csv`, select features + target.
2. Split 80/20 into train/test.
3. Build a `Pipeline`:
   - numeric → median imputation,
   - categorical → most-frequent imputation → one-hot encoding,
   - estimator → `RandomForestRegressor(n_estimators=200)`.
4. Fit, compute hold-out RMSE.
5. `joblib.dump({"model": pipeline, "version": "...", "rmse": ...})`.

> **Verified run:** hold-out RMSE ≈ **28,300** on the Kaggle training split.

## 12.4 Model selection & evaluation

A RandomForest is a strong, low-effort baseline for tabular data (handles non-linearities and mixed types). Evaluation = RMSE on a held-out split. For Defense 2, candidates are compared against the current champion.

## 12.5 Promotion logic (Defense 2)

A candidate becomes `@champion` only if **both**:
- **Performance:** candidate RMSE ≤ champion RMSE (matching is enough — new data reflects current conditions), and
- **Inference time:** below a defined threshold.

If it fails, the comparison is logged and an **ML Alert** is sent; the champion stays.

## 12.6 Retraining workflow & versioning

The training DAG retrains when enough new `good_data` has accumulated, logs metrics + the model to **MLflow**, and (on promotion) sets the `@champion` **alias** (aliases, not deprecated "stages"). Each prediction stores its `model_version`, so dashboards can compare behaviour before/after a retrain.

## 12.7 How `model.joblib` is generated & `reload-model` works

- **Generated:** by running `train_baseline.py` (Defense 1) → file the API loads at startup.
- **Reloaded:** Defense 2 — the API's `ModelHolder.load_from_mlflow()` pulls `models:/house-prices@champion`. `/reload-model` swaps the in-memory model behind a lock, so live traffic is never served a half-loaded model and no restart is needed.

---

# 13. Monitoring & Observability

## 13.1 Why monitor

A model can fail silently: data quality degrades, or the live data drifts away from what the model was trained on. Monitoring makes these visible **before** they cause bad business decisions.

## 13.2 Great Expectations (data quality at ingestion)

Declarative expectations (not-null, in-range, in-set, schema, type) run on every ingested file via a **Checkpoint**, producing machine-readable results **and** human-readable **Data Docs** HTML (served by nginx, linked from Teams alerts).

## 13.3 Grafana dashboards

| Dashboard | Audience | Reads | Example panels |
|---|---|---|---|
| **Data Quality** | Data ops | `ingestion_stats` | error categories trending, % invalid per ingestion, most frequent error types |
| **Drift & Prediction** | ML engineers | `predictions` + `training_stats` | numeric feature mean vs baseline, categorical distribution shift, prediction distribution over time |

Both use **temporal** queries (trends over time, not all-time totals) and coloured thresholds.

## 13.4 Alerts

| Channel | Triggers |
|---|---|
| **Data Quality Alerts** | ingestion errors, validation failures (medium/high) |
| **ML Alerts** | drift detected, prediction anomalies, failed promotion |

## 13.5 Failure scenarios & recovery

| Scenario | Symptom | Recovery |
|---|---|---|
| All ingested rows invalid | high-criticality alert; file → `bad_data` | inspect Data Docs; fix the upstream feed |
| Model constant predictions | flat prediction panel; ML alert | check `/reload-model` succeeded; inspect MLflow champion |
| Drift on a feature | mean diverges from baseline | trigger retraining; investigate data source |
| Dashboard empty | no data in window | confirm DAGs are running; widen the time range |

---

# 14. Testing Guide

## 14.1 What & why

Tests prove the logic works and protect against regressions. CI runs them on every PR to `develop`.

## 14.2 What we test

- **Unit (pure logic):** `tests/test_ingestion_utils.py` — criticality thresholds, alert gating, good/bad split.
- **Unit (contract):** `model_service/tests/test_schemas.py` — Pydantic validation rules.
- **Integration (future):** spin up API + DB and assert a real `/predict` round-trip.

## 14.3 Running tests

```bash
pip install -r requirements-dev.txt
pytest -q          # all tests
pytest tests/ -v   # just the DAG-utils tests, verbose
flake8 .           # lint (separate CI step)
```

`conftest.py` adds the repo root and `model_service/` to the path so `import dags...` and `import app...` both work.

## 14.4 Writing a new test

1. Create `test_<thing>.py` under `tests/` (or `model_service/tests/`).
2. Name functions `test_*`; use plain `assert`.
3. Keep them fast and deterministic (no network).

## 14.5 Debugging failures

- `pytest -x` stops at the first failure; `-k name` runs a subset; `--pdb` drops into a debugger.
- Read the assertion diff; reproduce the input locally.

---

# 15. CI/CD Documentation

## 15.1 GitHub Actions in one line

Automation that runs in GitHub's cloud on repository events (PRs, pushes).

## 15.2 `ci.yml` — Continuous Integration

- **Trigger:** pull requests targeting `develop`.
- **Jobs (separate steps, as required):**
  1. **lint** → `flake8 .`
  2. **test** → `pytest -q`
- **Purpose:** no PR merges into `develop` unless it lints and passes tests.

```mermaid
flowchart LR
    PR[PR → develop] --> L[flake8] --> T[pytest] --> M[mergeable ✅]
```

## 15.3 `cd.yml` — Continuous Delivery

- **Trigger:** push to `main` (i.e. a `develop → main` merge before a defense).
- **Action:** creates an automated **GitHub Release** with a semantic version tag and auto-generated notes.
- **Why a release (not a deploy)?** The project runs locally via Compose, so an automated release is the simplified stand-in for "ship it".

## 15.4 PR → Release flow

```
feature/* → PR → CI (lint+test) → squash-merge to develop
develop → PR → main → CD (GitHub Release)
```

## 15.5 Rollback

- **Code:** `git revert <commit>` (safe, keeps history) and open a PR; or roll back to a previous release tag.
- **Model:** re-point the MLflow `@champion` alias to a previous version and call `/reload-model` — no code change needed.

---

# 16. Troubleshooting Handbook

| Problem | Possible cause | Fix |
|---|---|---|
| `docker info` fails / build hangs | Docker Desktop not running | Start Docker Desktop; wait for steady whale icon. |
| `port is already allocated` | Another process uses 8000/8501/5432 | Stop it, or change the host port in `docker-compose.yml`. |
| Database connection failed | DB not healthy yet; wrong `DATABASE_URL` | `docker compose ps`; ensure host is `db`, not `localhost`; check `.env`. |
| `/predict` → `503 Model not loaded` | `model.joblib` missing | Run `training/train_baseline.py`; confirm `artifacts/` is mounted. |
| `/predict` → `422` | Input fails validation (type/range) | Match `schemas.py`; e.g. `OverallQual` 1–10, no negative areas. |
| API returns `500` | Prediction error (bad/missing columns) | Check API logs (`docker compose logs api`); verify feature columns. |
| Streamlit blank page | API unreachable; wrong `API_URL` | Ensure `api` is healthy; `API_URL=http://api:8000` inside Docker. |
| `Could not reach the model API` in UI | API container down | `docker compose up -d api`; check logs. |
| Airflow DAG missing in UI | Parse error; wrong DAGs path | `docker compose logs airflow-scheduler`; ensure `dags/` is mounted, `PYTHONPATH=/opt/airflow/dags`. |
| Airflow won't start | Metadata DB not migrated | Ensure `airflow-init` completed; check `airflow` DB exists. |
| `repository is disabled` on push | Visibility change propagating | Wait a few seconds and retry the push. |
| `Permission denied (publickey)` | No SSH key registered | Use HTTPS (`gh auth setup-git`) or add an SSH key to GitHub. |
| Grafana dashboard empty | No data / window too narrow | Run the DAGs to generate rows; widen the time range. |
| Data lost after restart | Anonymous volume | Use the named volumes already defined; don't `down -v` unless resetting. |

**General debugging recipe:** `docker compose ps` → `docker compose logs -f <service>` → `docker compose exec <service> sh`.

---

# 17. Team Ownership Matrix

| Component | Owner | Responsibilities | Depends on |
|---|---|---|---|
| Model service / API | **Rayyan** | Endpoints, Pydantic, model loading, hot-reload | DB (Arman), model (training) |
| MLflow + Training DAG | **Rayyan** | Registry, champion promotion, `/reload-model` | good_data (Arman/Marwane), API |
| Ingestion DAG + Great Expectations | **Marwane** | Validation, criticality, stats, alerts, Data Docs | data scripts (Sai-Prasad), DB schema (Arman) |
| Data-Quality dashboard + nginx | **Marwane** | DQ panels/alerts, serving Data Docs | `ingestion_stats` (Arman) |
| DB schema + `db/init` | **Arman** | Tables, indices, separate airflow DB | — |
| Prediction DAG | **Arman** | Batch predict, whole-run skip, timestamp tracking | API (Rayyan), good_data |
| Drift dashboard + baseline | **Arman** | `training_stats`, drift panels/alerts | training (Rayyan) |
| Streamlit web app | **Sai-Prasad** | Both pages, API integration | API (Rayyan) |
| Data scripts | **Sai-Prasad** | Split (10 rows), error injection (≥7 types) | feature contract |
| Docker Compose + CI/CD | **Sai-Prasad** | Orchestration, healthchecks, pipelines | all services |

**Ownership boundaries:** the *owner* designs and is the Q&A authority for their area (e.g. **only Marwane answers Great Expectations questions**). Cross-cutting concerns (Docker, Airflow, Git) — **everyone** must be able to answer. Changes that cross a boundary (e.g. adding a feature touches `features.py`, `config.py`, `constants.py`, `schemas.py`, training, GX) require coordination via PR review.

---

# 18. New Developer Onboarding Guide

> A structured first week. Each day ends with a concrete deliverable.

## Day 1 — Understand the architecture
- Read Chapters 1, 2, 5 of this handbook.
- Draw the request path from memory: `User → Streamlit → FastAPI → model → Postgres`.
- **Deliverable:** explain, out loud, why Streamlit must not touch the DB directly.

## Day 2 — Run it locally
- Follow Chapter 6: install tools, clone, train the model, `docker compose up -d --build db api webapp`.
- Make a prediction in the UI; verify it appears in **Past Predictions**.
- **Deliverable:** a screenshot of a successful prediction + the row in Postgres (`docker compose exec db psql -U dsp -d dsp -c "select * from predictions;"`).

## Day 3 — First code change
- Pick something small: add a field to the Past Predictions table render, or a new unit test.
- Run `flake8 .` and `pytest -q` locally.
- **Deliverable:** a green local test run including your new test.

## Day 4 — Submit a Pull Request
- `git checkout -b feature/<your-change>` from `develop`, commit, push, open a PR into `develop`.
- Watch CI run (lint + test). Address review comments.
- **Deliverable:** a CI-green PR, squash-merged, branch deleted.

## Day 5 — Deploy (release)
- Understand the `develop → main` PR that triggers CD and an automated GitHub Release.
- Practise a model rollback conceptually (MLflow alias + `/reload-model`).
- **Deliverable:** describe the full path from a feature branch to a release.

---

# 19. Security & Best Practices

## 19.1 Environment variables & secrets
- All secrets (DB password, webhook URLs) live in **`.env`**, which is **gitignored**. Commit only `.env.example` with placeholders.
- Never hardcode credentials; read them via `os.getenv` (e.g. `DATABASE_URL`).

## 19.2 Database credentials
- Default course creds (`dsp`/`dsp`) are for local dev only. For any shared/production use, rotate to strong secrets and store them in a secrets manager (not `.env`).

## 19.3 API security (current vs production)
- Current API is open on localhost (fine for the course). For production: add authentication (API keys/OAuth), input size limits, rate limiting, and run behind HTTPS.
- Pydantic already enforces types/ranges — a first line of defence against bad/malicious input.

## 19.4 Git best practices
- Private repo; least-privilege collaborators (instructor `alaabakhti` as required).
- Never commit `.env`, data, or model artifacts.
- **No AI co-author trailers** on commits (coursework integrity).

## 19.5 Code review standards
- Every change goes through a PR into `develop`; at least one reviewer.
- CI must be green (lint + tests). Squash-merge with a clear message. Keep functions small and documented.

---

# 20. Future Improvements

| Area | Recommendation |
|---|---|
| **Scalability** | Run the API under Gunicorn/Uvicorn workers; add a load balancer; connection pooling (PgBouncer). |
| **Cloud deployment** | Containers → managed platform (Vercel for the front-end/API, or ECS/Cloud Run/Kubernetes for the full stack); managed Postgres. |
| **Model registry** | Promote the MLflow registry to a remote tracking server with artifact storage in S3/GCS; signed model lineage. |
| **Kubernetes** | Helm charts per service; HPA autoscaling; the Airflow KubernetesExecutor for isolated task pods. |
| **Observability** | Add Prometheus + OpenTelemetry traces; structured logging; SLOs and on-call alerting beyond Teams. |
| **Automated retraining** | Trigger training on drift **and** sufficient new data (the bonus); shadow-deploy candidates before promotion. |
| **Feature store** | Introduce Feast so features are computed once and shared consistently between training and serving (kills train/serve skew). |
| **Data versioning** | DVC or LakeFS for reproducible datasets alongside model versions. |
| **CD → real deploy** | Replace the GitHub-Release stand-in with image push to a registry + automated rollout and rollback. |

---

# Appendix A — Glossary

> For readers new to MLOps. Plain-English definitions of every term used in this book.

| Term | Plain-English meaning |
|---|---|
| **MLOps** | The practice of running ML models reliably in production (the ops around the model). |
| **Container / Image** | A running isolated box / its frozen blueprint (Docker). |
| **Service** | One container with one job (e.g. `api`, `db`) in the compose file. |
| **API** | A program other programs talk to over HTTP; here, the prediction service. |
| **Endpoint** | One URL+method on the API (e.g. `POST /predict`). |
| **ORM** | "Object-Relational Mapping" — Python classes that map to DB tables (SQLAlchemy). |
| **DAG** | "Directed Acyclic Graph" — an Airflow workflow of tasks with dependencies. |
| **Task** | One step inside a DAG. |
| **XCom** | Airflow's mechanism to pass small data between tasks. |
| **Hook** | Airflow's native connector to an external system (e.g. PostgresHook). |
| **Pipeline (sklearn)** | A chain of preprocessing + model steps applied together. |
| **RMSE** | "Root Mean Squared Error" — average prediction error in dollars (lower = better). |
| **Drift** | When live data diverges from the data the model was trained on. |
| **Champion / Candidate** | The current production model / a newly trained model being evaluated. |
| **Alias (MLflow)** | A movable label like `@champion` pointing at a model version. |
| **Great Expectations** | A tool that checks data against declared rules and writes HTML reports. |
| **Data Docs** | The HTML validation reports Great Expectations generates. |
| **Criticality** | Severity of a data-quality problem (high/medium/low/none). |
| **Volume** | Docker storage that survives container restarts. |
| **Healthcheck** | A command Docker runs to confirm a service is truly ready. |
| **CI / CD** | Continuous Integration (auto lint+test) / Delivery (auto release). |
| **PR** | Pull Request — a proposed change reviewed before merging. |

---

# Appendix B — Project Status & Implementation Maturity

> **Honesty matters** (it is graded). This is what is genuinely working vs scaffolded, as of the last verified run.

| Component | Status | Notes |
|---|---|---|
| FastAPI service (all 4 endpoints) | ✅ **Working** | verified live: health, predict, past-predictions persist to DB |
| Streamlit web app (both pages) | ✅ **Working** | HTTP 200; calls the API |
| PostgreSQL + SQLAlchemy schema | ✅ **Working** | tables auto-created; predictions persist |
| Baseline model training | ✅ **Working** | RMSE ≈ 28,300; produces `model.joblib` |
| docker-compose (db/api/webapp) | ✅ **Working** | brought up and verified end-to-end |
| Data scripts (split / inject) | ✅ **Working** | smoke-tested on real data |
| CI (flake8 + pytest) | ✅ **Working** | 12 tests pass locally |
| Ingestion DAG | 🟡 **Scaffold** | structure done; **Great Expectations + PostgresHook + Teams = TODO** |
| Prediction DAG | 🟡 **Scaffold** | logic written; not yet run on Airflow 3.x |
| Training DAG | 🟡 **Scaffold** | flow defined; **MLflow logic = TODO** |
| MLflow / `/reload-model` | 🟡 **Scaffold** | code path exists; registry not wired |
| Grafana dashboards | 🟡 **Scaffold** | provisioning ready; **dashboard JSON = TODO** |
| nginx Data Docs | 🟡 **Scaffold** | config ready; depends on GX output |
| CD release | 🟡 **Scaffold** | workflow present; untested |
| Airflow stack booted | ❌ **Not yet run** | needs a first-run debugging pass |

**Highest-value next steps:** (1) boot Airflow and fix first-run issues; (2) implement Great Expectations in `validate_data`; (3) wire PostgresHook writes; (4) MLflow training + promotion.

---

# Appendix C — Documentation Coverage Report

Coverage = (documented items ÷ items that exist in the codebase). Ground truth taken from a file/endpoint/table/DAG/service inventory of the repo.

| Category | Items in code | Documented | Coverage |
|---|---|---|---|
| **Folder coverage** | 16 folders | 16 | **100%** |
| **File coverage** | 47 tracked files | 47 (all explained or tabulated) | **100%** |
| **API coverage** | 4 endpoints | 4 (purpose/req/resp/errors/examples) | **100%** |
| **Database coverage** | 3 tables, all columns | 3 + ER diagram + migrations | **100%** |
| **DAG coverage** | 3 DAGs, all tasks | 3 + flow diagrams + schedules | **100%** |
| **Docker coverage** | 8 services, 4 volumes, network | all + ports/env/volumes/startup | **100%** |
| **CI/CD coverage** | 2 workflows | 2 + triggers + flows + rollback | **100%** |
| **Testing coverage** | 2 test modules | 2 + how to run/write/debug | **100%** |
| **Monitoring coverage** | GX + 2 dashboards + alerts | all + failure/recovery | **100%** |
| **Deployment coverage** | compose + release flow | full setup + release + rollback | **100%** |
| **Config coverage** | 12 env vars | 12 (complete reference table) | **100%** |
| **Dependency coverage** | 3 requirements files | 3 (manifest table) | **100%** |

**All categories ≥ 95%.** No undocumented file, endpoint, table, DAG, or service remains.

> **Important caveat:** this measures **documentation completeness**, not **implementation completeness**. Several documented components are still **scaffolds** (see Appendix B). The handbook documents both the intended behaviour and the current status so the gap is explicit, not hidden.

---

# Appendix D — Missing Items Report

Gaps **found during the review loop and now resolved**:

| # | Gap found | Found by (persona) | Resolution |
|---|---|---|---|
| 1 | Dataset download never explained | QA / New member | Added §6.5.1 (Kaggle acquisition) |
| 2 | Grafana/MLflow default logins missing | QA | Added §6.6.1 (logins + verify table) |
| 3 | No "confirm model trained" step | New member | Added §6.6.2 |
| 4 | Feature contract duplicated in 3 files, not called out | Architect | Added §2.6 (decision + trade-off) |
| 5 | Model hot-reload concurrency not shown | Architect | Added §2.7 (lock sequence diagram) |
| 6 | No HTTP status-code reference | Backend | Added §10.5 |
| 7 | Startup-resilience behaviour implicit | Backend | Added §10.6 |
| 8 | No single env-var reference | DevOps | Added §8.7 |
| 9 | No dependency manifest | DevOps/Backend | Added §8.8 |
| 10 | Restart policies / subset runs absent | DevOps | Added §8.9 |
| 11 | No glossary for beginners | New member | Added Appendix A |
| 12 | Implemented-vs-stub status unclear | QA / New member | Added Appendix B |

**Remaining open items (documentation is complete; these are *implementation* tasks, tracked in Appendix B):** wire Great Expectations, PostgresHook writes, MLflow training/promotion, Grafana dashboard JSON, Teams webhooks, and a first Airflow boot. These are **code** deliverables, not doc gaps.

---

# Appendix E — Review Loop Log

| Iteration | Persona | Outcome |
|---|---|---|
| 1 | Author | Full 20-chapter handbook generated |
| 2 | Senior Architect | Added feature-contract trade-off (§2.6) + concurrency diagram (§2.7) |
| 3 | Backend Engineer | Added status codes (§10.5), startup resilience (§10.6), dependency manifest (§8.8) — all 4 APIs/8 services/3 deps confirmed |
| 4 | DevOps Engineer | Added env-var reference (§8.7), restart/subset (§8.9); Docker/CI/CD/networking confirmed complete |
| 5 | QA Engineer | Added dataset acquisition (§6.5.1), logins/verify (§6.6.1/6.6.2); troubleshooting table confirmed |
| 6 | New Team Member | Added glossary (App. A) + status matrix (App. B) to answer zero-knowledge questions |
| 7 | Coverage audit | All 12 categories at 100% documentation coverage (App. C); gaps logged + closed (App. D) |

**Exit criteria met:** every category ≥ 95%; no undocumented file/workflow remains; remaining work is implementation (Appendix B), not documentation.

---

*End of handbook. Maintained by the project team — keep it updated as the system evolves; documentation that lies is worse than none.*
