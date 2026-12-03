import streamlit as st
from db import run_query 

st.set_page_config(page_title="Dashboard", layout="wide")

page = st.navigation([
    st.Page("app_pages/overview.py", title="Average Days in Each Stage", icon="📊", default=True),
    st.Page("app_pages/page_2.py", title="page 2", icon="📊"),
    st.Page("app_pages/regional_analysis.py", title="Regional Analysis", icon="📊"),
    st.Page("app_pages/peril_analysis.py", title="Peril Analysis", icon="📊"),
])

bounds = run_query("""
    SELECT 
        MIN(year) AS first_year,
        MAX(year) AS last_year
    FROM w4_g3.stage_bottlenecks
""")
first_year = bounds["first_year"][0]
last_year = bounds["last_year"][0]

peril = run_query("SELECT DISTINCT peril FROM w4_g3.stage_bottlenecks")["peril"].tolist()
region = run_query("SELECT DISTINCT region FROM w4_g3.stage_bottlenecks")["region"].tolist()

with st.sidebar:
    st.header("Filters")
    picked_region = st.multiselect("Region", region, placeholder="All regions")
    picked_peril = st.multiselect("Peril", peril, placeholder="All perils")
    picked_year = st.slider("Year", min_value=first_year, max_value=last_year, value=(first_year, last_year))

st.session_state["filters"] = {
    "region": picked_region or region,
    "peril": picked_peril or peril,
    "year": picked_year or list(range(first_year, last_year + 1))
}

page.run()




