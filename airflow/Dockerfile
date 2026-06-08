# Custom Airflow image: base 3.x + Great Expectations (and any other DAG deps).
# Baking deps into the image (vs _PIP_ADDITIONAL_REQUIREMENTS at boot) keeps
# startups fast and reproducible.
FROM apache/airflow:3.0.0-python3.12

COPY requirements.txt /requirements.txt
RUN pip install --no-cache-dir -r /requirements.txt
