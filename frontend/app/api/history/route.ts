// GET /api/history?currency=USD&days=30
//
// The chart in the browser calls this route, and this route calls the Python
// API on the server side. This "backend for frontend" pattern means:
//   - the browser never needs to know where the backend lives
//   - no CORS setup is needed on the backend
//   - the backend can stay private inside the Docker network
import type { NextRequest } from "next/server";
import { ApiError, getHistory } from "@/lib/api";

export async function GET(request: NextRequest) {
  const currency = (request.nextUrl.searchParams.get("currency") ?? "USD").toUpperCase();
  const days = Number(request.nextUrl.searchParams.get("days") ?? "30");

  if (!/^[A-Z]{3}$/.test(currency) || !Number.isInteger(days) || days < 1 || days > 365) {
    return Response.json({ error: "Invalid currency or days" }, { status: 400 });
  }

  try {
    return Response.json(await getHistory(currency, days));
  } catch (error) {
    const status = error instanceof ApiError && error.status ? error.status : 502;
    const message = error instanceof Error ? error.message : "Unknown error";
    return Response.json({ error: message }, { status });
  }
}
