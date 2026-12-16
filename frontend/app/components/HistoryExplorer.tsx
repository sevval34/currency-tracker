"use client";
// Client component: runs in the browser so the user can pick currencies and
// date ranges. It fetches data from our own /api/history route.
import { useEffect, useState } from "react";
import {
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import type { History } from "@/lib/api";

const RANGES = [7, 30, 90, 365];
const COLORS = ["#2563eb", "#16a34a", "#dc2626", "#9333ea", "#ea580c"];

type Row = { date: string } & Record<string, number | string>;

export function HistoryExplorer({ currencies, quote }: { currencies: string[]; quote: string }) {
  const [selected, setSelected] = useState<string[]>(
    currencies.includes("USD") ? ["USD"] : currencies.slice(0, 1),
  );
  const [days, setDays] = useState(30);
  const [normalize, setNormalize] = useState(false);
  const [histories, setHistories] = useState<History[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (selected.length === 0) return;
    let cancelled = false;

    async function load() {
      setLoading(true);
      setError(null);
      try {
        const results = await Promise.all(
          selected.map(async (currency) => {
            const response = await fetch(`/api/history?currency=${currency}&days=${days}`);
            if (!response.ok) throw new Error(`Couldn't load ${currency} (${response.status})`);
            return (await response.json()) as History;
          }),
        );
        if (!cancelled) setHistories(results);
      } catch (e) {
        if (!cancelled) setError(e instanceof Error ? e.message : "Couldn't load data");
      } finally {
        if (!cancelled) setLoading(false);
      }
    }

    load();
    return () => {
      cancelled = true;
    };
  }, [selected, days]);

  function toggle(currency: string) {
    setSelected((current) =>
      current.includes(currency) ? current.filter((c) => c !== currency) : [...current, currency],
    );
  }

  // Merge the series into one row per date: { date, USD: 35.1, EUR: 37.2 }
  const byDate = new Map<string, Row>();
  for (const history of histories.filter((h) => selected.includes(h.base))) {
    const first = history.points[0]?.rate;
    for (const point of history.points) {
      const row = byDate.get(point.date) ?? { date: point.date };
      row[history.base] = normalize && first ? ((point.rate / first - 1) * 100) : point.rate;
      byDate.set(point.date, row);
    }
  }
  const data = [...byDate.values()].sort((a, b) => a.date.localeCompare(b.date));

  return (
    <section className="panel">
      <div className="controls">
        <div className="group">
          {currencies.map((currency) => (
            <button
              key={currency}
              className={selected.includes(currency) ? "chip active" : "chip"}
              onClick={() => toggle(currency)}
            >
              {currency}
            </button>
          ))}
        </div>
        <div className="group">
          {RANGES.map((range) => (
            <button
              key={range}
              className={days === range ? "chip active" : "chip"}
              onClick={() => setDays(range)}
            >
              {range === 365 ? "1y" : `${range}d`}
            </button>
          ))}
        </div>
        <label className="muted">
          <input type="checkbox" checked={normalize} onChange={(e) => setNormalize(e.target.checked)} />{" "}
          % change
        </label>
      </div>

      {selected.length === 0 && <p className="notice">Pick at least one currency.</p>}
      {error && <p className="notice error">{error}</p>}

      {selected.length > 0 && !error && (
        <div className={loading ? "chart loading" : "chart"}>
          <ResponsiveContainer width="100%" height={360}>
            <LineChart data={data} margin={{ top: 8, right: 16, bottom: 8, left: 8 }}>
              <CartesianGrid strokeDasharray="3 3" opacity={0.3} />
              <XAxis dataKey="date" minTickGap={32} />
              <YAxis
                domain={["auto", "auto"]}
                tickFormatter={(v: number) => (normalize ? `${v.toFixed(1)}%` : v.toFixed(2))}
                width={64}
              />
              <Tooltip
                formatter={(v) =>
                  typeof v === "number" ? (normalize ? `${v.toFixed(2)}%` : `${v.toFixed(4)} ${quote}`) : v
                }
              />
              <Legend />
              {selected.map((currency) => (
                <Line
                  key={currency}
                  type="monotone"
                  dataKey={currency}
                  stroke={COLORS[currencies.indexOf(currency) % COLORS.length]}
                  dot={false}
                  strokeWidth={2}
                  connectNulls
                />
              ))}
            </LineChart>
          </ResponsiveContainer>
        </div>
      )}
    </section>
  );
}
