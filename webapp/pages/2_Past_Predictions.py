"""Past predictions page: browse history filtered by source + date range."""
from datetime import date, datetime, time

import pandas as pd
import requests
import streamlit as st

from constants import API_URL

st.title("Past Predictions")

col1, col2, col3 = st.columns(3)
source = col1.selectbox("Source", ["all", "webapp", "scheduled"])
start = col2.date_input("Start date", value=date.today())
end = col3.date_input("End date", value=date.today())

if st.button("Load"):
    params = {
        "source": source,
        "start_date": datetime.combine(start, time.min).isoformat(),
        "end_date": datetime.combine(end, time.max).isoformat(),
        "limit": 500,
    }
    try:
        resp = requests.get(f"{API_URL}/past-predictions", params=params, timeout=30)
    except requests.RequestException as exc:
        st.error(f"Could not reach the model API: {exc}")
    else:
        if resp.status_code != 200:
            st.error(f"API error {resp.status_code}: {resp.text}")
        else:
            data = resp.json()
            if not data:
                st.info("No predictions found for the selected filters.")
            else:
                rows = []
                for r in data:
                    row = {
                        "id": r["id"],
                        "SalePrice": r["prediction"],
                        "model_version": r["model_version"],
                        "source": r["source"],
                        "created_at": r["created_at"],
                    }
                    row.update(r["features"])
                    rows.append(row)
                st.dataframe(pd.DataFrame(rows), use_container_width=True)
