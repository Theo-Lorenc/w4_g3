import streamlit as st
from db import run_query

filters = st.session_state["filters"]

st.title("Average Days in Each Stage")

params = {
    "region": filters["region"],
    "peril": filters["peril"],
    "first_year": filters["year"][0],
    "last_year": filters["year"][1]
}

STAGE_AVG_DAYS = """
    SELECT 
        stage,
        avg(avg_days) AS average_days
    FROM w4_g3.stage_bottlenecks
    WHERE peril = ANY(:peril)
      AND region = ANY(:region)
      AND year BETWEEN :first_year AND :last_year
    GROUP BY stage
"""

stage_avg_day = run_query(STAGE_AVG_DAYS, params)

st.bar_chart(stage_avg_day, x="stage", y="average_days", horizontal=False, sort="-average_days")