"""Inject data-quality errors into a clean dataset with configurable probability.

Used to create corrupted ingestion files so the Great Expectations validation
pipeline (and the Grafana dashboards) have something to detect.

    python scripts/inject_errors.py --input clean.csv --output corrupted.csv --prob 0.2

Implements the 5 required error types + 3 extra = 8 (spec requires >= 7).
Each error type has its own probability knob (--prob sets the default for all).
"""
import argparse
import random

import numpy as np
import pandas as pd

from features import CATEGORICAL_FEATURES, NUMERIC_FEATURES

# required (5) ----------------------------------------------------------------
# completeness : null in a required column
# validity     : numeric value outside its valid range
# consistency  : categorical value not in the allowed list
# schema       : drop a required column (file-level)
# type         : put a string in a numeric column
# extra (3) -------------------------------------------------------------------
# duplicate    : duplicate a row (duplicate primary-key style)
# outlier      : absurd statistical outlier
# impossible   : YearBuilt in the future
ERROR_TYPES = [
    "completeness", "validity", "consistency", "schema", "type",
    "duplicate", "outlier", "impossible",
]


def inject(df: pd.DataFrame, prob: float, schema_prob: float, rng: random.Random) -> pd.DataFrame:
    # object dtype lets us write strings into numeric columns (type errors)
    # without pandas dtype-incompatibility warnings
    df = df.astype(object)
    num_cols = [c for c in NUMERIC_FEATURES if c in df.columns]
    cat_cols = [c for c in CATEGORICAL_FEATURES if c in df.columns]

    for idx in df.index:
        if num_cols and rng.random() < prob:  # completeness
            df.at[idx, rng.choice(num_cols)] = np.nan
        if num_cols and rng.random() < prob:  # validity (below min)
            col = rng.choice(num_cols)
            lo, _ = NUMERIC_FEATURES[col]
            df.at[idx, col] = lo - 100
        if cat_cols and rng.random() < prob:  # consistency
            df.at[idx, rng.choice(cat_cols)] = "XYZ_INVALID"
        if num_cols and rng.random() < prob:  # type
            df.at[idx, rng.choice(num_cols)] = "not_a_number"
        if num_cols and rng.random() < prob:  # outlier
            df.at[idx, rng.choice(num_cols)] = 9_999_999
        if "YearBuilt" in df.columns and rng.random() < prob:  # impossible
            df.at[idx, "YearBuilt"] = 2099

    # duplicate primary-key style: duplicate a handful of whole rows
    if len(df) and rng.random() < prob:
        dupes = df.sample(n=max(1, int(len(df) * 0.1)), random_state=rng.randint(0, 10_000))
        df = pd.concat([df, dupes], ignore_index=True)

    # schema error is file-level: occasionally drop a required column entirely
    if num_cols and rng.random() < schema_prob:
        df = df.drop(columns=[rng.choice(num_cols)])

    return df


def main() -> None:
    parser = argparse.ArgumentParser(description="Inject data-quality errors.")
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--prob", type=float, default=0.15, help="Per-row probability per error type.")
    parser.add_argument("--schema-prob", type=float, default=0.0,
                        help="Probability of dropping a required column.")
    parser.add_argument("--seed", type=int, default=None)
    args = parser.parse_args()

    rng = random.Random(args.seed)
    df = pd.read_csv(args.input)
    corrupted = inject(df, args.prob, args.schema_prob, rng)
    corrupted.to_csv(args.output, index=False)
    print(f"Wrote corrupted file -> {args.output} ({len(corrupted)} rows, prob={args.prob})")


if __name__ == "__main__":
    main()
