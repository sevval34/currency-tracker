"""REST API that serves the exchange rates stored in the database.

Run:
    uvicorn app.api:app --reload

Then open in your browser:
    http://localhost:8000/docs   -> interactive, auto-generated API docs
"""
from contextlib import asynccontextmanager
from datetime import date, timedelta

from fastapi import FastAPI, HTTPException, Query
from sqlalchemy import func, select, text

from app import config
from app.db import Rate, SessionLocal, init_db


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()  # make sure the tables exist on startup
    yield


app = FastAPI(title="Currency Tracker API", version="0.1.0", lifespan=lifespan)


@app.get("/health")
def health():
    """Health check. Monitoring tools (Uptime Kuma, Docker, Kubernetes) will call this."""
    try:
        with SessionLocal() as session:
            session.execute(text("SELECT 1"))
        return {"status": "ok"}
    except Exception as exc:  # database unreachable
        raise HTTPException(status_code=503, detail=f"database error: {exc}")


@app.get("/rates/latest")
def latest_rates():
    """The most recent rate for each tracked currency."""
    with SessionLocal() as session:
        # Find the latest date for each base currency
        latest_dates = (
            select(Rate.base, func.max(Rate.date).label("max_date"))
            .where(Rate.quote == config.TARGET_CURRENCY)
            .group_by(Rate.base)
            .subquery()
        )
        rows = session.scalars(
            select(Rate)
            .join(latest_dates, (Rate.base == latest_dates.c.base) & (Rate.date == latest_dates.c.max_date))
            .where(Rate.quote == config.TARGET_CURRENCY)
            .order_by(Rate.base)
        ).all()

    if not rows:
        raise HTTPException(status_code=404, detail="No data yet. Run the collector first.")

    return [{"base": r.base, "quote": r.quote, "rate": r.rate, "date": r.date.isoformat()} for r in rows]


@app.get("/rates/history")
def rate_history(
    currency: str = Query("USD", min_length=3, max_length=3, description="Example: USD"),
    days: int = Query(30, ge=1, le=365, description="Number of days of history"),
):
    """The last N days of rates for one currency (for charts)."""
    start = date.today() - timedelta(days=days)
    with SessionLocal() as session:
        rows = session.scalars(
            select(Rate)
            .where(
                Rate.base == currency.upper(),
                Rate.quote == config.TARGET_CURRENCY,
                Rate.date >= start,
            )
            .order_by(Rate.date)
        ).all()

    if not rows:
        raise HTTPException(status_code=404, detail=f"No data for {currency.upper()}")

    return {
        "base": currency.upper(),
        "quote": config.TARGET_CURRENCY,
        "points": [{"date": r.date.isoformat(), "rate": r.rate} for r in rows],
    }
