"""Application settings.

All settings are read from environment variables, so the same code runs
unchanged on your laptop, on a server and inside Docker.
(This is the "config" rule of the 12-factor app methodology.)
"""
import os

# Database URL. SQLite for now (a single file, nothing to install).
# In the Docker stage, switching to PostgreSQL only means changing this value:
#   postgresql+psycopg://user:password@db:5432/currency
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./rates.db")

# Exchange rate API we fetch from
API_BASE_URL = os.getenv("API_BASE_URL", "https://api.frankfurter.dev/v2")

# Currencies to track (comma separated) and the currency they are quoted in
CURRENCIES = [c.strip().upper() for c in os.getenv("CURRENCIES", "USD,EUR,GBP").split(",") if c.strip()]
TARGET_CURRENCY = os.getenv("TARGET_CURRENCY", "TRY").upper()

# How often the collector runs, in minutes
FETCH_INTERVAL_MINUTES = int(os.getenv("FETCH_INTERVAL_MINUTES", "60"))

# Log level: DEBUG, INFO, WARNING, ERROR
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()
