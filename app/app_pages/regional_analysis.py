import streamlit as st
from db import run_query
import plotly.express as px
import json
import sys
from pathlib import Path

# defining directory of geojson data 
BASE_DIR = Path(__file__).resolve().parent.parent.parent

BOUNDARY_DATA_PATH = BASE_DIR / "data" / "uk_itl1_region_boundaries.geojson"


filters = st.session_state["filters"]

st.title("Regional Analysis Dashboard")

stage_names = run_query("SELECT DISTINCT(stage) AS stage FROM w4_g3.stage_bottlenecks ORDER BY stage")["stage"].tolist()
picked_stage = st.multiselect("Stage", stage_names, placeholder="All stages")

metrics = {
    "Number of claims": "num_claims",
    "Average number of days": "average_days",
    "Number of claims still in stage": "num_still_in_stage"
}


selected_metric = st.selectbox(
    "Select metric",
    options=list(metrics.keys())
)



params = {
    "stage" : picked_stage or stage_names,
    "region": filters["region"],
    "peril": filters["peril"],
    "first_year": filters["year"][0],
    "last_year": filters["year"][1]
}

REGION_AVG_DAYS = """
    SELECT 
        region,
        avg(avg_days) AS average_days,
        sum(claims) AS num_claims,
         sum(still_in_stage) as num_still_in_stage
    FROM w4_g3.stage_bottlenecks
    WHERE peril = ANY(:peril)
      AND stage = ANY(:stage)
      AND year BETWEEN :first_year AND :last_year
      AND region <> 'Unknown'
    GROUP BY region
"""

region_avg_day = run_query(REGION_AVG_DAYS, params)

lowest_region = region_avg_day.loc[
    region_avg_day[metrics[selected_metric]].idxmin()
]

highest_region = region_avg_day.loc[
    region_avg_day[metrics[selected_metric]].idxmax()
]


@st.cache_data
def load_geojson():
    with open(BOUNDARY_DATA_PATH) as f:
        return json.load(f)

geojson = load_geojson()

region_mapping = {
    "North East": "TLC",
    "North West": "TLD",
    "Yorkshire and The Humber": "TLE",
    "East Midlands": "TLF",
    "West Midlands": "TLG",
    "East of England": "TLH",
    "London": "TLI",
    "South East": "TLJ",
    "South West": "TLK",
    "Wales": "TLL",
    "Scotland": "TLM",
    "Northern Ireland": "TLN"
}

region_avg_day["region_code"] = region_avg_day["region"].map(region_mapping)


fig = px.choropleth(
    region_avg_day,
    geojson=geojson,
    locations="region_code",
    featureidkey="properties.ITL125CD",
    color=metrics[selected_metric],
    hover_name="region",
    color_continuous_scale="Blues"
)

fig.update_geos(
    projection_type="mercator",
    fitbounds="geojson",
    visible=False
)

fig.update_layout(
    height=800,
    margin=dict(l=0, r=0, t=0, b=0),
    coloraxis_colorbar=dict(
        title=selected_metric
    )
)


REGION_BAR_DATA = """
    SELECT 
        region,
        stage,
        avg(avg_days) AS average_days,
        sum(claims) AS num_claims,
        sum(still_in_stage) as num_still_in_stage
    FROM w4_g3.stage_bottlenecks
    WHERE peril = ANY(:peril)
      AND stage = ANY(:stage)
      AND region = ANY(:region)
      AND year BETWEEN :first_year AND :last_year
    GROUP BY region, stage
"""

region_bar_data = run_query(REGION_BAR_DATA, params)

fig_bar = px.bar(
    region_bar_data,
    x="region",
    y=metrics[selected_metric],
    color= "stage",
    barmode="group",
    labels={
        "region": "Region",
        "stage": "Stage",
    }
)

fig_bar.update_layout(
    height=600,
    xaxis_title=None,
    yaxis_title=selected_metric,
    legend_title="Stage"
)

REGION_LINE_DATA = """
    SELECT 
        year,
        region,
        avg(avg_days) AS average_days,
        sum(claims) AS num_claims,
        sum(still_in_stage) as num_still_in_stage
    FROM w4_g3.stage_bottlenecks
    WHERE peril = ANY(:peril)
      AND stage = ANY(:stage)
      AND region = ANY(:region)
      AND year BETWEEN :first_year AND :last_year
    GROUP BY year, region
    ORDER BY year ASC
"""

region_line_data = run_query(REGION_LINE_DATA, params)

fig_line = px.line(
    region_line_data,
    x="year",
    y=metrics[selected_metric],
    color="region",
    markers=True,
    labels={
        "year": "Year",
        "region": "Region",
    }
)

fig_line.update_layout(
    height=500,
    hovermode="x unified",
    legend_title="Region",
    yaxis_title=selected_metric,
)

fig_line.update_xaxes(dtick=1)


col1, col2 = st.columns(2)

col1.metric(
    label="Region with lowest value",
    value=lowest_region["region"],
    delta=f'↓ {lowest_region[metrics[selected_metric]]:.1f}',
    delta_color="off",
    delta_arrow="off"
)

col2.metric(
    label="Region with highest value",
    value=highest_region["region"],
    delta=f'{highest_region[metrics[selected_metric]]:.1f}',
    delta_color="off"
)
st.subheader(f"{selected_metric} in selected stages by region")
st.plotly_chart(fig, use_container_width=True)

st.subheader(f"{selected_metric} in selected stages by region")
st.plotly_chart(fig_bar, use_container_width=True)

st.subheader(f"{selected_metric} in selected stages over time by region")
st.plotly_chart(fig_line, use_container_width=True)

