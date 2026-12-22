import Link from "next/link";

export default function FleetPortal() {
  return (
    <main className="portal">
      <header><Link href="/">← Dashboard</Link><span className="demo-badge">SIMULATED</span></header>
      <p className="eyebrow">FLEET OPERATIONS</p>
      <h1>Vehicle overview</h1>
      <p className="portal-lead">Demo telemetry only. No driver monitoring or live location is collected by this screen.</p>
      <section className="portal-panel">
        <div className="fleet-row"><strong>RD-001 · Raksha One</strong><span>EXAMPLE · INSPECT</span></div>
        <div className="fleet-metrics"><span><small>Signals</small><b>3 / 4 verified</b></span><span><small>Last reading</small><b>Simulated · just now</b></span><span><small>Events</small><b>None dispatched</b></span></div>
      </section>
    </main>
  );
}
