"use client";

import { useEffect, useState } from "react";
import Link from "next/link";

type Severity = "L1" | "L2" | "L3";

const faults: Array<{ name: string; detail: string; severity: Severity; confidence: number }> = [
  { name: "Front brake pads", detail: "Wear estimate 72% · 2.1 mm remaining", severity: "L3", confidence: 91 },
  { name: "Battery health", detail: "Cranking voltage trend declining", severity: "L2", confidence: 84 },
  { name: "Tyre pressure", detail: "Rear tyre 5 PSI below baseline", severity: "L1", confidence: 96 },
];

type HealthSnapshot = {
  vhi: number | null;
  coverage: number;
  confidence: number;
  readiness: string;
};

export default function Home() {
  const [crashVisible, setCrashVisible] = useState(false);
  const [responseStep, setResponseStep] = useState(0);
  const [selectedFault, setSelectedFault] = useState(0);
  const [eventError, setEventError] = useState("");
  const [sendingEvent, setSendingEvent] = useState(false);
  const [healthSnapshot, setHealthSnapshot] = useState<HealthSnapshot | null>(null);
  const [healthError, setHealthError] = useState("");
  const [healthLoading, setHealthLoading] = useState(true);
  const fault = faults[selectedFault];

  async function refreshHealth() {
    setHealthLoading(true);
    setHealthError("");
    setHealthSnapshot(null);
    try {
      const response = await fetch("/api/v1/readiness", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ components: [], simulated: true }),
      });
      if (!response.ok) throw new Error(`Readiness service returned ${response.status}`);
      setHealthSnapshot(await response.json() as HealthSnapshot);
    } catch (error) {
      setHealthError(error instanceof Error ? error.message : "Could not load data coverage");
    } finally {
      setHealthLoading(false);
    }
  }

  useEffect(() => {
    void refreshHealth();
  }, []);

  async function simulateCrash() {
    setEventError("");
    setSendingEvent(true);
    try {
      const response = await fetch("/api/events", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ type: "CRASH_CONFIRMED", severity: "SEVERE" }),
      });
      if (!response.ok) throw new Error(`Event service returned ${response.status}`);
      setCrashVisible(true);
      setResponseStep(0);
    } catch (error) {
      setEventError(error instanceof Error ? error.message : "Could not record simulated event");
    } finally {
      setSendingEvent(false);
    }
  }

  return (
    <main className="app-shell">
      <aside className="sidebar">
        <div className="brand"><span className="brand-mark">R</span><span>Raksha<span>Drive</span></span></div>
        <nav>
          <button className="nav-item active"><span>⌂</span> Overview</button>
          <Link className="nav-item" href="/mechanic"><span>◉</span> Mechanic</Link>
          <Link className="nav-item" href="/fleet"><span>⌁</span> Fleet</Link>
          <Link className="nav-item" href="/developer"><span>⚑</span> Developer</Link>
        </nav>
        <div className="vehicle-card">
          <div className="vehicle-orb">RD</div>
          <div><strong>Raksha One</strong><small>MH 12 AB 4821</small></div>
          <span className="online-dot" />
        </div>
      </aside>

      <section className="content">
        <header className="topbar">
          <div><p>Monday, 20 December</p><h1>Good morning, Arjun</h1></div>
          <div className="actions">
            <button className="icon-button" aria-label="Notifications">♢<span /></button>
            <button className="profile">A</button>
          </div>
        </header>

        <div className="dashboard-grid">
          <section className="hero-card">
            <div className="hero-copy">
              <span className="status-pill"><i /> Read-only monitoring</span>
              <h2>Vehicle health<br /><em>{healthSnapshot?.readiness === "INSPECT_BEFORE_RIDING" ? "needs inspection" : "not verified"}</em></h2>
              <p>{healthSnapshot?.readiness === "INSPECT_BEFORE_RIDING" ? "No valid inputs are available. Unknown measurements are not healthy; this screen cannot clear a ride." : "Read-only status. This demo cannot clear a vehicle for riding."}</p>
              <button className="start-button" onClick={() => void refreshHealth()} disabled={healthLoading}>
                {healthLoading ? "Checking data…" : "Refresh data coverage"}
              </button>
              {healthError && <p className="event-error" role="alert">{healthError}</p>}
            </div>
            <div className="car-stage" aria-label="Vehicle health visualization">
              <div className="scan-ring ring-one" /><div className="scan-ring ring-two" />
              <div className="car"><div className="car-roof" /><div className="car-body"><span className="headlight left" /><span className="headlight right" /></div><div className="wheel left" /><div className="wheel right" /></div>
            </div>
          </section>

          <section className="card health-card">
            <div className="card-heading"><div><span>Vehicle health index</span><small>Calculated from measured inputs only</small></div><strong>{healthSnapshot?.vhi ?? "—"}</strong></div>
            <div className="health-score">
              <svg viewBox="0 0 120 120"><circle cx="60" cy="60" r="50" /><circle className="progress" cx="60" cy="60" r="50" style={{ strokeDasharray: `${Math.round((healthSnapshot?.coverage ?? 0) * 314)} 314` }} /></svg>
              <div><strong>{healthSnapshot ? `${Math.round(healthSnapshot.coverage * 100)}%` : "—"}</strong><small>Data coverage</small></div>
            </div>
            <div className="health-meta"><span>Diagnostic confidence</span><strong>{healthSnapshot ? `${Math.round(healthSnapshot.confidence * 100)}%` : "—"}</strong></div>
            {healthError && <p className="event-error" role="alert">{healthError}</p>}
            <div className="health-list">
              {faults.map((item, index) => (
                <button key={item.name} onClick={() => setSelectedFault(index)} className={selectedFault === index ? "selected" : ""}>
                  <span className={`severity ${item.severity.toLowerCase()}`}>{item.severity}</span>
                  <span><strong>{item.name}</strong><small>{item.detail}</small></span><b>›</b>
                </button>
              ))}
            </div>
          </section>

          <section className="card location-card">
            <div className="card-heading"><div><span>Safety status</span><small>Read-only demo · no hardware connected</small></div></div>
            <div className="map"><div className="road road-a" /><div className="road road-b" /><div className="road road-c" /><div className="map-pin"><span>R</span></div><div className="map-label"><strong>Simulated unit</strong><small>Location not collected</small></div></div>
          </section>

          <section className="card fault-card">
            <div className="card-heading"><div><span>Fault insight</span><small>Illustrative sample · not a diagnosis</small></div><button aria-label="More fault information">•••</button></div>
            <div className={`fault-visual ${fault.severity.toLowerCase()}`}><div className="part-ring"><span>{fault.confidence}%</span></div></div>
            <h3>{fault.name}</h3><p>{fault.detail}</p>
            <div className="confidence"><span><i style={{ width: `${fault.confidence}%` }} /></span><small>{fault.confidence}% sample confidence</small></div>
          </section>

          <section className="card response-card">
            <div className="card-heading"><div><span>Emergency response</span><small>Simulation console</small></div><span className="demo-badge">DEMO</span></div>
            <div className="timeline">
              {["Impact", "Verify", "Dispatch", "Tracking"].map((label, index) => (
                <div key={label} className={index <= responseStep ? "done" : ""}><i>{index < responseStep ? "✓" : index + 1}</i><span>{label}</span></div>
              ))}
            </div>
            {!crashVisible ? (
              <>
                <button className="crash-button" onClick={simulateCrash} disabled={sendingEvent}><span>⚠</span> {sendingEvent ? "Recording simulation…" : "Simulate crash event"}</button>
                {eventError && <p className="event-error" role="alert">{eventError}</p>}
              </>
            ) : (
              <div className="crash-result">
                <strong>{responseStep < 2 ? "Verification simulated" : "Dispatch stage · simulation only"}</strong>
                <p>{responseStep < 2 ? "Use this demo to preview a verification step." : "No family, hospital, or responder is contacted."}</p>
                <button onClick={() => responseStep >= 3 ? setCrashVisible(false) : setResponseStep((step) => step + 1)}>{responseStep >= 3 ? "Reset simulation" : "Advance response"}</button>
              </div>
            )}
          </section>
        </div>
      </section>
    </main>
  );
}
