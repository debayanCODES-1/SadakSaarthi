# PROGRESS.md

## 2026-12-20 — Phases 1–7 MVP foundation

- [x] Backend foundation: FastAPI, SQLAlchemy, PostgreSQL, Alembic, signals/events/readiness API.
- [x] Engine foundation: weighted VHI, coverage, confidence, readiness precedence, Python/TypeScript parity vectors.
- [x] Profile tooling: JSON Schema, demo profile, CLI validation, non-demo TODO threshold rejection.
- [x] Hardware/simulation: deterministic scenario API/CLI, MQTT bridge, receive-only ESP-IDF sketch.
- [x] Mobile: installable responsive PWA and offline telemetry queue; native sensor/BLE capture remains future work.
- [x] Portals: rider, mechanic, fleet, and developer demo surfaces.
- [x] ML foundation: pressure-temperature compensation and uncertainty-bearing rule baseline.
- [x] CI and Docker Compose: integration test/build workflow, PostgreSQL, Redis, Mosquitto, API, ingestion, web.
- [x] Safety boundaries: persistent simulation label, no hardware data acceptance without auth/consent, and no real dispatch/actuation.
