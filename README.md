# RakshaDrive

**Predict. Prevent. Respond.**

RakshaDrive is an edge-first two-wheeler safety prototype based on the provided build brief. The current deliverable is a locally runnable, simulated full-stack foundation—not a validated vehicle-safety product.

> **Persistent demo notice:** All dashboard and simulator data is marked simulated. No live emergency service is called, no real vehicle data is accepted by the unauthenticated demo API, and no ignition, brake, motor, or relay actuation is implemented.

## 3D system view

```mermaid
flowchart TB
  subgraph EDGE["EDGE / HARDWARE PROTOTYPE — RECEIVE ONLY"]
    VEHICLE[("Vehicle signals")]
    FW["ESP32-S3 sketch\nTWAI listen-only"]
    SIM["Scenario Director\nseeded signal envelopes"]
    VEHICLE -. "listen-only wiring required" .-> FW
    SIM -->|vcan fixture| API
  end
  subgraph DATA["LOCAL DEVELOPMENT STACK"]
    MQTT["Mosquitto MQTT 5\nlocal anonymous broker"]
    INGEST["MQTT ingest bridge"]
    API["FastAPI\nvalidation · readiness · profile"]
    PG[("PostgreSQL\nAlembic migrations")]
    REDIS["Redis\nreserved for worker/cache phase"]
    MQTT --> INGEST --> API
    API --> PG
    API -. future queue .-> REDIS
  end
  subgraph CLIENTS["CLIENTS"]
    PWA["Next.js PWA\nrider dashboard"]
    MECH["Mechanic demo"]
    FLEET["Fleet demo"]
    DEV["Developer console"]
  end
  API <--> PWA
  PWA --> MECH
  PWA --> FLEET
  PWA --> DEV
  classDef hardware fill:#153b32,color:white,stroke:#72a98e
  classDef simulated fill:#fff3e8,color:#70452d,stroke:#d69b72
  classDef data fill:#e7f0e9,color:#19372d,stroke:#82a991
  class VEHICLE,FW hardware
  class SIM simulated
  class MQTT,INGEST,API,PG,REDIS data
```

```text
  hardware (receive-only sketch)       simulator (deterministic, SIMULATED)
                 │                                  │
                 └───────────────┐    ┌─────────────┘
                                 ▼    ▼
  MQTT broker ──► ingestion bridge ──► FastAPI ──► PostgreSQL
                                             ▲
                                             │ HTTP
                             Next.js installable PWA
                               ├─ rider dashboard
                               ├─ mechanic demo
                               ├─ fleet demo
                               └─ developer console
```

## Implemented foundation

- **API and storage:** FastAPI endpoints, PostgreSQL schema migration, SQLAlchemy persistence, and SQLite-compatible local tests.
- **Signals and profiles:** canonical signal-envelope JSON Schema, demo vehicle profile, and `rd-profile validate` CLI behavior.
- **Safety engine:** pure Python and TypeScript VHI/coverage/confidence and ordered ride-readiness decisions; shared golden vectors and tests.
- **Simulator:** deterministic seed-based fixtures for healthy conditions, wear, battery, sensor dropout, stale data, and false-positive-like events.
- **Ingestion:** local Mosquitto MQTT broker and a bridge that validates telemetry through the API. Real device sources are rejected by the unauthenticated demo API.
- **Mobile access:** responsive installable PWA with cached app shell and a local IndexedDB queue for telemetry while offline. Native BLE and phone sensor collection are not enabled.
- **Web portals:** rider dashboard, mechanic demo, fleet demo, and developer scenario console.
- **ML baseline:** temperature-compensated tyre-pressure estimate with an uncertainty interval; no trained model is shipped.
- **Firmware:** receive-only ESP-IDF sketch with TWAI listen-only mode and hardware-silent pin placeholder; board-specific build and wiring still require validation.
- **Operations:** Docker Compose stack, migrations, tests, and CI build/test workflow.

## Quick start

Docker Compose is the supported all-in-one local demo:

```bash
docker compose up --build
```

Open:

- Web/PWA: <http://localhost:3000>
- FastAPI docs: <http://localhost:8000/docs>
- MQTT broker: `localhost:1883` (anonymous, local demo only)
- PostgreSQL: `localhost:5432` (local demo credentials; do not expose publicly)

Published ports bind to loopback only. The MQTT broker allows anonymous local-demo clients and must not be made internet-accessible.

Stop the stack with `Ctrl+C`, or run `docker compose down`. To remove demo database/broker data as well, run `docker compose down -v`.

For a non-default local database password, copy `.env.example` to `.env` and set `POSTGRES_PASSWORD`. The Compose default is explicitly for local development and is not a production credential.

## Run a scenario

Use the Developer console at <http://localhost:3000/developer> or run:

```bash
python3 sim/scenario.py sensor_dropout --api http://localhost:8000
python3 sim/scenario.py slow_tyre_leak --seed 7 --ingest --api http://localhost:8000
```

Supported scenarios include `healthy`, `slow_tyre_leak`, `worn_front_pad`, `critical_rear_pad`, `weak_battery`, `sensor_dropout`, `stale_gateway`, `phone_drop_false_positive`, and `speed_bump_false_positive`.

## API examples

```bash
curl http://localhost:8000/health
curl -X POST http://localhost:8000/v1/simulator/scenarios \
  -H 'Content-Type: application/json' \
  -d '{"scenario":"sensor_dropout","seed":1}'
curl -X POST http://localhost:8000/v1/readiness \
  -H 'Content-Type: application/json' \
  -d '{"components":[{"id":"front-brake","state":"UNVERIFIED","score":0,"coverage":0,"confidence":0,"safety_critical":true,"essential_for_ride":true}]}'
```

The API persists signal telemetry and simulated events. It does **not** dispatch crash reports, authorize vehicle readiness from hardware, or accept `can`, `obd`, BLE, phone, or BMS live data. Currently only `vcan`-tagged simulator readings can be ingested; identity, per-purpose consent, and device credentials must exist before real telemetry is enabled.

## Vehicle profiles

Validate a profile using the CLI:

```bash
./bin/rd-profile validate vehicle-profiles/sim-ice-125-v1.yaml
```

`TODO_FROM_OEM_MANUAL` threshold placeholders are accepted only in `demo: true` profiles. A production profile with unresolved values fails validation. Thresholds must come from the applicable OEM manual; this repo does not invent safety thresholds.

## Development and tests

Requirements: Node.js 24+, Python 3.13+, and Docker Compose.

```bash
npm ci
python3 -m venv .venv
.venv/bin/pip install -r services/api/requirements.txt
PATH="$PWD/.venv/bin:$PATH" npm test
npm run build
```

`npm test` runs Python engine, profile, ML baseline, API tests, and TypeScript engine tests. The API tests use the local SQLite fallback; Compose uses PostgreSQL and applies Alembic migrations.

## Technology choices and honest limits

The core development stack is Next.js/React/TypeScript, FastAPI/Pydantic, SQLAlchemy/Alembic, PostgreSQL, Mosquitto MQTT, and Docker Compose. Redis is included for a later worker/cache phase but is not yet used by the app. No cloud dispatch provider, SMS provider, map service, trained ML model, or LLM integration is configured.

This prototype has **no** authentication or consent UI, native mobile BLE/sensor support, real sensor adapters, calibrated thresholds, validated crash model, maintenance copilot, firmware build pipeline, or responder integration. Do not connect it to a road-going vehicle or rely on it for safety decisions.

The prototype implements no ignition interlock or other vehicle actuation. AI does not decide health, ride readiness, or dispatch. Critical component faults override VHI averages, and essential unknown data remains unverified.

## Repository map

```text
app/                    Next.js PWA and demo portals
services/api/            FastAPI, SQLAlchemy models, migrations, API tests
services/ingest/         Local MQTT-to-API bridge
services/ml/             Transparent rules/physics baselines
packages/contracts/      Signal schema and cross-language golden vectors
packages/engine-py/       Pure Python health/readiness engine
packages/engine-ts/      Pure TypeScript health/readiness engine
vehicle-profiles/        Demo profile, schema, validator
sim/                     Seeded scenario CLI
firmware/gateway/        ESP-IDF receive-only sketch
infra/                   Local broker configuration
```
