"""Split the House Prices dataset into N files of exactly 10 rows each.

These files feed the Airflow ingestion job (one file consumed per run).

    python scripts/split_dataset.py --input <kaggle train.csv> --out data/raw_data --num-files 30

Per the DSP spec each generated file MUST contain exactly 10 rows. The script keeps
only the curated feature columns (labels/SalePrice are dropped -- inference data has
no target).
"""
import argparse
import os

import pandas as pd

from features import FEATURE_COLUMNS

ROWS_PER_FILE = 10


def main() -> None:
    parser = argparse.ArgumentParser(description="Split dataset into 10-row files.")
    parser.add_argument("--input", required=True, help="Path to the source CSV (Kaggle train.csv).")
    parser.add_argument("--out", required=True, help="Output folder (e.g. data/raw_data).")
    parser.add_argument("--num-files", type=int, required=True, help="Number of files to generate.")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    df = pd.read_csv(args.input)
    # keep only curated features; drop the label so files look like real inference data
    df = df[[c for c in FEATURE_COLUMNS if c in df.columns]]
    df = df.sample(frac=1, random_state=args.seed).reset_index(drop=True)

    needed = args.num_files * ROWS_PER_FILE
    if len(df) < needed:
        # sample with replacement so we always have enough rows for the demo
        df = df.sample(n=needed, replace=True, random_state=args.seed).reset_index(drop=True)

    os.makedirs(args.out, exist_ok=True)
    for i in range(args.num_files):
        chunk = df.iloc[i * ROWS_PER_FILE:(i + 1) * ROWS_PER_FILE]
        assert len(chunk) == ROWS_PER_FILE, "each file must contain exactly 10 rows"
        path = os.path.join(args.out, f"batch_{i:04d}.csv")
        chunk.to_csv(path, index=False)

    print(f"Wrote {args.num_files} files of {ROWS_PER_FILE} rows to {args.out}")


if __name__ == "__main__":
    main()
