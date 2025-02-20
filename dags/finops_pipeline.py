"""
daily finops pipeline
ingest -> dbt run -> dbt test -> soda checks
"""
from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta

default_args = {
    "owner": "lena",
    "retries": 1,
    "retry_delay": timedelta(minutes=5),
}

with DAG(
    dag_id="finops_cost_monitor",
    default_args=default_args,
    schedule="0 7 * * *",
    start_date=datetime(2025, 2, 1),
    catchup=False,
    tags=["finops"],
) as dag:

    ingest = PythonOperator(
        task_id="ingest_billing",
        python_callable=lambda: __import__(
            "pipelines.ingest_billing", fromlist=["run"]
        ).run(),
    )

    dbt_run = BashOperator(
        task_id="dbt_run",
        bash_command="cd /opt/airflow/dbt && dbt run --profiles-dir .",
    )

    dbt_test = BashOperator(
        task_id="dbt_test",
        bash_command="cd /opt/airflow/dbt && dbt test --profiles-dir .",
    )

    soda = PythonOperator(
        task_id="soda_checks",
        python_callable=lambda: __import__(
            "pipelines.validate", fromlist=["run_checks"]
        ).run_checks(),
    )

    ingest >> dbt_run >> dbt_test >> soda
