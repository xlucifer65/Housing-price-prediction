"""Streamlit multipage app entrypoint.

The webapp NEVER imports the model or touches the database directly — everything
goes through the FastAPI service (API_URL).
"""
import streamlit as st

st.set_page_config(page_title="House Prices — DSP", page_icon="🏠", layout="wide")

st.title("🏠 House Prices — Data Science in Production")
st.markdown(
    """
    Welcome. Use the sidebar to navigate:

    - **Prediction** — make single (form) or batch (CSV upload) predictions
    - **Past Predictions** — browse history filtered by source and date range

    All data flows through the model API; this app holds no model and no DB connection.
    """
)
