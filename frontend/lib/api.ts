// Talks to our Python API (the backend).
//
// This file only runs on the server (Next.js server components and route
// handlers), never in the browser. The browser only talks to Next.js, so the
// backend doesn't need to be exposed to the internet at all.

// Where the backend lives. Locally it's localhost; in Docker it will be the
// API container's name, e.g. http://api:8000. Read at request time, so the
// same build works in every environment.
export function apiUrl(): string {
  return process.env.API_URL ?? "http://localhost:8000";
}

export type LatestRate = {
  base: string;
  quote: string;
  rate: number;
  date: string;
};

export type HistoryPoint = {
  date: string;
  rate: number;
};

export type History = {
  base: string;
  quote: string;
  points: HistoryPoint[];
};

export class ApiError extends Error {
  constructor(
    message: string,
    public status?: number,
  ) {
    super(message);
  }
}

async function getJson<T>(path: string): Promise<T> {
  let response: Response;
  try {
    response = await fetch(`${apiUrl()}${path}`, { signal: AbortSignal.timeout(10_000) });
  } catch {
    throw new ApiError(`Can't reach the API at ${apiUrl()}`);
  }
  if (!response.ok) {
    throw new ApiError(`API returned ${response.status} for ${path}`, response.status);
  }
  return response.json() as Promise<T>;
}

export function getLatestRates(): Promise<LatestRate[]> {
  return getJson<LatestRate[]>("/rates/latest");
}

export function getHistory(currency: string, days: number): Promise<History> {
  const params = new URLSearchParams({ currency, days: String(days) });
  return getJson<History>(`/rates/history?${params}`);
}
