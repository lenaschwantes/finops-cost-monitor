import os
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel
from datetime import date
from typing import Optional
import psycopg2
import psycopg2.extras

app = FastAPI(title="finops-cost-monitor", version="0.1.0")

PG_DSN = os.getenv(
    "DATABASE_URL",
    "postgresql://finops:finops@localhost:5432/finops_db",
)


class AnomalyOut(BaseModel):
    billing_date: date
    service: str
    team: str
    cost_usd: float
    baseline_avg: Optional[float]
    z_score: Optional[float]
    is_anomaly: bool
    severity: str


def _conn():
    return psycopg2.connect(PG_DSN)


def _severity(z: Optional[float]) -> str:
    if z is None:
        return "UNKNOWN"
    if abs(z) > 4:
        return "CRITICAL"
    if abs(z) > 2.5:
        return "HIGH"
    return "LOW"


@app.get("/anomalies", response_model=list[AnomalyOut])
def get_anomalies(
    min_z: float = Query(default=2.5, description="minimum absolute z-score"),
    limit: int = Query(default=50, le=500),
):
    sql = """
        select billing_date, service, team, cost_usd,
               baseline_avg, z_score, is_anomaly
        from finops.daily_anomalies
        where is_anomaly = true
          and abs(coalesce(z_score, 0)) >= %s
        order by billing_date desc, abs(z_score) desc nulls last
        limit %s
    """
    try:
        with _conn() as conn:
            with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
                cur.execute(sql, (min_z, limit))
                rows = cur.fetchall()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    return [
        AnomalyOut(**row, severity=_severity(row["z_score"]))
        for row in rows
    ]


@app.get("/health")
def health():
    try:
        with _conn() as conn:
            with conn.cursor() as cur:
                cur.execute("select 1")
        return {"status": "ok", "db": "reachable"}
    except Exception as e:
        return {"status": "degraded", "db": str(e)}
