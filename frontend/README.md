# Frontend

Next.js dashboard for Currency Tracker. It shows the latest rates and history charts.

## How it talks to the backend

```
browser  →  Next.js (this app, port 3000)  →  Python API (port 8000)
```

The browser only talks to Next.js. Server components and the `/api/history`
route call the Python API on the server side, so the backend never has to be
exposed to the internet and needs no CORS setup.

| Path | What it does |
|---|---|
| `app/page.tsx` | The page |
| `app/components/LatestRates.tsx` | Server component: latest rates and daily change |
| `app/components/HistoryExplorer.tsx` | Client component: interactive chart |
| `app/api/history/route.ts` | Proxies history requests to the Python API |
| `app/api/health/route.ts` | Health check for the frontend |
| `lib/api.ts` | Functions that call the Python API |

## Running

The Python API must be running first (see the main README).

```bash
npm install
npm run dev
```

Open http://localhost:3000

## Configuration

| Variable | Default | Description |
|---|---|---|
| `API_URL` | `http://localhost:8000` | Where the Python API lives (read at request time) |

## Other commands

```bash
npm run lint    # check code style
npm run build   # production build
npm start       # run the production build
```
