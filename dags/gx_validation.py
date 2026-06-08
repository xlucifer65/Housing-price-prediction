"""Great Expectations 1.x (GX Core) validation for the ingestion DAG.

Self-contained (the Airflow container only mounts `dags/`), so the curated feature
contract is duplicated here — see the project handbook §2.6 on this trade-off.

`validate_dataframe(df)` builds an Expectation Suite, a Validation Definition, and a
Checkpoint, runs them, and returns a structured result the DAG can use:

    {
      "total_rows", "invalid_rows", "missing_column",
      "invalid_mask": [bool, ...],
      "category_errors": {completeness, validity, consistency, schema, type},
    }

Data Docs (HTML) are written to a file-backed GX context so nginx can serve them.
"""
from __future__ import annotations

import os
from typing import Dict

import great_expectations as gx
import pandas as pd
from great_expectations import expectations as gxe

# ---- curated feature contract (mirror of scripts/features.py) ----------------
NUMERIC_RANGES = {
    "OverallQual": (1, 10), "GrLivArea": (300, 6000), "GarageCars": (0, 4),
    "GarageArea": (0, 1500), "TotalBsmtSF": (0, 6200), "FullBath": (0, 4),
    "YearBuilt": (1870, 2010), "TotRmsAbvGrd": (2, 14), "LotArea": (1300, 220000),
    "WoodDeckSF": (0, 900),
}
CATEGORICAL_SETS = {
    "Neighborhood": [
        "Blmngtn", "Blueste", "BrDale", "BrkSide", "ClearCr", "CollgCr", "Crawfor",
        "Edwards", "Gilbert", "IDOTRR", "MeadowV", "Mitchel", "NAmes", "NPkVill",
        "NWAmes", "NoRidge", "NridgHt", "OldTown", "SWISU", "Sawyer", "SawyerW",
        "Somerst", "StoneBr", "Timber", "Veenker",
    ],
    "MSZoning": ["C (all)", "FV", "RH", "RL", "RM"],
    "HouseStyle": ["1.5Fin", "1.5Unf", "1Story", "2.5Fin", "2.5Unf", "2Story", "SFoyer", "SLvl"],
    "CentralAir": ["N", "Y"],
    "KitchenQual": ["Ex", "Fa", "Gd", "TA"],
}
REQUIRED_COLUMNS = list(NUMERIC_RANGES) + list(CATEGORICAL_SETS)

SUITE_NAME = "house_prices_suite"
GX_ROOT = os.getenv("GX_ROOT_DIR", "/opt/airflow")
# gx.get_context(project_root_dir=GX_ROOT) creates a `gx/` project dir under GX_ROOT;
# Data Docs land in its default local_site. nginx serves this directory.
DATA_DOCS_DIR = os.path.join(GX_ROOT, "gx", "uncommitted", "data_docs", "local_site")


def build_suite() -> gx.ExpectationSuite:
    """Create the Expectation Suite from the feature contract.

    Each expectation is tagged with its data-quality category via `meta` so the
    DAG can produce per-category statistics for the Grafana dashboard.
    """
    suite = gx.ExpectationSuite(name=SUITE_NAME)

    # schema (file-level): the exact required columns must be present
    suite.add_expectation(
        gxe.ExpectTableColumnsToMatchSet(column_set=REQUIRED_COLUMNS, exact_match=False,
                                         meta={"category": "schema"})
    )
    numeric_types = ["int", "int64", "float", "float64", "double", "DOUBLE_PRECISION", "INTEGER"]
    for col, (lo, hi) in NUMERIC_RANGES.items():
        # completeness
        suite.add_expectation(
            gxe.ExpectColumnValuesToNotBeNull(column=col, meta={"category": "completeness"})
        )
        # type (numeric)
        suite.add_expectation(
            gxe.ExpectColumnValuesToBeInTypeList(
                column=col, type_list=numeric_types, meta={"category": "type"})
        )
        # validity (range)
        suite.add_expectation(
            gxe.ExpectColumnValuesToBeBetween(
                column=col, min_value=lo, max_value=hi, meta={"category": "validity"})
        )
    for col, allowed in CATEGORICAL_SETS.items():
        suite.add_expectation(
            gxe.ExpectColumnValuesToNotBeNull(column=col, meta={"category": "completeness"})
        )
        # consistency (allowed set)
        suite.add_expectation(
            gxe.ExpectColumnValuesToBeInSet(column=col, value_set=allowed, meta={"category": "consistency"})
        )
    return suite


def validate_dataframe(df: pd.DataFrame, run_name: str = "ingestion") -> Dict:
    """Validate a DataFrame and return invalid mask + per-category error counts."""
    total = len(df)
    df = df.reset_index(drop=True)

    context = gx.get_context(mode="file", project_root_dir=GX_ROOT)
    # (re)register the data source / asset / batch definition idempotently
    ds_name, asset_name, bd_name = "pandas_ds", "ingested_asset", "whole_df"
    try:
        ds = context.data_sources.get(ds_name)
    except (KeyError, ValueError):
        ds = context.data_sources.add_pandas(ds_name)
    try:
        asset = ds.get_asset(asset_name)
    except (LookupError, ValueError):
        asset = ds.add_dataframe_asset(name=asset_name)
    try:
        batch_def = asset.get_batch_definition(bd_name)
    except (LookupError, ValueError):
        batch_def = asset.add_batch_definition_whole_dataframe(bd_name)

    suite = build_suite()
    context.suites.add_or_update(suite)
    vd_name = "house_prices_vd"
    vd = gx.ValidationDefinition(data=batch_def, suite=suite, name=vd_name)
    vd = context.validation_definitions.add_or_update(vd)

    checkpoint = context.checkpoints.add_or_update(
        gx.Checkpoint(
            name="house_prices_checkpoint",
            validation_definitions=[vd],
            actions=[gx.checkpoint.actions.UpdateDataDocsAction(name="update_docs")],
            result_format={"result_format": "COMPLETE", "unexpected_index_column_names": ["_gx_row"]},
        )
    )

    df = df.copy()
    df["_gx_row"] = range(total)  # stable row id so we can map failures back to rows
    result = checkpoint.run(batch_parameters={"dataframe": df})

    invalid_rows: set[int] = set()
    category_errors = {"completeness": 0, "validity": 0, "consistency": 0, "schema": 0, "type": 0}
    missing_column = False

    run_results = list(result.run_results.values())[0]
    for res in run_results["results"]:
        cfg = res["expectation_config"]
        category = cfg.get("meta", {}).get("category", "validity")
        if res["success"]:
            continue
        if category == "schema":
            missing_column = True
            category_errors["schema"] += 1
            continue
        idx_list = res["result"].get("unexpected_index_list") or []
        rows = {item["_gx_row"] for item in idx_list if isinstance(item, dict) and "_gx_row" in item}
        invalid_rows.update(rows)
        category_errors[category] += len(rows)

    mask = [i in invalid_rows for i in range(total)]
    return {
        "total_rows": total,
        "invalid_rows": len(invalid_rows),
        "missing_column": missing_column,
        "invalid_mask": mask,
        "category_errors": category_errors,
        "data_docs_dir": DATA_DOCS_DIR,
    }
