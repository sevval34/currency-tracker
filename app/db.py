"""Database connection and table definition."""
from datetime import date, datetime, timezone

from sqlalchemy import Date, DateTime, Float, String, UniqueConstraint, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker

from app.config import DATABASE_URL

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)


class Base(DeclarativeBase):
    pass


class Rate(Base):
    """One day's exchange rate. Example: on 2026-12-16, 1 USD = 34.95 TRY"""

    __tablename__ = "rates"
    # One row per currency per day (so re-running the collector creates no duplicates)
    __table_args__ = (UniqueConstraint("base", "quote", "date", name="uq_rate_per_day"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    date: Mapped[date] = mapped_column(Date, index=True)
    base: Mapped[str] = mapped_column(String(3))   # USD
    quote: Mapped[str] = mapped_column(String(3))  # TRY
    rate: Mapped[float] = mapped_column(Float)
    fetched_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )


def init_db() -> None:
    """Create the tables if they don't exist yet."""
    Base.metadata.create_all(engine)
