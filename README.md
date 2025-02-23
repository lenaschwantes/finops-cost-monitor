# finops-cost-monitor

Production-grade pipeline that ingests AWS billing data, models cost anomalies with dbt, enforces data quality with Soda Core, and exposes alerts via FastAPI — fully testable locally with LocalStack.

## Architecture

```
LocalStack (mock S3)
        │
        ▼
   dlt ingestion
        │
        ▼
  PostgreSQL raw schema
        │
        ▼
   dbt staging + marts
   (cost by service/team,
    z-score anomaly detection)
        │
        ▼
   Soda Core checks
        │
        ▼
   FastAPI /anomalies
```

Orchestrated by Airflow, runs daily at 7am.

## Stack

| Layer | Tool |
|---|---|
| Mock cloud | LocalStack |
| Ingestion | dlt |
| Storage | PostgreSQL |
| Transformation | dbt |
| Data quality | Soda Core |
| Orchestration | Airflow |
| API | FastAPI |

## Quickstart

```bash
# start infra
docker compose up -d

# install deps
uv venv && source .venv/bin/activate
uv pip install -r requirements.txt

# seed mock data into localstack
python infra/localstack/seed_billing.py

# run ingestion
python pipelines/ingest_billing.py

# run dbt
cd dbt && dbt run && dbt test

# run soda checks
python pipelines/validate.py

# start api
uvicorn api.main:app --reload
# → http://localhost:8000/anomalies
# → http://localhost:8000/health

# airflow (ui at localhost:8080, user: airflow / airflow)
# DAG: finops_cost_monitor
```

## Tests

```bash
pytest tests/ -v
```

## Project Structure

```
finops-cost-monitor/
├── dags/
│   └── finops_pipeline.py        # Airflow DAG
├── dbt/
│   ├── models/
│   │   ├── staging/
│   │   │   ├── sources.yml
│   │   │   └── stg_billing.sql
│   │   └── marts/
│   │       ├── cost_by_service.sql
│   │       ├── cost_by_team.sql
│   │       └── daily_anomalies.sql  # z-score anomaly detection
│   └── tests/
│       └── assert_no_negative_cost.sql
├── pipelines/
│   ├── ingest_billing.py         # dlt pipeline
│   └── validate.py               # Soda Core checks
├── api/
│   └── main.py                   # FastAPI
├── infra/localstack/
│   └── seed_billing.py           # generates mock billing data
├── tests/
│   ├── test_api.py
│   └── test_seed.py
├── .github/workflows/ci.yml
├── docker-compose.yml
└── requirements.txt
```

## Notes

- Anomaly detection uses Z-score on a 7-day rolling window per service+team. Z > 2.5 = HIGH, Z > 4 = CRITICAL.
- LocalStack runs in Docker with S3 only — no AWS account needed.
- dlt handles schema inference and normalization automatically; no manual DDL.
- Soda Core runs after dbt to validate the transformed data before the API serves it.
