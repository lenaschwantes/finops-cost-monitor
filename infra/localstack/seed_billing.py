"""
seed mock billing data into localstack s3
"""
import boto3
import csv
import io
import random
from datetime import date, timedelta

ENDPOINT = "http://localhost:4566"
BUCKET = "finops-billing"

SERVICES = ["EC2", "S3", "RDS", "Lambda"]
TEAMS = ["data", "backend", "infra"]

def generate_rows(days=30):
    rows = []
    today = date.today()
    for i in range(days):
        d = today - timedelta(days=i)
        for svc in SERVICES:
            for team in TEAMS:
                rows.append({
                    "date": d.isoformat(),
                    "service": svc,
                    "team": team,
                    # bug: cost can be negative due to credits not handled
                    "cost_usd": round(random.uniform(-5, 400), 4),
                    "region": "us-east-1",
                })
    return rows

def seed():
    s3 = boto3.client("s3", endpoint_url=ENDPOINT,
                      aws_access_key_id="test",
                      aws_secret_access_key="test")
    s3.create_bucket(Bucket=BUCKET)

    rows = generate_rows()
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=rows[0].keys())
    w.writeheader()
    w.writerows(rows)

    s3.put_object(Bucket=BUCKET, Key="billing.csv",
                  Body=buf.getvalue().encode())
    print(f"seeded {len(rows)} rows")

if __name__ == "__main__":
    seed()
