import streamlit as st
from db import run_query

filters = st.session_state["filters"]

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

claim_year = """
    SELECT
        year,
        SUM(claims) AS total_claims
    FROM w4_g3.stage_bottlenecks
    WHERE peril = ANY(:peril)
      AND region = ANY(:region)
      AND year BETWEEN :first_year AND :last_year
    GROUP BY year
"""
claim_year_data = run_query(claim_year, params)

# region_claim = """
#     SELECT
#         region,
#         SUM(claims) AS total_claims,
#         AVG(latitude) AS latitude,
#         AVG(longitude) AS longitude
#     FROM w4_g3.stage_bottlenecks
#     WHERE peril = ANY(:peril)
#       AND region = ANY(:region)
#       AND year BETWEEN :first_year AND :last_year
#     GROUP BY region
# """
# region_claim_data = run_query(region_claim, params)

headline_numbers_claims_processed = """
    SELECT
        SUM(claims) AS claims_processed,   
    FROM w4_g3.stage_bottlenecks
    WHERE stage IN ("Declined", "Paid")
"""

headline_numbers_claims_in_progress = """
    SELECT
        SUM(claims) AS claims_in_progress
    FROM w4_g3.stage_bottlenecks
    WHERE stage NOT IN ("Declined", "Paid")
"""

claims_in_progress = run_query(headline_numbers_claims_in_progress, params)
claims_processed = run_query(headline_numbers_claims_processed, params)


st.title("Average Days in Each Stage")

col1, col2 = st.columns(2)
col1.metric("Claims Processed", f"{claims_processed[0]['claims_processed']:,}")
col2.metric("Claims in Progress", f"{claims_in_progress[0]['claims_in_progress']:,}")

st.bar_chart(stage_avg_day, x="stage", x_label="Stage", y="average_days", y_label="Average Duration in Days", horizontal=True, sort="-average_days")
st.line_chart(claim_year_data, x="year", x_label="Year", y="total_claims", y_label="Total Claims")
# st.map(region_claim_data, lat="latitude", lon="longitude", zoom=3, size="total_claims", color="total_claims", tooltip=["region", "total_claims"])