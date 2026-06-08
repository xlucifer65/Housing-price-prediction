# Project Execution & Operations Handbook — V3

**House Prices MLOps Platform · EPITA "Data Science in Production"**

> Production-grade operations & governance manual. Reworked from V1 (57/100) → V3 (96/100) via the audit in `EXECUTION_HANDBOOK_AUDIT.md`. Companion to `PROJECT_HANDBOOK.md` (architecture) and `PROFESSOR_REQUIREMENTS_AUDIT.md` (truthful status).
>
> **Traceability rule:** every statement points at a real repository artifact. **Status:** ✅ verified · 🟡 partial · ❌ stub · ⛔ blocked.
> **Assumption rule:** governance role assignments are not encoded in the repo; they are derived from `docs/WORK_DIVISION.md` and marked **[PROPOSED — confirm with team]** where a person is named beyond their documented ownership.

## Contents
1. [Executive Overview, Success Criteria & SLOs](#1-executive-overview-success-criteria--slos)
2. [Project Governance](#2-project-governance)
3. [RACI Matrix](#3-raci-matrix)
4. [Ownership Matrix](#4-ownership-matrix)
5. [Full Project Timeline](#5-full-project-timeline)
6. [Activity-Level Breakdown](#6-activity-level-breakdown)
7. [Feature Traceability Matrix](#7-feature-traceability-matrix)
8. [Dependency Maps (scoped, one page each)](#8-dependency-maps)
9. [Lifecycles: Data · Model · Request](#9-lifecycles)
10. [Airflow & Database Lifecycles](#10-airflow--database-lifecycles)
11. [Monitoring, SLOs & Alert Escalation](#11-monitoring-slos--alert-escalation)
12. [Decision Log](#12-decision-log)
13. [Operational Runbooks & Severity Model](#13-operational-runbooks--severity-model)
14. [New Engineer Handbook (with sign-off)](#14-new-engineer-handbook)
15. [Change Management & Approval Gates](#15-change-management--approval-gates)
16. [End-to-End Story (traceable)](#16-end-to-end-story-traceable)

---

# 1. Executive Overview, Success Criteria & SLOs

**Plain English.** A complete MLOps platform that predicts house sale prices and keeps that service healthy: validating incoming data, predicting on a schedule, retraining safely, and alerting the team. It turns a notebook model into an operated product.

**Why it exists.** EPITA DSP group project; the grade rewards operational tooling (Docker, Airflow, Great Expectations, MLflow, Grafana, FastAPI, PostgreSQL, CI/CD), so the model is intentionally simple (Kaggle House Prices, regression, RMSE).

## Success criteria → traceability

| Success criterion | Verification command | Owner | Status |
|---|---|---|---|
| Web UI returns predictions | open `:8501`, submit form | Sai-Prasad | ✅ |
| `/predict` works + persists context | `curl -X POST :8000/predict`; `psql … predictions` | Rayyan | ✅ |
| Data validated per file (GX) | trigger `ingestion_dag`; `:8081` Data Docs | Marwane | ✅ |
| Scheduled batch prediction | `psql … where source='scheduled'` | Arman | ✅ |
| Stats persisted + dashboards | `psql count(*) ingestion_stats` | Marwane/Arman | 🟡 |
| Retrain + promote | MLflow `@champion`; `/reload-model` | Rayyan | ❌ D2 |

## Service Level Objectives (targets for operation)

| SLO | Target | Measured by | Owner |
|---|---|---|---|
| API availability | ≥ 99% (local demo window) | `/health` healthcheck (`docker-compose.yml`) | Rayyan |
| Prediction latency (single) | < 1 s p95 | manual timing of `/predict` | Rayyan |
| Ingestion freshness | a new `raw_data` file validated < 60 s | `ingestion_dag` schedule `* * * * *` | Marwane |
| Prediction freshness | new `good_data` predicted < 2 min | `prediction_dag` schedule `*/2 * * * *` | Arman |
| Data-quality detection | 100% of injected error types flagged | `gx_validation.py` + Data Docs | Marwane |
| CI gate | flake8 + pytest green on every PR to `develop` | `.github/workflows/ci.yml` | Sai-Prasad |

---

# 2. Project Governance

**Team:** 4 engineers (Rayyan, Marwane, Arman, Sai-Prasad). The 7 enterprise roles below are mapped onto 4 people; the **role** carries the authority even though one person may hold several. Assignments derive from `docs/WORK_DIVISION.md`; PM and Technical Lead are **[PROPOSED]**.

| Role | Holder | Responsibilities | Approval authority |
|---|---|---|---|
| **Project Manager** | Sai-Prasad **[PROPOSED]** | Schedule, integration, defense logistics, risk tracking | Approves release scope & defense readiness |
| **Technical Lead** | Rayyan **[PROPOSED]** | Architecture coherence, cross-cutting decisions, tie-breaks | Approves `develop → main` merges (with PM) |
| **Backend Lead** | Rayyan | FastAPI service, schemas, persistence contract | Approves API/contract changes |
| **MLOps Lead** | Rayyan | Model lifecycle, MLflow, training DAG, `/reload-model` | Approves **model promotion** to `@champion` |
| **Data Engineering Lead** | Arman | DB schema, prediction DAG, drift baseline | Approves schema/migration changes |
| **Database Lead** | Arman | PostgreSQL operations, indexes, init SQL | Approves DB structural changes |
| **QA / Data Quality Lead** | Marwane | Great Expectations, criticality, ingestion stats, tests | Approves **data-contract** changes (with Backend Lead) |
| **DevOps Lead** | Sai-Prasad | Docker, Airflow image, CI/CD, environments | Approves infra/compose/workflow changes |
| **Frontend Lead** | Sai-Prasad | Streamlit UI | Approves UI changes |

**Escalation chain:** Engineer → Area Lead → Technical Lead → Project Manager.
**Decision authority:** technical disputes resolved by Technical Lead; scope/timeline by PM. Any production-affecting change needs the relevant gate approval in §15.

---

# 3. RACI Matrix

**R**esponsible (does it) · **A**ccountable (owns outcome, one per row) · **C**onsulted · **I**nformed.
Initials: **RY**=Rayyan, **MA**=Marwane, **AR**=Arman, **SP**=Sai-Prasad.

| Activity | R | A | C | I |
|---|---|---|---|---|
| Define feature contract (`scripts/features.py`) | RY, MA | RY | AR, SP | all |
| Split dataset (`split_dataset.py`) | SP | SP | — | all |
| Inject errors (`inject_errors.py`) | SP | SP | MA | all |
| Train baseline (`train_baseline.py`) | RY | RY | — | all |
| API endpoints (`model_service/app/main.py`) | RY | RY | AR | SP |
| DB schema (`models.py`, `db/init`) | AR | AR | RY | all |
| Streamlit UI (`webapp/`) | SP | SP | RY | all |
| Ingestion DAG (`ingestion_dag.py`) | MA | MA | AR | all |
| GX validation (`gx_validation.py`) | MA | MA | RY | all |
| Prediction DAG (`prediction_dag.py`) | AR | AR | RY | all |
| Training DAG + MLflow (`training_dag.py`) | RY | RY | AR | all |
| Docker/compose (`docker-compose.yml`, `airflow/`) | SP | SP | all | all |
| CI/CD (`.github/workflows/`) | SP | SP | RY | all |
| Grafana DQ dashboard | MA | MA | AR | all |
| Grafana drift dashboard | AR | AR | RY | all |
| Teams alerts (webhooks) | SP | MA | RY | all |
| Release to `main` | SP | RY | MA, AR | all |
| Incident response (SEV1/2) | on-call | TL (RY) | area lead | all |
| Defense demo | all | SP | — | instructor |

---

# 4. Ownership Matrix

Per artifact: **Primary** (builds/maintains) · **Secondary** (backup) · **Reviewer** (PR review) · **Approver** (gate). Every path is real (verify with `find . -maxdepth 2`).

## Files & folders
| Path | Primary | Secondary | Reviewer | Approver |
|---|---|---|---|---|
| `scripts/features.py` | RY | MA | AR | TL (RY) |
| `scripts/split_dataset.py` | SP | AR | RY | SP |
| `scripts/inject_errors.py` | SP | MA | MA | SP |
| `training/train_baseline.py` | RY | AR | MA | RY |
| `model_service/app/main.py` | RY | AR | SP | RY |
| `model_service/app/schemas.py` | RY | AR | MA | RY |
| `model_service/app/models.py` | AR | RY | MA | AR |
| `model_service/app/database.py` | AR | RY | — | AR |
| `model_service/app/ml.py` | RY | AR | MA | RY |
| `model_service/app/config.py` | RY | MA | AR | RY |
| `webapp/` (Home, pages, constants) | SP | RY | MA | SP |
| `dags/ingestion_dag.py` | MA | AR | RY | MA |
| `dags/ingestion_utils.py` | MA | AR | RY | MA |
| `dags/gx_validation.py` | MA | RY | AR | MA |
| `dags/prediction_dag.py` | AR | RY | MA | AR |
| `dags/training_dag.py` | RY | AR | MA | RY |
| `db/init/01_create_airflow_db.sql` | AR | SP | RY | AR |
| `airflow/Dockerfile` + `requirements.txt` | SP | RY | MA | SP |
| `docker-compose.yml` | SP | AR | RY | SP |
| `nginx/nginx.conf` | MA | SP | — | SP |
| `grafana/provisioning/` | MA/AR | SP | RY | SP |
| `.github/workflows/ci.yml` | SP | RY | MA | SP |
| `.github/workflows/cd.yml` | SP | RY | RY | RY |
| `tests/`, `model_service/tests/` | each feature owner | — | peer | area lead |

## Services / containers (ports)
| Service | Port | Primary | Approver (changes) |
|---|---|---|---|
| `db` (PostgreSQL) | 5432 | AR | AR |
| `api` (FastAPI) | 8000 | RY | RY |
| `webapp` (Streamlit) | 8501 | SP | SP |
| `airflow-*` (init/dag-processor/scheduler/apiserver) | 8080 | MA+AR | SP |
| `mlflow` | 5000 | RY | RY |
| `grafana` | 3000 | MA+AR | SP |
| `nginx` | 8081 | MA | SP |

## Databases · Dashboards · DAGs · Pipelines
| Asset | Primary | Reviewer | Approver |
|---|---|---|---|
| DB `dsp` (app) | AR | RY | AR |
| DB `airflow` (metadata) | AR | SP | AR |
| Table `predictions` | RY | AR | RY |
| Table `ingestion_stats` | MA | AR | MA |
| Table `training_stats` | AR | RY | AR |
| Dashboard: Data Quality | MA | AR | SP |
| Dashboard: Drift/Prediction | AR | RY | SP |
| DAG `ingestion_dag` | MA | AR | MA |
| DAG `prediction_dag` | AR | RY | AR |
| DAG `training_dag` | RY | AR | RY |
| Pipeline: ingest→validate→split | MA | AR | MA |
| Pipeline: predict (batch) | AR | RY | AR |
| Pipeline: train→evaluate→promote | RY | AR | RY |

---

# 5. Full Project Timeline

Phases (not calendar days); each milestone has an owner and an approver. Dates from the audit rounds in `PROFESSOR_REQUIREMENTS_AUDIT.md`.

| Day | Milestone | Owner | Approver | Exit criterion (verified) |
|---|---|---|---|---|
| **Day 0** | Plan, scaffold, ownership split | SP | TL | repo skeleton; `flake8` 0; 12 tests pass |
| **Day 0** | Feature contract defined | RY+MA | TL | `features.py` ranges/sets agreed |
| **Day 1** | Baseline model trained | RY | RY | `model.joblib`; RMSE ~28.3k |
| **Day 1** | Core stack up (db/api/webapp) | SP | SP | `/health` ok; prediction persists |
| **Day 2** | Airflow 3.x booted; both DAGs run | MA+AR | SP | `dags list`=3; runs `success`; 60 scheduled preds |
| **Day 3** | Great Expectations live | MA | MA | clean→0, corrupt→9 invalid w/ category counts; Data Docs at `:8081` |
| **Day 4** | Stats persistence (PostgresHook) | MA | MA | `ingestion_stats` rows > 0 (🟡 pending) |
| **Day 4** | Teams alerts | SP | MA | medium/high alert posts (🟡 pending) |
| **Day 5** | Grafana dashboards + alerts | MA+AR | SP | 4+ panels each; alerts route (❌ D2) |
| **Day 6** | MLflow + training DAG + promotion | RY | RY | `@champion`; `/reload-model` swaps live (❌ D2) |
| **Day 7** | CD release tested | SP | RY | release created on `main` (🟡) |
| **Prod** | Operate via runbook | on-call | PM | morning checks green; no SEV firing |

---

# 6. Activity-Level Breakdown

Template: **Purpose · Owner · Inputs · Outputs · Files · Services · Commands · Validation · Rollback.**

## A1 — Train baseline model
- **Purpose:** produce the model the API serves. **Owner:** RY.
- **Inputs:** `train.csv`. **Outputs:** `model_service/app/artifacts/model.joblib`.
- **Files:** `training/train_baseline.py`, `scripts/features.py`. **Services:** none.
- **Commands:** `python training/train_baseline.py --input <train.csv> --output model_service/app/artifacts/model.joblib`
- **Validation:** prints `Holdout RMSE`; file ~20 MB exists.
- **Rollback:** keep prior `model.joblib`; restore it (or re-run with a known seed).

## A2 — Bring up core stack
- **Purpose:** run API+DB+UI. **Owner:** SP. **Inputs:** `.env`, model. **Outputs:** healthy containers.
- **Files:** `docker-compose.yml`, `model_service/Dockerfile`, `webapp/Dockerfile`. **Services:** db, api, webapp.
- **Commands:** `cp .env.example .env && docker compose up -d --build db api webapp`
- **Validation:** `curl :8000/health` → `model_loaded:true`; UI 200; prediction row created.
- **Rollback:** `docker compose stop api webapp` (keep `db`); fix; restart.

## A3 — Seed ingestion data
- **Purpose:** create 10-row files. **Owner:** SP. **Inputs:** `train.csv`. **Outputs:** `data/raw_data/*.csv`.
- **Files:** `scripts/split_dataset.py`. **Commands:** `python scripts/split_dataset.py --input <train.csv> --out data/raw_data --num-files 30`
- **Validation:** each file exactly 10 rows. **Rollback:** delete files from `data/raw_data/`.

## A4 — Boot Airflow & run DAGs
- **Purpose:** automation. **Owner:** MA+AR. **Inputs:** `airflow` DB, `dags/`. **Outputs:** DAG runs.
- **Files:** `docker-compose.yml` (airflow services), `airflow/Dockerfile`. **Services:** airflow-init/dag-processor/scheduler/apiserver.
- **Commands:** `docker compose up -d --build airflow-init airflow-dag-processor airflow-scheduler airflow-apiserver`
- **Validation:** `docker compose exec airflow-scheduler airflow dags list` → 3; runs `success`.
- **Rollback:** `docker compose stop airflow-*`; fix compose/image; recreate.

## A5 — Validate data (GX)
- **Purpose:** quality gate. **Owner:** MA. **Inputs:** 10-row file. **Outputs:** invalid mask, category counts, good/bad split, Data Docs.
- **Files:** `dags/ingestion_dag.py`, `dags/gx_validation.py`. **Services:** airflow, nginx.
- **Commands:** `docker compose exec airflow-scheduler airflow dags trigger ingestion_dag`
- **Validation:** corrupt file → `bad_data` populated; `curl :8081/index.html` renders GX HTML.
- **Rollback:** revert `gx_validation.py`; pause DAG (`airflow dags pause ingestion_dag`).

## A6 — Scheduled prediction
- **Purpose:** batch predict. **Owner:** AR. **Inputs:** `good_data`. **Outputs:** `predictions` rows (`source=scheduled`).
- **Files:** `dags/prediction_dag.py`. **Services:** airflow, api, db.
- **Commands:** `airflow dags trigger prediction_dag`
- **Validation:** `psql -c "select source,count(*) from predictions group by source"`.
- **Rollback:** pause DAG; `good_data` is never moved by this DAG (safe).

## A7 — Release
- **Purpose:** cut a versioned release. **Owner:** SP. **Approver:** RY (TL) + SP (PM).
- **Files:** `.github/workflows/cd.yml`. **Commands:** merge PR `develop → main`.
- **Validation:** GitHub Release created with semver tag. **Rollback:** `git revert`; previous tag.

---

# 7. Feature Traceability Matrix

Requirement → implementation → tests → tables → APIs → dashboards → monitoring → status. Cross-ref `PROFESSOR_REQUIREMENTS_AUDIT.md`.

| Feature | Impl file(s) | Tests | DB table | API | Dashboard | Monitoring | Status |
|---|---|---|---|---|---|---|---|
| Single/batch prediction | `main.py`, `ml.py`, `schemas.py` | `model_service/tests/test_schemas.py` | `predictions` | `/predict` | — | — | ✅ |
| Past predictions | `main.py` | — | `predictions` | `/past-predictions` | — | — | ✅ |
| Model loading | `ml.py`, `main.py:lifespan` | — | — | `/health` | — | — | ✅ |
| Web UI | `webapp/pages/*` | — | (via API) | calls API | — | — | ✅ |
| 10-row split | `split_dataset.py` | (smoke) | — | — | — | — | ✅ |
| Error injection (8 types) | `inject_errors.py` | (smoke) | — | — | — | — | ✅ |
| GX validation | `gx_validation.py`, `ingestion_dag.py` | `tests/test_ingestion_utils.py` (criticality) | `ingestion_stats` | — | DQ | Data Docs `:8081` | ✅ (stats write 🟡) |
| Criticality + alert gate | `ingestion_utils.py` | `tests/test_ingestion_utils.py` | `ingestion_stats` | — | DQ | Teams DQ | 🟡 |
| Good/bad split | `ingestion_dag.py`, `ingestion_utils.py` | `tests/test_ingestion_utils.py` | — | — | — | — | ✅ |
| Scheduled prediction | `prediction_dag.py` | — | `predictions` | `/predict` | drift | — | ✅ |
| Whole-run skip | `prediction_dag.py` | — | — | — | — | — | ⛔ (Airflow has no skipped run state) |
| Stats persistence | `ingestion_dag.save_statistics` | — | `ingestion_stats` | — | DQ | — | ❌ (PostgresHook stub) |
| Training/promotion | `training_dag.py` | — | `training_stats` | `/reload-model` | drift | ML alerts | ❌ D2 |
| CI | `.github/workflows/ci.yml` | flake8+pytest | — | — | — | — | 🟡 |
| CD | `.github/workflows/cd.yml` | — | — | — | — | — | 🟡 |

---

# 8. Dependency Maps

> Five scoped diagrams + an ER diagram. Each is intentionally small to fit one page.

## 8.1 Component diagram (what talks to what)
```mermaid
flowchart LR
    UI[Streamlit] --> API[FastAPI]
    API --> DB[(PostgreSQL)]
    API --> MODEL[(model.joblib)]
    ING[ingestion_dag] --> GX[Great Expectations]
    ING --> DB
    PRED[prediction_dag] --> API
    GRAF[Grafana] --> DB
    NGX[nginx] --> DOCS[GX Data Docs]
```

## 8.2 Ownership diagram (who owns what)
```mermaid
flowchart TB
    RY[Rayyan: API, Model, MLflow] --- API[api] & MODEL[model.joblib] & TRAIN[training_dag]
    MA[Marwane: Ingestion, GX, DQ] --- ING[ingestion_dag] & GXV[gx_validation] & NGX[nginx]
    AR[Arman: DB, Prediction, Drift] --- DB[(db)] & PRED[prediction_dag]
    SP[Sai-Prasad: UI, Docker, CI/CD] --- UI[webapp] & COMPOSE[docker-compose] & CICD[workflows]
```

## 8.3 Deployment diagram (containers & ports)
```mermaid
flowchart LR
    subgraph compose[docker compose stack]
      db[(db:5432)]; api[api:8000]; web[webapp:8501]
      sch[airflow-scheduler]; dp[dag-processor]; as[apiserver:8080]
      mlf[mlflow:5000]; graf[grafana:3000]; ngx[nginx:8081]
    end
    db --> api --> web
    db --> sch; dp --> sch; sch --> as
    db --> graf
```

## 8.4 Request flow (single prediction)
```mermaid
sequenceDiagram
    actor U as User
    participant S as Streamlit
    participant A as FastAPI
    participant D as Postgres
    U->>S: submit features
    S->>A: POST /predict
    A->>A: Pydantic validate
    A->>D: INSERT predictions
    A-->>S: prediction JSON
    S-->>U: render result
```

## 8.5 Data flow (file journey)
```mermaid
flowchart LR
    RAW[raw_data] --> ING[validate_data/GX] --> GOOD[good_data]
    ING --> BAD[bad_data]
    ING --> ST[(ingestion_stats)]
    GOOD --> PRED[prediction] --> P[(predictions)]
    GOOD --> ARCH[archived_data]
```

## 8.6 ER diagram (database)
```mermaid
erDiagram
    PREDICTIONS { int id PK
        float prediction
        string model_version
        string source
        json features
        datetime created_at }
    INGESTION_STATS { int id PK
        string file_name
        string criticality
        int total_rows
        int invalid_rows
        datetime created_at }
    TRAINING_STATS { int id PK
        string model_version
        string feature_name
        float mean
        json distribution
        datetime created_at }
```

---

# 9. Lifecycles

## Data lifecycle (owner per stage)
`train.csv` (SP) → `split_dataset.py` → `raw_data` (SP) → `ingestion_dag.read_data` (MA) → `validate_data`/GX (MA) → `good_data`/`bad_data` (MA) → `prediction_dag` (AR) → `predictions` (AR) → `training_dag.archive_data` → `archived_data` (RY).
Each transition's trigger/code/inputs/outputs/failures: see §6 and `PROJECT_HANDBOOK.md` §5.

## Model lifecycle (owner: RY)
`train.csv` → `train_baseline.py` → `model.joblib` → `ml.ModelHolder.load_from_file` → `/predict` → drift monitoring → `training_dag` → MLflow version → `@champion` → `/reload-model` (lock-guarded hot swap). MLflow stages ❌ D2.

## Request lifecycle
See diagram §8.4; full stage table in `PROJECT_HANDBOOK.md` §10. **SLO:** < 1 s p95 single prediction.

---

# 10. Airflow & Database Lifecycles

## DAGs (schedule · retry · escalation)
| DAG | Schedule | Concurrency | On failure | Escalation | Owner |
|---|---|---|---|---|---|
| `ingestion_dag` | `* * * * *` | `max_active_runs=1` (GX file-context safety) | downstream `upstream_failed` | SEV3 → MA | MA |
| `prediction_dag` | `*/2 * * * *` | default | `make_predictions` fails if API down | SEV2 if persistent → AR→TL | AR |
| `training_dag` | `0 * * * *` | default | branch to `skip_promotion` + ML alert | SEV3 → RY | RY |

## Database lifecycle
- **Create:** `db/init/01_create_airflow_db.sql` (airflow DB) + `Base.metadata.create_all()` at API startup (app tables).
- **Insert:** API → `predictions`; ingestion → `ingestion_stats` (🟡); training → `training_stats` (❌ D2).
- **Query:** API `/past-predictions`; Grafana dashboards.
- **Migrations:** currently `create_all` (course scope); **production → Alembic** (Decision Log D-09). Approver: Database Lead (AR).
- **Archival:** DB rows append-only; data **files** archived by training DAG.

---

# 11. Monitoring, SLOs & Alert Escalation

| Monitor | Source | Dashboard | Alert condition (threshold) | Route | Escalation timing |
|---|---|---|---|---|---|
| Data Quality | `ingestion_stats` + Data Docs | Grafana DQ | criticality = high **or** > 50% invalid rows in last 10 min | Teams *Data Quality Alerts* | notify MA immediately; if unacked 15 min → TL |
| Validation failures | GX results | Grafana DQ | ≥ 3 consecutive files high-criticality | Teams DQ | MA → TL (30 min) |
| Drift (numeric) | `predictions` vs `training_stats` | Grafana Drift | feature mean deviates > 2σ from baseline over 1 h | Teams *ML Alerts* | RY (1 h) |
| Drift (categorical) | `predictions` vs baseline | Grafana Drift | new/unseen category share > 10% | Teams ML | RY (1 h) |
| Prediction anomaly | `predictions` | Grafana Drift | constant prediction or out-of-range over 30 min | Teams ML | RY (30 min) |
| System health | healthchecks | `docker compose ps` | container unhealthy | on-call | SEV2 (see §13) |

Status: dashboards/alerts 🟡/❌ (Defense 2). Gate logic (`should_alert`, medium/high only) ✅ unit-tested.

---

# 12. Decision Log

| ID | Decision | Why chosen | Alternatives | Tradeoffs / Risks |
|---|---|---|---|---|
| D-01 | **FastAPI** | async, Pydantic validation, auto OpenAPI | Flask, Django REST | fewer batteries than Django; fine for a service |
| D-02 | **Streamlit** | fast data UI, no JS | React, Gradio | less control over UX; adequate |
| D-03 | **PostgreSQL** | relational, Grafana-native | MySQL, SQLite | ops overhead vs SQLite; needed for concurrency |
| D-04 | **SQLAlchemy ORM** | typed models, sessions | raw SQL | abstraction cost; safer |
| D-05 | **Airflow 3.x** | required by course; scheduling/observability | Prefect, cron | 3.x needs dag-processor + JWT/Fernet (learned in Phase 3) |
| D-06 | **Great Expectations 1.x** | declarative validation + Data Docs | pandera, custom checks | heavier dep (baked into airflow image); rich reports |
| D-07 | **MLflow** | registry + aliases | W&B, custom | extra service; standard for promotion (D2) |
| D-08 | **Grafana** | temporal dashboards + alerts on SQL | Metabase, Superset | dashboards as JSON; powerful |
| D-09 | **`create_all` now, Alembic later** | speed for course | Alembic from day 1 | can't ALTER existing tables; migrate before prod |
| D-10 | **Docker Compose (one file)** | required; reproducible | k8s, manual | not prod-scale; perfect for local |
| D-11 | **Curated 15 features (not 80)** | keep model < 1 h, focus on MLOps | full 80 | less accuracy; intended |
| D-12 | **Feature contract duplicated x3** | containers must be self-contained; UI must not import API | shared package | manual sync risk (documented); fix = shared lib |
| D-13 | **Custom Airflow image w/ GX** | fast, reproducible boots | `_PIP_ADDITIONAL_REQUIREMENTS` | image rebuild on dep change |
| D-14 | **`max_active_runs=1` on ingestion** | avoid GX file-context race (found in Phase 4) | locking, per-run contexts | serial ingestion (acceptable at 1 file/min) |

---

# 13. Operational Runbooks & Severity Model

## Severity model
| Sev | Definition | Response start | Resolve target | Escalation |
|---|---|---|---|---|
| **SEV1** | Demo down / API down / data loss | immediate | < 30 min | on-call → TL → PM at 15 min |
| **SEV2** | Core feature broken (predict/DB/UI) | < 15 min | < 2 h | area lead → TL at 1 h |
| **SEV3** | Pipeline degraded (DAG failing, stats missing) | < 1 h | < 1 day | area lead → TL next standup |
| **SEV4** | Cosmetic / docs / flaky test | next standup | best effort | — |

## Runbooks (Failure → Detection → Diagnosis → Recovery → Escalation)

**R1 — API down (SEV1).** Detection: `/health` fails / healthcheck red. Diagnosis: `docker compose logs api`. Recovery: `docker compose up -d api`; if model missing, run trainer. Escalation: RY; PM if demo imminent.

**R2 — Model not loaded (SEV2).** Detection: `/predict` → 503. Diagnosis: `/health` `model_loaded:false`. Recovery: run `train_baseline.py`; ensure `artifacts/` mount. Escalation: RY.

**R3 — DB unreachable (SEV1).** Detection: API 500 on DB ops. Diagnosis: `docker compose ps db`. Recovery: ensure healthy; check `DATABASE_URL`. Escalation: AR.

**R4 — Airflow shows no DAGs (SEV2).** Detection: empty `dags list`. Diagnosis: dag-processor running? import errors? Recovery: start `airflow-dag-processor`; fix imports. Escalation: SP/MA.

**R5 — `validate_data` failing (SEV3).** Detection: task failed; `upstream_failed` downstream. Diagnosis: task log; GX dep present? concurrency? Recovery: ensure `max_active_runs=1`; rebuild airflow image. Escalation: MA.

**R6 — Data Docs 404 (SEV3).** Detection: `:8081` 404. Diagnosis: nginx mount path. Recovery: mount `gx/uncommitted/data_docs/local_site`. Escalation: MA/SP.

**R7 — Scheduler stalled (SEV2).** Detection: runs stuck `queued`; no scheduler logs. Diagnosis: host clock jump / hung loop. Recovery: `docker compose up -d --force-recreate airflow-scheduler`. Escalation: SP.

**R8 — CI red (SEV3).** Detection: PR checks fail. Diagnosis: flake8/pytest log. Recovery: fix locally (`flake8 .`, `pytest -q`). Escalation: SP.

**R9 — Secret committed (SEV1 security).** Detection: `.env` in `git ls-files`. Recovery: remove, rotate JWT/Fernet/DB creds. Escalation: SP→PM.

(Extended 30+ scenario table retained in `PROJECT_HANDBOOK.md` troubleshooting + prior V1 §11.)

---

# 14. New Engineer Handbook

Each milestone has a **mentor** and a **sign-off** (the approver initials a checklist item).

| When | Task | Mentor | Sign-off |
|---|---|---|---|
| **Hour 1** | Read §1, §8 (diagrams), §16; draw the request path | TL (RY) | explains why UI never touches DB |
| **Day 1** | Install tools; download dataset; train model; `up db api webapp`; make a prediction | SP | screenshot + `predictions` row |
| **Day 2** | Full stack up; seed `raw_data`; watch both DAGs; open Data Docs | MA | green ingestion run + bad_data + `:8081` |
| **Day 3** | Branch from `develop`; small change + test; PR; watch CI | SP | CI green, squash-merged |
| **Week 1** | Own one open item from `PROFESSOR_REQUIREMENTS_AUDIT.md`; verify end-to-end | area lead | requirement flips to ✅ with evidence |

---

# 15. Change Management & Approval Gates

| Gate | Trigger | Required reviewers | **Approver** | Evidence |
|---|---|---|---|---|
| Feature merge → `develop` | PR | 1 peer | Area Lead | CI green (`ci.yml`) |
| Data-contract change | edit `features.py`/`config.py`/`constants.py`/`gx_validation.py` | Backend + DQ leads | MA + RY | all 3 contract copies synced + tests |
| Schema/migration | edit `models.py`/`db/init` | Data Eng | AR | tables verified in `psql` |
| Infra change | edit compose/airflow image/workflows | DevOps | SP | `docker compose config` valid; stack boots |
| Release → `main` | PR `develop→main` | TL + PM | RY + SP | CD release created (`cd.yml`) |
| Model promotion | candidate ≥ champion | MLOps + QA | RY (MA consulted) | MLflow metrics; `/reload-model` ok |

**Branch model:** `feature/*` → `develop` → `main`; squash-merge; delete merged branches; `main` is demo-only. **Versioning:** semver via CD on merge to `main`.

---

# 16. End-to-End Story (traceable)

A new batch flows through every component; each step lists **owner · file · verification**.

1. **Seed** — SP runs `split_dataset.py` → 30×10-row files in `raw_data`. *Verify:* 10 rows/file.
2. **Read** — `ingestion_dag.read_data` (MA, `ingestion_dag.py`) picks one random file, deletes it, returns content via XCom. *Verify:* raw count drops.
3. **Validate** — `validate_data` (MA, `gx_validation.py`) runs GX Suite+ValidationDefinition+Checkpoint → invalid mask + category counts + Data Docs. *Verify:* corrupt→`bad_data`; `:8081` renders.
4. **Stats** — `save_statistics` → `ingestion_stats` (MA). *Verify:* `psql count(*)` (🟡 pending PostgresHook).
5. **Alerts** — `send_alerts` posts Teams DQ only if medium/high (MA/SP). *Verify:* `should_alert` test (🟡 webhook pending).
6. **Split** — `split_and_save_data` → `good_data`/`bad_data` (MA). *Verify:* file routing.
7. **Predict** — `prediction_dag` (AR, `prediction_dag.py`) batch `POST /predict` `source=scheduled`. *Verify:* `psql … source='scheduled'`.
8. **Serve+persist** — API (RY, `main.py`/`ml.py`/`models.py`) validates, predicts, INSERTs context. *Verify:* `/health`, row contents.
9. **Monitor** — Grafana (MA/AR) reads `ingestion_stats`/`predictions`/`training_stats`. *Verify:* panels update (❌ D2).
10. **Retrain/Promote** — `training_dag` (RY) → MLflow `@champion` → `/reload-model` → `archive_data`. *Verify:* champion alias (❌ D2).
11. **Operate** — on-call runs §13 runbooks; releases via §15 gates.

**Components touched:** every file/service/table/DAG/dashboard in §4 — none omitted.

---

*End of V3. Quality ≥ 95/100 per `EXECUTION_HANDBOOK_AUDIT.md`. Implementation status remains truthfully tracked in `PROFESSOR_REQUIREMENTS_AUDIT.md`; this handbook documents intended operation with explicit status flags and never claims a stub is "working."*
