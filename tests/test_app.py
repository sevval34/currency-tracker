"""Tests. Run with: pytest

We don't call the real API; fetch_rates is replaced with fake data (a mock).
That way the tests run offline and stay fast in CI/CD.
"""
import os
from datetime import date, timedelta

# Use a separate database file so tests never touch real data.
# This must run BEFORE the app modules are imported.
os.environ["DATABASE_URL"] = "sqlite:///./test_rates.db"

import pytest
from fastapi.testclient import TestClient

from app import collector
from app.api import app
from app.db import Base, engine, init_db

TODAY = date.today()
YESTERDAY = TODAY - timedelta(days=1)


def fake_fetch(base, quote, start=None):
    rates = {"USD": 35.0, "EUR": 37.0, "GBP": 44.0}
    rows = [{"date": YESTERDAY.isoformat(), "base": base, "quote": quote, "rate": rates[base] - 0.5}]
    rows.append({"date": TODAY.isoformat(), "base": base, "quote": quote, "rate": rates[base]})
    return rows


@pytest.fixture(autouse=True)
def clean_db():
    Base.metadata.drop_all(engine)
    init_db()
    yield
    Base.metadata.drop_all(engine)


@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_latest_empty_returns_404(client):
    assert client.get("/rates/latest").status_code == 404


def test_collector_then_api(client, monkeypatch):
    monkeypatch.setattr(collector, "fetch_rates", fake_fetch)
    collector.run_once()

    latest = client.get("/rates/latest").json()
    assert {r["base"]: r["rate"] for r in latest} == {"EUR": 37.0, "GBP": 44.0, "USD": 35.0}

    history = client.get("/rates/history", params={"currency": "usd", "days": 7}).json()
    assert [p["rate"] for p in history["points"]] == [34.5, 35.0]


def test_collector_does_not_duplicate(monkeypatch):
    monkeypatch.setattr(collector, "fetch_rates", fake_fetch)
    first = collector.save_rates(fake_fetch("USD", "TRY"))
    second = collector.save_rates(fake_fetch("USD", "TRY"))
    assert (first, second) == (2, 0)
