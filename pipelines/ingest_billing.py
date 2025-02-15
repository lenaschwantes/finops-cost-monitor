"""
rewriting ingestion with dlt
saw this in a post this week - handles schema inference and normalization
way less boilerplate than what i had before

also fixing the seed script - costs were going negative (credits not handled)
"""
import dlt
import boto3
import csv
import io
from typing import Iterator

S3_ENDPOINT = "http://localhost:4566"
BUCKET = "finops-billing"
KEY = "billing.csv"


@dlt.resource(name="billing_records", write_disposition="replace")
def billing_source() -> Iterator[dict]:
    s3 = boto3.client(
        "s3",
        endpoint_url=S3_ENDPOINT,
        aws_access_key_id="test",
        aws_secret_access_key="test",
        region_name="us-east-1",
    )
    obj = s3.get_object(Bucket=BUCKET, Key=KEY)
    content = obj["Body"].read().decode("utf-8")

    for row in csv.DictReader(io.StringIO(content)):
        yield {
            "date": row["date"],
            "service": row["service"],
            "team": row["team"],
            "cost_usd": float(row["cost_usd"]),
            "region": row["region"],
        }


def run() -> None:
    pipeline = dlt.pipeline(
        pipeline_name="finops_billing",
        destination=dlt.destinations.postgres(
            "postgresql://finops:finops@localhost:5432/finops_db"
        ),
        dataset_name="raw",
    )
    info = pipeline.run(billing_source())
    print(info)


if __name__ == "__main__":
    run()
