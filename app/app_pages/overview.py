import streamlit as st
from db import run_query

filters = st.session_state["filters"]

params = {
    "region": filters["region"],
    "peril": filters["peril"],
    "first_year": filters["year"][0],
    "last_year": filters["year"][1],
}

# ======================
# KPI QUERIES
# ======================

BUSIEST_YEAR = """
SELECT
    year,
    SUM(claims) AS total_claims
FROM w4_g3.stage_bottlenecks
WHERE peril = ANY(:peril)
  AND region = ANY(:region)
  AND year BETWEEN :first_year AND :last_year
GROUP BY year
ORDER BY total_claims DESC
LIMIT 1
"""

MOST_COMMON_PERIL = """
SELECT
    peril,
    SUM(claims) AS total_claims
FROM w4_g3.stage_bottlenecks
WHERE peril = ANY(:peril)
  AND region = ANY(:region)
  AND year BETWEEN :first_year AND :last_year
GROUP BY peril
ORDER BY total_claims DESC
LIMIT 1
"""

SLOWEST_REGION = """
SELECT
    region,
    AVG(avg_days) AS avg_days
FROM w4_g3.stage_bottlenecks
WHERE peril = ANY(:peril)
  AND region = ANY(:region)
  AND year BETWEEN :first_year AND :last_year
  and region <> 'Unknown'
GROUP BY region
ORDER BY avg_days DESC
LIMIT 1
"""

slowest_region = run_query(SLOWEST_REGION, params)
most_common_peril = run_query(MOST_COMMON_PERIL, params)
busiest_year = run_query(BUSIEST_YEAR, params)

# ======================
# Headline metrics
# ======================

CLAIMS_PROCESSED = """
SELECT
    SUM(claims) AS claims_processed
FROM w4_g3.stage_bottlenecks
WHERE stage IN ('Declined', 'Paid')
  AND peril = ANY(:peril)
  AND region = ANY(:region)
  AND year BETWEEN :first_year AND :last_year
"""

CLAIMS_IN_PROGRESS = """
SELECT
    SUM(claims) AS claims_in_progress
FROM w4_g3.stage_bottlenecks
WHERE stage NOT IN ('Declined', 'Paid')
  AND peril = ANY(:peril)
  AND region = ANY(:region)
  AND year BETWEEN :first_year AND :last_year
"""

TOTAL_CLAIMS = """
SELECT
    SUM(claims) AS total_claims
FROM w4_g3.stage_bottlenecks
WHERE peril = ANY(:peril)
  AND region = ANY(:region)
  AND year BETWEEN :first_year AND :last_year
"""

AVG_DURATION = """
SELECT
    AVG(avg_days) AS avg_duration
FROM w4_g3.stage_bottlenecks
WHERE peril = ANY(:peril)
  AND region = ANY(:region)
  AND year BETWEEN :first_year AND :last_year
"""

BIGGEST_BOTTLENECK = """
SELECT
    stage,
    AVG(avg_days) AS avg_days
FROM w4_g3.stage_bottlenecks
WHERE peril = ANY(:peril)
  AND region = ANY(:region)
  AND year BETWEEN :first_year AND :last_year
GROUP BY stage
ORDER BY avg_days DESC
LIMIT 1
"""

claims_processed = run_query(CLAIMS_PROCESSED, params)
claims_in_progress = run_query(CLAIMS_IN_PROGRESS, params)
total_claims = run_query(TOTAL_CLAIMS, params)
avg_duration = run_query(AVG_DURATION, params)
biggest_bottleneck = run_query(BIGGEST_BOTTLENECK, params)

# ======================
# Charts
# ======================

STAGE_AVG_DAYS = """
SELECT
    stage,
    AVG(avg_days) AS average_days
FROM w4_g3.stage_bottlenecks
WHERE peril = ANY(:peril)
  AND region = ANY(:region)
  AND year BETWEEN :first_year AND :last_year
GROUP BY stage
ORDER BY average_days DESC
"""

stage_avg_day = run_query(STAGE_AVG_DAYS, params)

CLAIMS_BY_YEAR = """
SELECT
    year,
    SUM(claims) AS total_claims
FROM w4_g3.stage_bottlenecks
WHERE peril = ANY(:peril)
  AND region = ANY(:region)
  AND year BETWEEN :first_year AND :last_year
GROUP BY year
ORDER BY year
"""

claim_year_data = run_query(CLAIMS_BY_YEAR, params)

# ======================
# Dashboard Layout
# ======================

st.title("InsureCraft Claims Bottleneck Dashboard")

# KPI values
overall_avg = float(avg_duration["avg_duration"].iloc[0])

slowest_stage = biggest_bottleneck["stage"].iloc[0]
slowest_days = float(biggest_bottleneck["avg_days"].iloc[0])

above_average = slowest_days - overall_avg

# ======================
# KPI Cards
# ======================

col1, col2, col3 = st.columns(3)

col1.metric(
    "Claims Processed",
    f"{int(claims_processed['claims_processed'].iloc[0]):,}"
)

col2.metric(
    "Claims In Progress",
    f"{int(claims_in_progress['claims_in_progress'].iloc[0]):,}"
)

col3.metric(
    "Total Claims",
    f"{int(total_claims['total_claims'].iloc[0]):,}"
)

col4, col5 = st.columns(2)

col4.metric(
    "Average Stage Duration",
    f"{overall_avg:.1f} days"
)

col5.metric(
    "Biggest Bottleneck",
    slowest_stage,
    f"+{above_average:.1f} days"
)

st.divider()

# ======================
# Charts
# ======================

chart1, chart2 = st.columns(2)

with chart1:
    st.subheader("Average Days Spent in Each Stage")

    st.bar_chart(
        stage_avg_day,
        x="stage",
        y="average_days",
        x_label="Claim Stage",
        y_label="Average Days",
        horizontal=True
    )

with chart2:
    st.subheader("Claims Over Time")

    st.line_chart(
        claim_year_data,
        x="year",
        y="total_claims",
        x_label="Year",
        y_label="Number of Claims"
    )

st.divider()

# ======================
# Key Insights
# ======================

st.subheader("Key Insights")

st.success(
    f"Claims spend the longest in the {slowest_stage} stage, "
    f"averaging {slowest_days:.1f} days. "
    f"This is {above_average:.1f} days above the overall average stage duration "
    f"of {overall_avg:.1f} days."
)

st.info(
    f"Claim volume peaked in {int(busiest_year['year'].iloc[0])}, "
    f"with {int(busiest_year['total_claims'].iloc[0]):,} claims processed."
)

st.warning(
    f"{most_common_peril['peril'].iloc[0]} was the most common peril, "
    f"accounting for {int(most_common_peril['total_claims'].iloc[0]):,} claims."
)

st.info(
    f"{slowest_region['region'].iloc[0]} recorded the longest average stage duration "
    f"at {float(slowest_region['avg_days'].iloc[0]):.1f} days."
)

