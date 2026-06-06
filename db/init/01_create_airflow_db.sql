-- A single PostgreSQL instance with two databases:
--   - the default app DB (predictions, stats) created from POSTGRES_DB
--   - a separate 'airflow' DB for Airflow metadata
SELECT 'CREATE DATABASE airflow'
WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'airflow')\gexec
