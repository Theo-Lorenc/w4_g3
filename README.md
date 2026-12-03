# InsureCraft ETL — week 3 reference (cp1)
- Python ETL: `claims_ops` (Postgres) + `policyholders.csv` + postcodes.io → `claims_summary` in your schema.
- Set up `.env` from `.env.example`, put `policyholders.csv` in `data/`, then `pip install -r requirements.txt`, `pytest`, `python main.py`.
- Cleaning rules are documented in `src/insurecraft_etl/transform.py`. Week 4 groups start from here.

# InsureCraft: Where Do Claims Get Stuck? Week 4

## Project Overview

The objective of this project is to identify potential bottlenecks within the insurance claims lifecycle by analysing stage durations across different regions, perils and years.

The project builds from the Week 3 ETL pipeline, incorporating approximately 3 million claim event records using Databricks and PySpark.

## Data Engineering Pipeline

```mermaid
flowchart LR
    A[PostgreSQL] --> D[Python / Pandas ETL]
    B[Policyholders CSV] --> D
    C[Postcodes API] --> D
    D --> E[Claims Summary]
    E --> G[Databricks / PySpark]
    F[Claim Events - Parquet] --> G
    G --> H[PostgreSQL]
    H --> I[Streamlit Dashboard]
```
## Data Processing and Quality

- Removed duplicate event IDs and events with missing timestamps.
- Calculated stage durations using consecutive status changes.
- Joined event data with the validated claims summary.
- Replaced missing regional information with 'Unknown'.
- Aggregated stage metrics by region, peril, stage and year.

| Data Quality Outcomes | Result |
|---|---:|
| Invalid event records removed | 22,026 |
| Unique claims successfully joined | 48,605 |
| Aggregated records produced | 3,957 |

## Streamlit Dashboard

The interactive dashboard consists of three sections:

- **Overview:** Headline metrics, stage durations and historical trends.
- **Regional Analysis:** Geographical comparison of processing bottlenecks.
- **Peril Analysis:** Comparison of stage metrics across different peril types.

## Key Findings

- **Notified:** Longest reported average stage duration of 13.8 days.
- **North West:** Longest reported average Notified duration by region, at 24.1 days.
- **Subsidence:** Longest reported average Notified duration by peril, at 45.5 days.

## Recommendations

- Prioritise investigation of delays before initial assessment.
- Investigate processing delays in the North West and for subsidence claims.
- Automate the pipeline to support regular monitoring.

## Running the Project

Run the initial ETL pipeline:

```bash
python main.py
```

After processing and exporting the aggregated data from Databricks:

```bash
python load_aggregate.py
```

Launch the dashboard:

```bash
streamlit run app/streamlit_app.py
```
