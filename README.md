# Currency Tracker

A small service that regularly fetches exchange rates (USD, EUR, GBP → TRY) from the free [Frankfurter API](https://frankfurter.dev), stores them in a database, serves them through a REST API and shows them on a Next.js dashboard.

This is a DevOps learning project: each stage adds a new layer on top of it (Docker, HTTPS, CI/CD, monitoring...).

## Architecture

```
Frankfurter API  →  collector  →  database    →  api (FastAPI)  →  frontend (Next.js)  →  browser
                   (hourly)       PostgreSQL     port 8000          port 3000
                                  (SQLite locally)
```

| Path | What it does |
|---|---|
| `app/config.py` | All settings (read from environment variables) |
| `app/db.py` | Database connection and the `rates` table |
| `app/collector.py` | Fetches rates from the API and stores them |
| `app/api.py` | REST API that serves the rates |
| `tests/` | Automated tests |
| `frontend/` | Next.js dashboard (see [frontend/README.md](frontend/README.md)) |
| `Dockerfile` | Image for the api and collector |
| `docker-compose.yml` | Runs all services together |

## Quick start with Docker

Requires Docker with Docker Compose.

```bash
cp .env.example .env      # then edit .env and set a real POSTGRES_PASSWORD
docker compose up --build
```

Then open:
- http://localhost:3000 (dashboard)
- http://localhost:8000/docs (API docs)

On first start the collector fetches the last 365 days, which takes a few seconds.

| Service | What it runs | Port |
|---|---|---|
| `db` | PostgreSQL 17 | internal only |
| `api` | FastAPI backend | 8000 |
| `collector` | Fetches rates every hour | none |
| `frontend` | Next.js dashboard | 3000 |

Useful commands:
```bash
docker compose ps                  # status and health of each service
docker compose logs -f collector   # follow one service's logs
docker compose down                # stop everything (data is kept)
docker compose down -v             # stop and delete the database too
```

## Local development without Docker

Requires Python 3.11 or newer.

**Windows (PowerShell)**
```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```
If you see "running scripts is disabled on this system", run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once and try again.

**Linux / macOS**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Running

Open two terminals and activate the virtual environment in both.

**Terminal 1: collect rates**
```bash
# First run: also fetch the last 30 days, then exit
python -m app.collector --backfill 30 --once

# Keep running (fetches every hour), stop with Ctrl+C
python -m app.collector
```

**Terminal 2: start the API**
```bash
uvicorn app.api:app --reload
```

Try it in your browser:
- http://localhost:8000/docs (interactive API docs)
- http://localhost:8000/rates/latest
- http://localhost:8000/rates/history?currency=USD&days=30
- http://localhost:8000/health

**Terminal 3: start the dashboard** (requires Node.js 20 or newer)
```bash
cd frontend
npm install
npm run dev
```
Then open http://localhost:3000

## Tests

```bash
pytest
```

The tests use fake data instead of the real API, so they run offline.

## Configuration

Set with environment variables (see `.env.example`):

| Variable | Default | Description |
|---|---|---|
| `DATABASE_URL` | `sqlite:///./rates.db` | Database URL |
| `CURRENCIES` | `USD,EUR,GBP` | Currencies to track |
| `TARGET_CURRENCY` | `TRY` | Currency the rates are quoted in |
| `FETCH_INTERVAL_MINUTES` | `60` | How often the collector runs |
| `LOG_LEVEL` | `INFO` | Log verbosity |

Example:
```powershell
$env:CURRENCIES="USD,CHF"; python -m app.collector --once   # PowerShell
```
```bash
CURRENCIES=USD,CHF python -m app.collector --once          # Linux / macOS
```

## Notes

- Central banks publish reference rates once or a few times a day. The collector runs hourly, but the same day is updated rather than stored twice.
- No new rates are published on weekends and holidays; that's expected.

## Roadmap

- [x] v0.1: collector + API + SQLite + tests
- [x] Version control with Git and GitHub
- [x] Next.js dashboard (charts)
- [x] Docker, Docker Compose and PostgreSQL
- [ ] Deploy to a server with a domain and HTTPS (Caddy)
- [ ] CI/CD with GitHub Actions
- [ ] Monitoring (Uptime Kuma, Prometheus, Grafana)
- [ ] Telegram rate alerts
