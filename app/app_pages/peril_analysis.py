import streamlit as st
from db import run_query

import plotly.express as px



st.title("Peril Analysis Dashboard")


filters = st.session_state["filters"]

metrics = {
    "Number of claims": "num_claims",
    "Average number of days": "average_days",
    "Number of claims still in stage": "num_still_in_stage"
}


stage_names = run_query("SELECT DISTINCT(stage) AS stage FROM w4_g3.stage_bottlenecks ORDER BY stage")["stage"].tolist()


picked_stage = st.multiselect("Stage", stage_names, placeholder="All stages")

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


PERIL_BAR_DATA = """
    SELECT 
        peril,
        stage,
        avg(avg_days) AS average_days,
        sum(claims) AS num_claims,
         sum(still_in_stage) as num_still_in_stage
    FROM w4_g3.stage_bottlenecks
    WHERE peril = ANY(:peril)
      AND stage = ANY(:stage)
      AND region = ANY(:region)
      AND year BETWEEN :first_year AND :last_year
    GROUP BY peril, stage
"""

peril_avg_day = run_query(PERIL_BAR_DATA, params)

lowest_peril = peril_avg_day.loc[
    peril_avg_day[metrics[selected_metric]].idxmin()
]

highest_peril = peril_avg_day.loc[
    peril_avg_day[metrics[selected_metric]].idxmax()
]



peril_bar_data = run_query(PERIL_BAR_DATA, params)

fig_bar = px.bar(
    peril_bar_data,
    x="peril",
    y=metrics[selected_metric],
    color= "stage",
    barmode="group",
    labels={
        "peril": "Peril",
        "stage": "Stage",
    }
)

fig_bar.update_layout(
    height=600,
    xaxis_title=None,
    yaxis_title=selected_metric,
    legend_title=None
)

PERIL_LINE_DATA = """
    SELECT 
        year,
        peril,
        avg(avg_days) AS average_days,
        sum(claims) AS num_claims,
        sum(still_in_stage) as num_still_in_stage
    FROM w4_g3.stage_bottlenecks
    WHERE peril = ANY(:peril)
      AND stage = ANY(:stage)
      AND region = ANY(:region)
      AND year BETWEEN :first_year AND :last_year
    GROUP BY year, peril
    ORDER BY year ASC
"""

peril_line_data = run_query(PERIL_LINE_DATA, params)

fig_line = px.line(
    peril_line_data,
    x="year",
    y=metrics[selected_metric],
    color="peril",
    markers=True,
    labels={
        "year": "Year",
        "peril": "Peril",
    }
)

fig_line.update_layout(
    height=500,
    hovermode="x unified",
    legend_title="Peril",
    yaxis_title=selected_metric,
)

fig_line.update_xaxes(dtick=1)


col1, col2 = st.columns(2)

col1.metric(
    label="Peril with lowest value",
    value=lowest_peril["peril"],
    delta=f'↓ {lowest_peril[metrics[selected_metric]]:.1f}',
    delta_color="off",
    delta_arrow='off'
)

col2.metric(
    label="Peril with highest value",
    value=highest_peril["peril"],
    delta=f'{highest_peril[metrics[selected_metric]]:.1f}',
    delta_color="off"
)
st.subheader(f"{selected_metric} in selected stages by peril")
st.plotly_chart(fig_bar, use_container_width=True)

st.subheader(f"{selected_metric} in selected stages by time by peril")
st.plotly_chart(fig_line, use_container_width=True)