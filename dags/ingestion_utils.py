"""Pure helper functions for the ingestion DAG.

Kept free of Airflow imports so they are trivially unit-testable in CI
(criticality calculation, stats computation, good/bad row splitting).
"""
from __future__ import annotations

from typing import Dict, List

import pandas as pd

CRITICALITY_HIGH = "high"
CRITICALITY_MEDIUM = "medium"
CRITICALITY_LOW = "low"
CRITICALITY_NONE = "none"


def compute_criticality(total_rows: int, invalid_rows: int, missing_column: bool) -> str:
    """Map an ingestion result to a criticality level (DSP thresholds).

    High   : a required column is missing OR > 50% of rows are invalid
    Medium : 10% .. 50% of rows invalid
    Low    : > 0% and < 10% invalid
    None   : no invalid rows
    """
    if missing_column:
        return CRITICALITY_HIGH
    if total_rows == 0:
        return CRITICALITY_NONE
    ratio = invalid_rows / total_rows
    if ratio > 0.5:
        return CRITICALITY_HIGH
    if ratio >= 0.1:
        return CRITICALITY_MEDIUM
    if ratio > 0:
        return CRITICALITY_LOW
    return CRITICALITY_NONE


def should_alert(criticality: str) -> bool:
    """Only medium/high criticality should trigger a Teams alert (avoid fatigue)."""
    return criticality in (CRITICALITY_MEDIUM, CRITICALITY_HIGH)


def split_good_bad(df: pd.DataFrame, invalid_mask: List[bool]) -> Dict[str, pd.DataFrame]:
    """Split a dataframe into good/bad rows given a per-row invalid mask."""
    mask = pd.Series(invalid_mask, index=df.index)
    return {"good": df[~mask], "bad": df[mask]}
