import { Suspense } from "react";
import { LatestRates } from "./components/LatestRates";

export default function Home() {
  return (
    <main className="container">
      <h1>Currency Tracker</h1>
      {/* The title is sent right away; the rates stream in once the API answers */}
      <Suspense fallback={<p className="muted">Loading rates…</p>}>
        <LatestRates />
      </Suspense>
    </main>
  );
}
