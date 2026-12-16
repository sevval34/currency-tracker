"""Collector: fetches exchange rates from the API and stores them in the database.

Usage:
    python -m app.collector                # runs forever, every FETCH_INTERVAL_MINUTES
    python -m app.collector --once         # runs once and exits
    python -m app.collector --backfill 30  # also fetches the last 30 days (for charts)
"""
import argparse
import logging
import time
from datetime import date, timedelta

import httpx
from sqlalchemy import select

from app import config
from app.db import Rate, SessionLocal, init_db

logging.basicConfig(
    level=config.LOG_LEVEL,
    format="%(asctime)s %(levelname)s [collector] %(message)s",
)
log = logging.getLogger(__name__)


def fetch_rates(base: str, quote: str, start: date | None = None, retries: int = 3) -> list[dict]:
    """Fetch rates from the API.

    Without start, returns only the latest rate. With start, returns one rate
    per day from start until today. Each row looks like: {date, base, quote, rate}

    Network errors and timeouts are retried with a growing wait (2s, 4s, ...).
    """
    params = {"base": base, "quotes": quote}
    if start:
        params["from"] = start.isoformat()

    for attempt in range(1, retries + 1):
        try:
            response = httpx.get(f"{config.API_BASE_URL}/rates", params=params, timeout=30)
            response.raise_for_status()  # raises an exception on 4xx/5xx responses
            return response.json()
        except (httpx.TimeoutException, httpx.ConnectError) as exc:
            if attempt == retries:
                raise
            wait = 2 ** attempt
            log.warning("%s/%s attempt %d failed (%s), retrying in %ds", base, quote, attempt, exc, wait)
            time.sleep(wait)


def save_rates(rows: list[dict]) -> int:
    """Write rows to the database, updating a day if it already exists. Returns the number of new rows."""
    new_count = 0
    with SessionLocal() as session:
        for row in rows:
            row_date = date.fromisoformat(row["date"])
            existing = session.scalar(
                select(Rate).where(
                    Rate.base == row["base"],
                    Rate.quote == row["quote"],
                    Rate.date == row_date,
                )
            )
            if existing:
                existing.rate = row["rate"]
            else:
                session.add(Rate(date=row_date, base=row["base"], quote=row["quote"], rate=row["rate"]))
                new_count += 1
        session.commit()
    return new_count


def run_once(backfill_days: int = 0) -> None:
    """Fetch rates once for every tracked currency."""
    start = date.today() - timedelta(days=backfill_days) if backfill_days else None

    for base in config.CURRENCIES:
        try:
            rows = fetch_rates(base, config.TARGET_CURRENCY, start)
            new = save_rates(rows)
            latest = rows[-1] if rows else None
            if latest:
                log.info("%s/%s = %.4f (%s) | %d new rows",
                         base, config.TARGET_CURRENCY, latest["rate"], latest["date"], new)
            else:
                log.warning("No data returned for %s/%s", base, config.TARGET_CURRENCY)
        except httpx.HTTPError as exc:
            # If one currency fails, keep going with the others instead of crashing
            log.error("Failed to fetch %s/%s: %s", base, config.TARGET_CURRENCY, exc)


def main() -> None:
    parser = argparse.ArgumentParser(description="Exchange rate collector")
    parser.add_argument("--once", action="store_true", help="Run once and exit")
    parser.add_argument("--backfill", type=int, default=0, metavar="DAYS",
                        help="Also fetch the last N days of history")
    args = parser.parse_args()

    init_db()
    run_once(backfill_days=args.backfill)

    if args.once:
        return

    log.info("Running every %d minutes. Press Ctrl+C to stop.", config.FETCH_INTERVAL_MINUTES)
    while True:
        time.sleep(config.FETCH_INTERVAL_MINUTES * 60)
        run_once()


if __name__ == "__main__":
    main()
