"""
seed mock billing data into localstack s3
fixed: costs are now always >= 0 (credits handled separately)
added more realistic variance + injected anomaly for testing
"""
import boto3
import csv
import io
import random
from datetime import date, timedelta

ENDPOINT = "http://localhost:4566"
BUCKET = "finops-billing"

SERVICES = ["EC2", "S3", "RDS", "Lambda", "EKS", "ElastiCache"]
TEAMS = ["data", "backend", "infra", "ml"]

BASE_COSTS = {
    "EC2": 280, "S3": 40, "RDS": 160,
    "Lambda": 10, "EKS": 380, "ElastiCache": 90,
}


def generate_rows(days: int = 90) -> list[dict]:
    rows = []
    today = date.today()

    for i in range(days):
        d = today - timedelta(days=i)
        for svc in SERVICES:
            for team in TEAMS:
                base = BASE_COSTS[svc] / len(TEAMS)
                # inject a spike: EC2/data team, 3 days ago
                if i == 3 and svc == "EC2" and team == "data":
                    cost = base * random.uniform(3.5, 4.2)
                else:
                    cost = base * random.uniform(0.8, 1.2)

                rows.append({
                    "date": d.isoformat(),
                    "service": svc,
                    "team": team,
                    "cost_usd": round(max(cost, 0), 4),
                    "region": random.choice(["us-east-1", "us-west-2"]),
                    "account_id": f"00123456{TEAMS.index(team):02d}",
                })
    return rows


def seed() -> None:
    s3 = boto3.client(
        "s3", endpoint_url=ENDPOINT,
        aws_access_key_id="test",
        aws_secret_access_key="test",
        region_name="us-east-1",
    )
    try:
        s3.create_bucket(Bucket=BUCKET)
    except s3.exceptions.BucketAlreadyOwnedByYou:
        pass

    rows = generate_rows()
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)

    s3.put_object(Bucket=BUCKET, Key="billing.csv",
                  Body=buf.getvalue().encode("utf-8"))
    print(f"seeded {len(rows)} rows -> s3://{BUCKET}/billing.csv")


if __name__ == "__main__":
    seed()
