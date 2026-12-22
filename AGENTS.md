# AGENTS.md

## Mission

Build RakshaDrive as a read-only, edge-first vehicle-health and pre-ride safety prototype.

## Hard rules

- Never implement ignition, brake, motor, throttle, or immobilizer control.
- CAN must remain listen-only; no firmware command may actuate a vehicle.
- Unknown, stale, missing, or invalid data must produce `UNVERIFIED`, never healthy.
- Separate Vehicle Health Index from ride readiness.
- Safety-critical overrides are never averaged away.
- The LLM may explain only grounded content; it never decides health or dispatch.
- Label every synthetic scenario and export `SIMULATED`.
- Vehicle-profile thresholds must originate from OEM data. `TODO_FROM_OEM_MANUAL` is invalid unless `demo: true`.
- Record every consent purpose, export, and erase request.
- Every model must report uncertainty and start behind shadow mode.
- Update `PROGRESS.md` after each implementation phase.

## Engineering

- Use typed code and migrations.
- Canonical signal and golden-vector changes require matching Python and TypeScript engine vectors.
- No secrets in source control.
- No real crash or safety-performance claims.
