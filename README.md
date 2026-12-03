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
    A[("PostgreSQL Claims Data")] --> D["Week 3 ETL<br/>Python / Pandas"]
    B[/"Policyholders CSV"/] --> D
    C[/"Postcodes API"/] --> D
    D --> E[/"Claims Summary CSV"/]
    D --> I[("PostgreSQL<br/>w4_g3 Schema")]
    E --> G["Databricks / PySpark<br/>Stage Durations & Aggregation"]
    F[/"Claim Events<br/>8 Parquet Files<br/>~3 Million Rows"/] --> G
    G --> H[/"Stage Bottlenecks CSV"/]
    H --> I
    I --> J(["Streamlit Dashboard"])

    classDef source fill:#D6EBFF,stroke:#85B6E5,color:#294D70
    classDef process fill:#FCE0EC,stroke:#DA91B1,color:#783D58
    classDef output fill:#E9DDFB,stroke:#AC91D6,color:#584079

    class A,B,C,F source
    class D,G process
    class E,H,I,J output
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
