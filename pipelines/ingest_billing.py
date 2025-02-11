"""
ingest billing csv from s3 into postgres
doing this manually for now, will probably switch to dlt later
"""
import boto3
import pandas as pd
import psycopg2
import io

S3_ENDPOINT = "http://localhost:4566"
BUCKET = "finops-billing"
KEY = "billing.csv"

PG_CONN = {
    "host": "localhost",
    "port": 5432,
    "dbname": "finops_db",
    "user": "finops",
    "password": "finops",
}


def fetch_from_s3() -> pd.DataFrame:
    s3 = boto3.client("s3", endpoint_url=S3_ENDPOINT,
                      aws_access_key_id="test",
                      aws_secret_access_key="test")
    obj = s3.get_object(Bucket=BUCKET, Key=KEY)
    return pd.read_csv(io.BytesIO(obj["Body"].read()))


def write_to_postgres(df: pd.DataFrame) -> None:
    conn = psycopg2.connect(**PG_CONN)
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS raw_billing (
            date DATE,
            service VARCHAR(50),
            team VARCHAR(50),
            cost_usd FLOAT,
            region VARCHAR(20)
        )
    """)

    # this is slow but fine for now
    for _, row in df.iterrows():
        cur.execute(
            "INSERT INTO raw_billing VALUES (%s, %s, %s, %s, %s)",
            (row["date"], row["service"], row["team"], row["cost_usd"], row["region"])
        )

    conn.commit()
    cur.close()
    conn.close()
    print(f"wrote {len(df)} rows to postgres")


if __name__ == "__main__":
    df = fetch_from_s3()
    write_to_postgres(df)
