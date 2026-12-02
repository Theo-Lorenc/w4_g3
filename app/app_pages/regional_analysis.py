import streamlit as st
from db import run_query

import plotly.express as px
import json


import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

BOUNDARY_DATA_PATH = BASE_DIR / "data" / "uk_itl1_fixed.geojson"

# import geopandas as gpd

# gdf = gpd.read_file(BOUNDARY_DATA_PATH)

# print(gdf.crs)

# gdf = gdf.to_crs(epsg=4326)

# gdf["geometry"] = gdf.geometry.make_valid()

# gdf.to_file(
#     BASE_DIR / "data" / "uk_regions_fixed.geojson",
#     driver="GeoJSON")


filters = st.session_state["filters"]

params = {
    "region": filters["region"],
    "peril": filters["peril"],
    "first_year": filters["year"][0],
    "last_year": filters["year"][1]
}


import streamlit as st
import plotly.express as px
import json

REGION_AVG_DAYS = """
    SELECT 
        region,
        avg(avg_days) AS average_days
    FROM w4_g3.stage_bottlenecks
    WHERE peril = ANY(:peril)
      AND year BETWEEN :first_year AND :last_year
    GROUP BY region
"""

region_avg_day = run_query(REGION_AVG_DAYS, params)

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

# region_avg_day = (
#     region_avg_day.groupby(["region", "region_code"])
#     .size()
#     .reset_index(name="count")
# )

fig = px.choropleth(
    region_avg_day,
    geojson=geojson,
    locations="region_code",
    featureidkey="properties.ITL125CD",
    color="average_days",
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
    margin=dict(l=0, r=0, t=0, b=0)
)

st.plotly_chart(fig, use_container_width=True)

st.write(
    region_avg_day.loc[region_avg_day["region_code"].isna(), "region"].unique()
)

# with open(BOUNDARY_DATA_PATH) as f:
#     geojson = json.load(f)

# fig = px.choropleth(
#     region_avg_day,
#     geojson=geojson,
#     locations="region",
#     featureidkey="properties.RGN25NM",
#     color="average_days",
#     color_continuous_scale="Blues",
#     hover_name="region"
# )
# fig.update_geos(
#     projection_type="mercator",
#     fitbounds="geojson",
#     visible=False
# )


# fig.update_layout(
#     height=850,
#     autosize=True,
#     margin=dict(l=0, r=0, t=0, b=0))

# st.plotly_chart(fig, use_container_width=True)

