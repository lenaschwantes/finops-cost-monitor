from infra.localstack.seed_billing import generate_rows


def test_generate_rows_count():
    rows = generate_rows(days=10)
    # 10 days * 6 services * 4 teams
    assert len(rows) == 10 * 6 * 4


def test_no_negative_costs():
    rows = generate_rows(days=30)
    assert all(r["cost_usd"] >= 0 for r in rows)


def test_anomaly_injected():
    """the spike for EC2/data team should be detectable"""
    rows = generate_rows(days=10)
    ec2_data = [
        r for r in rows
        if r["service"] == "EC2" and r["team"] == "data"
    ]
    costs = [r["cost_usd"] for r in ec2_data]
    # spike at day 3 should be the max
    assert max(costs) > sum(costs) / len(costs) * 2
