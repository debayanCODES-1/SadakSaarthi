"use client";

import Link from "next/link";
import { useState } from "react";

const scenarios = [
  "healthy",
  "slow_tyre_leak",
  "worn_front_pad",
  "critical_rear_pad",
  "weak_battery",
  "sensor_dropout",
  "stale_gateway",
  "phone_drop_false_positive",
  "speed_bump_false_positive",
] as const;

export default function DeveloperPortal() {
  const [scenario, setScenario] = useState<(typeof scenarios)[number]>("healthy");
  const [output, setOutput] = useState("");
  const [error, setError] = useState("");

  async function runScenario() {
    setError("");
    try {
      const response = await fetch("/api/v1/simulator/scenarios", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ scenario, seed: 1 }),
      });
      if (!response.ok) throw new Error(`Scenario service returned ${response.status}`);
      setOutput(JSON.stringify(await response.json(), null, 2));
    } catch (error) {
      setError(error instanceof Error ? error.message : "Could not generate scenario");
    }
  }

  async function submitSignals() {
    setError("");
    try {
      const fixture = JSON.parse(output) as { readings?: unknown[] };
      if (!fixture.readings?.length) throw new Error("Generate a scenario before submitting signals");
      const response = await fetch("/api/v1/signals", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ readings: fixture.readings }),
      });
      const result = await response.json();
      if (!response.ok) throw new Error(result.detail ?? `Ingestion service returned ${response.status}`);
      setOutput((previous) => `${previous}\n\nINGESTION RESULT\n${JSON.stringify(result, null, 2)}`);
    } catch (error) {
      setError(error instanceof Error ? error.message : "Could not submit signals");
    }
  }

  return (
    <main className="portal">
      <header><Link href="/">← Dashboard</Link><span className="demo-badge">LOCAL SIMULATOR</span></header>
      <p className="eyebrow">DEVELOPER CONSOLE</p>
      <h1>Scenario Director</h1>
      <p className="portal-lead">Deterministic, simulated signal fixtures exercise health and unknown-data paths. Nothing is sent to a vehicle.</p>
      <section className="portal-panel">
        <label htmlFor="scenario">Scenario</label>
        <div className="scenario-row">
          <select id="scenario" value={scenario} onChange={(event) => setScenario(event.target.value as (typeof scenarios)[number])}>
            {scenarios.map((item) => <option key={item} value={item}>{item.replaceAll("_", " ")}</option>)}
          </select>
          <button onClick={runScenario}>Generate envelopes</button>
        </div>
        {error && <p role="alert">{error}</p>}
        {output && <><button onClick={submitSignals}>Submit fixture to telemetry API</button><pre>{output}</pre></>}
      </section>
    </main>
  );
}
