"""
basic api tests - using httpx TestClient
"""
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
from api.main import app

client = TestClient(app)


def test_health():
    with patch("api.main._conn") as mock_conn:
        mock_conn.return_value.__enter__ = MagicMock(return_value=MagicMock())
        mock_conn.return_value.__exit__ = MagicMock(return_value=False)
        resp = client.get("/health")
    assert resp.status_code == 200


def test_anomalies_empty(monkeypatch):
    mock_rows = []

    def fake_conn():
        conn = MagicMock()
        cur = MagicMock()
        cur.__enter__ = MagicMock(return_value=cur)
        cur.__exit__ = MagicMock(return_value=False)
        cur.fetchall.return_value = mock_rows
        conn.__enter__ = MagicMock(return_value=conn)
        conn.__exit__ = MagicMock(return_value=False)
        conn.cursor.return_value = cur
        return conn

    monkeypatch.setattr("api.main._conn", fake_conn)
    resp = client.get("/anomalies")
    assert resp.status_code == 200
    assert resp.json() == []


def test_severity_critical():
    from api.main import _severity
    assert _severity(4.5) == "CRITICAL"
    assert _severity(-4.1) == "CRITICAL"


def test_severity_high():
    from api.main import _severity
    assert _severity(3.0) == "HIGH"


def test_severity_unknown():
    from api.main import _severity
    assert _severity(None) == "UNKNOWN"
