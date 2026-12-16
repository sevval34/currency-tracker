// Server component: fetches the latest rates on the server and renders cards.
// It runs on every request, so the page always shows fresh data.
import { connection } from "next/server";
import { ApiError, getHistory, getLatestRates, type LatestRate } from "@/lib/api";
import { HistoryExplorer } from "./HistoryExplorer";

type RateWithChange = LatestRate & { changePercent: number | null };

async function loadRates(): Promise<RateWithChange[]> {
  const latest = await getLatestRates();

  // Compare each currency with the previous day to show the daily change
  return Promise.all(
    latest.map(async (item) => {
      const { points } = await getHistory(item.base, 7);
      const previous = points.length >= 2 ? points[points.length - 2].rate : null;
      const changePercent = previous ? ((item.rate - previous) / previous) * 100 : null;
      return { ...item, changePercent };
    }),
  );
}

export async function LatestRates() {
  // Render at request time (not at build time), so we always read fresh data
  // and the API_URL environment variable of the running container.
  await connection();

  let rates: RateWithChange[];
  try {
    rates = await loadRates();
  } catch (error) {
    if (error instanceof ApiError && error.status === 404) {
      return (
        <p className="notice">
          No data yet. Run the collector first:{" "}
          <code>python -m app.collector --backfill 30 --once</code>
        </p>
      );
    }
    return (
      <p className="notice error">
        {error instanceof Error ? error.message : "Something went wrong"}. Is the API running?
        Start it with <code>uvicorn app.api:app</code>
      </p>
    );
  }

  const quote = rates[0].quote;
  const lastUpdate = rates.map((r) => r.date).sort().at(-1);

  return (
    <>
      <p className="muted">
        Rates in {quote} · last update {lastUpdate}
      </p>

      <section className="cards">
        {rates.map((r) => (
          <article key={r.base} className="card">
            <span className="muted">
              {r.base}/{r.quote}
            </span>
            <strong className="rate">{r.rate.toFixed(4)}</strong>
            {r.changePercent !== null && (
              <span className={r.changePercent >= 0 ? "up" : "down"}>
                {r.changePercent >= 0 ? "▲" : "▼"} {Math.abs(r.changePercent).toFixed(2)}%
              </span>
            )}
          </article>
        ))}
      </section>

      <HistoryExplorer currencies={rates.map((r) => r.base)} quote={quote} />
    </>
  );
}
