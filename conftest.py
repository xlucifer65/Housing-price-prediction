"""Make the in-repo packages importable during pytest.

  - repo root  -> `import dags.ingestion_utils`
  - model_service -> `import app.schemas`
"""
import os
import sys

ROOT = os.path.dirname(__file__)
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "model_service"))
