import streamlit as st
from db import run_query 

st.set_page_config(page_title="Dashboard", layout="wide")

st.title("InsureCraft ETL Dashboard")

bounds = run_query("""
    SELECT *
    FROM w4_g3.stage_bottlenecks
""")

region = bounds["region"].unique().tolist()
peril = bounds["peril"].unique().tolist()
stage = bounds["stage"].unique().tolist()

with st.sidebar:
    st.header("Filters")
    region = st.multiselect("Region", region, placeholder="All regions")
    peril = st.multiselect("Peril", peril, placeholder="All perils")
    stage = st.multiselect("Stage", stage, placeholder="ALL stages")
    year = st.slider("Year", min_value=2019, max_value=2026, value=(2019, 2026))

stage_avg_day = run_query("""
    SELECT 
        stage,
        avg(avg_days) AS average_days
    FROM w4_g3.stage_bottlenecks
    GROUP BY stage
""")

# Approved = stage_avg_day["region"].unique().tolist()
# Paid = stage_avg_day["peril"].unique().tolist()
# Declined = stage_avg_day["stage"].unique().tolist()
# Notified = stage_avg_day["year"].unique().tolist()
# Reopened = stage_avg_day["year"].unique().tolist()
# Assessed = stage_avg_day["year"].unique().tolist()

st.bar_chart(stage_avg_day, x="stage", y="average_days", horizontal=False, sort="-average_days")