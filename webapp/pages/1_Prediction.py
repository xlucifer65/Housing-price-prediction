"""Prediction page: single (form) + batch (CSV upload) predictions via the API."""
import io

import pandas as pd
import requests
import streamlit as st

from constants import API_URL, CATEGORICAL_OPTIONS, FEATURE_COLUMNS, NUMERIC_DEFAULTS

st.title("Make a Prediction")


def call_api(rows: list[dict]) -> pd.DataFrame | None:
    try:
        resp = requests.post(
            f"{API_URL}/predict",
            json={"features": rows, "source": "webapp"},
            timeout=30,
        )
    except requests.RequestException as exc:
        st.error(f"Could not reach the model API: {exc}")
        return None
    if resp.status_code != 200:
        st.error(f"API error {resp.status_code}: {resp.text}")
        return None
    items = resp.json()["predictions"]
    # show features used alongside the prediction
    out = pd.DataFrame([it["features"] for it in items])
    out.insert(0, "Predicted SalePrice", [it["prediction"] for it in items])
    return out


# --- Single prediction form ---------------------------------------------------
st.subheader("Single prediction")
with st.form("single"):
    values: dict = {}
    cols = st.columns(3)
    for i, (name, default) in enumerate(NUMERIC_DEFAULTS.items()):
        values[name] = cols[i % 3].number_input(name, value=float(default))
    for i, (name, options) in enumerate(CATEGORICAL_OPTIONS.items()):
        values[name] = cols[i % 3].selectbox(name, options)
    submitted = st.form_submit_button("Predict")

if submitted:
    result = call_api([values])
    if result is not None:
        st.success(f"Predicted SalePrice: ${result['Predicted SalePrice'].iloc[0]:,.0f}")
        st.dataframe(result, use_container_width=True)

# --- Batch prediction ---------------------------------------------------------
st.subheader("Batch prediction (CSV upload)")
st.caption("CSV must contain the feature columns (no SalePrice). Rows are read and sent to the API.")
uploaded = st.file_uploader("Upload a CSV", type="csv")
if uploaded is not None:
    df = pd.read_csv(io.BytesIO(uploaded.read()))
    missing = [c for c in FEATURE_COLUMNS if c not in df.columns]
    if missing:
        st.error(f"CSV is missing required columns: {missing}")
    else:
        st.write("Preview of uploaded data:", df.head())
        if st.button("Predict batch"):
            result = call_api(df[FEATURE_COLUMNS].to_dict(orient="records"))
            if result is not None:
                st.dataframe(result, use_container_width=True)
