import Link from "next/link";

export default function MechanicPortal() {
  return (
    <main className="portal">
      <header><Link href="/">← Dashboard</Link><span className="demo-badge">SIMULATED</span></header>
      <p className="eyebrow">MECHANIC WORKSPACE</p>
      <h1>Inspection queue</h1>
      <p className="portal-lead">Review reported conditions and record mechanic-verified findings. This demo does not issue service approvals.</p>
      <section className="portal-panel">
        <div><strong>Raksha One · MH 12 AB 4821</strong><small>Inspection requested · demo vehicle</small></div>
        <ul><li>Front brake pad wear — verify with caliper</li><li>Rear tyre pressure — verify with calibrated gauge</li></ul>
        <button disabled>Record verified repair · not connected</button>
      </section>
    </main>
  );
}
