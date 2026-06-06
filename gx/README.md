# Great Expectations (GX Core / v1.x)

Initialize your GX context here (Defense 1). Use **v1.x** APIs — do not follow v0.x
tutorials, the API is completely different.

Build, at minimum:

- **Expectation Suite** — all validation rules for the curated House Prices features:
  - completeness: `expect_column_values_to_not_be_null` on required columns
  - validity: `expect_column_values_to_be_between` for each numeric range (see `scripts/features.py`)
  - consistency: `expect_column_values_to_be_in_set` for each categorical (allowed values)
  - schema: `expect_table_columns_to_match_set` (detects missing/extra columns)
  - type: `expect_column_values_to_be_of_type` for numeric columns
- **Validation Definition** — pair a Batch Definition (the ingested file) with the suite
- **Checkpoint** — run validation + actions in one call
- **Data Docs** — auto-generated HTML, served via the nginx container (no manual HTML!)

Wire the Checkpoint's validation result back into `dags/ingestion_dag.py`'s
`validate_data` task to produce the per-row invalid mask and per-category error counts
that feed `ingestion_stats`.
