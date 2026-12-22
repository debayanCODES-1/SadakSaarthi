"""Local-first telemetry and demo API. No vehicle-control endpoints exist."""

from __future__ import annotations

import os
from datetime import datetime, timezone
from typing import Any, Literal
from uuid import UUID

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, ConfigDict, Field, field_validator
from sqlalchemy import DateTime, Integer, JSON, String, UniqueConstraint, create_engine, select, text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker

from readiness import ComponentResult, evaluate_health


DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:////tmp/rakshadrive.db")
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {},
)
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


class SignalRecord(Base):
    __tablename__ = "signal_readings"
    __table_args__ = (
        UniqueConstraint("gateway_id", "boot_id", "seq", name="uq_signal_sequence"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    vehicle_id: Mapped[str] = mapped_column(String(36), index=True)
    gateway_id: Mapped[str] = mapped_column(String(128))
    boot_id: Mapped[int] = mapped_column(Integer)
    seq: Mapped[int] = mapped_column(Integer)
    ts_utc: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    signal: Mapped[str] = mapped_column(String(160), index=True)
    value: Mapped[Any] = mapped_column(JSON)
    unit: Mapped[str] = mapped_column(String(32))
    source: Mapped[str] = mapped_column(String(32))
    quality: Mapped[str] = mapped_column(String(16))
    payload: Mapped[dict[str, Any]] = mapped_column(JSON)


class EventRecord(Base):
    __tablename__ = "simulated_events"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    event_type: Mapped[str] = mapped_column(String(32))
    severity: Mapped[str] = mapped_column(String(16))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    status: Mapped[str] = mapped_column(String(32))


class SignalEnvelope(BaseModel):
    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    schema_version: Literal[1] = Field(alias="schema")
    vehicle_id: UUID
    gateway_id: str = Field(min_length=1, max_length=128)
    boot_id: int = Field(ge=0)
    seq: int = Field(ge=0)
    ts_utc: datetime
    ts_mono_ms: int = Field(ge=0)
    signal: str = Field(pattern=r"^[a-z][a-z0-9]*(\.[a-z][a-z0-9_]*)+$")
    value: Any
    unit: str = Field(min_length=1, max_length=32)
    source: Literal["can", "obd", "ble_tpms", "ble_node", "phone", "manual", "bms", "vcan", "mqtt"]
    quality: Literal["good", "degraded", "stale", "invalid"]
    sensor_id: str = Field(min_length=1, max_length=128)
    calib_version: int = Field(ge=0)

    @field_validator("ts_utc")
    @classmethod
    def require_timezone(cls, value: datetime) -> datetime:
        if value.tzinfo is None:
            raise ValueError("ts_utc must include a timezone")
        return value.astimezone(timezone.utc)


class SignalBatch(BaseModel):
    model_config = ConfigDict(extra="forbid")

    readings: list[SignalEnvelope] = Field(min_length=1, max_length=500)


class ComponentInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    state: Literal["OK", "WATCH", "DEGRADED", "CRITICAL", "UNVERIFIED"]
    score: float = Field(ge=0, le=100)
    coverage: float = Field(ge=0, le=1)
    confidence: float = Field(ge=0, le=1)
    safety_critical: bool
    essential_for_ride: bool
    weight: float = Field(default=1, gt=0)
    reasons: list[str] = Field(default_factory=list)


class ReadinessRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    components: list[ComponentInput]
    simulated: bool = True


class ScenarioRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    scenario: Literal[
        "healthy",
        "slow_tyre_leak",
        "worn_front_pad",
        "critical_rear_pad",
        "weak_battery",
        "sensor_dropout",
        "stale_gateway",
        "phone_drop_false_positive",
        "speed_bump_false_positive",
    ]
    seed: int = Field(default=1, ge=0, le=2**31 - 1)


class EventRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    event_type: Literal["CRASH_CANDIDATE", "CRASH_CONFIRMED", "FAULT_REPORTED"]
    severity: Literal["MINOR", "MODERATE", "SEVERE", "UNKNOWN"] = "UNKNOWN"


app = FastAPI(title="RakshaDrive API", version="0.2.0")


@app.get("/health")
def health() -> dict[str, Any]:
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except SQLAlchemyError as error:
        raise HTTPException(status_code=503, detail="Database unavailable") from error
    return {
        "service": "rakshadrive-api",
        "status": "operational",
        "simulated": True,
        "read_only": True,
        "database": engine.dialect.name,
    }


@app.post("/v1/signals")
def ingest_signals(batch: SignalBatch) -> dict[str, Any]:
    accepted = 0
    duplicates = 0
    seen_batch_keys: set[tuple[str, int, int]] = set()
    with SessionLocal() as db:
        for reading in batch.readings:
            if reading.source != "vcan":
                raise HTTPException(
                    status_code=403,
                    detail="Real-device ingestion is disabled in this unauthenticated demo; only vcan simulator data is accepted.",
                )
            item = reading.model_dump(mode="json", by_alias=True)
            dedupe_key = (item["gateway_id"], item["boot_id"], item["seq"])
            if dedupe_key in seen_batch_keys:
                duplicates += 1
                continue
            seen_batch_keys.add(dedupe_key)
            existing = db.scalar(
                select(SignalRecord.id).where(
                    SignalRecord.gateway_id == item["gateway_id"],
                    SignalRecord.boot_id == item["boot_id"],
                    SignalRecord.seq == item["seq"],
                )
            )
            if existing is not None:
                duplicates += 1
                continue
            db.add(
                SignalRecord(
                    vehicle_id=str(item["vehicle_id"]),
                    gateway_id=item["gateway_id"],
                    boot_id=item["boot_id"],
                    seq=item["seq"],
                    ts_utc=reading.ts_utc,
                    signal=item["signal"],
                    value=item["value"],
                    unit=item["unit"],
                    source=item["source"],
                    quality=item["quality"],
                    payload=item,
                )
            )
            accepted += 1
        db.commit()
    return {"accepted": accepted, "duplicates": duplicates, "simulated": True}


@app.post("/v1/events", status_code=202)
def create_event(request: EventRequest) -> dict[str, Any]:
    import secrets

    event_id = f"evt_{secrets.token_urlsafe(12)}"
    initial_state = "VERIFY_LOCALLY" if request.event_type == "CRASH_CANDIDATE" else "SIMULATION_ONLY"
    with SessionLocal() as db:
        db.add(
            EventRecord(
                id=event_id,
                event_type=request.event_type,
                severity=request.severity,
                created_at=datetime.now(timezone.utc),
                status=initial_state,
            )
        )
        db.commit()
    return {
        "event_id": event_id,
        "accepted": True,
        "state": initial_state,
        "simulated": True,
        "external_dispatch": False,
    }


@app.get("/v1/events")
def list_events(limit: int = Query(default=50, ge=1, le=200)) -> dict[str, Any]:
    with SessionLocal() as db:
        records = db.scalars(
            select(EventRecord).order_by(EventRecord.created_at.desc()).limit(limit)
        ).all()
    return {
        "events": [
            {
                "event_id": record.id,
                "event_type": record.event_type,
                "severity": record.severity,
                "created_at": record.created_at.isoformat(),
                "state": record.status,
                "simulated": True,
            }
            for record in records
        ],
        "simulated": True,
    }


@app.get("/v1/signals")
def get_signals(
    vehicle_id: UUID,
    limit: int = Query(default=100, ge=1, le=500),
) -> dict[str, Any]:
    with SessionLocal() as db:
        records = db.scalars(
            select(SignalRecord)
            .where(SignalRecord.vehicle_id == str(vehicle_id))
            .order_by(SignalRecord.ts_utc.desc())
            .limit(limit)
        ).all()
    return {"readings": [record.payload for record in records], "simulated": True}


@app.post("/v1/readiness")
def readiness(request: ReadinessRequest) -> dict[str, Any]:
    if not request.simulated:
        raise HTTPException(
            status_code=403,
            detail="Non-simulated readiness is disabled until consent and identity controls are implemented.",
        )
    components = [
        ComponentResult(
            id=item.id,
            state=item.state,
            score=item.score,
            coverage=item.coverage,
            confidence=item.confidence,
            safety_critical=item.safety_critical,
            essential_for_ride=item.essential_for_ride,
            reasons=tuple(item.reasons),
            weight=item.weight,
        )
        for item in request.components
    ]
    result = evaluate_health(components)
    return {**result, "simulated": True}


@app.post("/v1/simulator/scenarios")
def run_scenario(request: ScenarioRequest) -> dict[str, Any]:
    """Return deterministic, explicitly simulated signal envelopes."""
    now = datetime.now(timezone.utc)
    templates: dict[str, list[tuple[str, float, str, str]]] = {
        "healthy": [("tyre.front.pressure_kpa", 220, "kPa", "good"), ("brake.front.pad_thickness_mm", 4.0, "mm", "good")],
        "slow_tyre_leak": [("tyre.front.pressure_kpa", 170, "kPa", "degraded"), ("brake.front.pad_thickness_mm", 4.0, "mm", "good")],
        "worn_front_pad": [("tyre.front.pressure_kpa", 220, "kPa", "good"), ("brake.front.pad_thickness_mm", 1.4, "mm", "degraded")],
        "critical_rear_pad": [("brake.rear.pad_thickness_mm", 0.6, "mm", "good")],
        "weak_battery": [("battery12v.voltage_v", 10.4, "V", "degraded")],
        "sensor_dropout": [("tyre.front.pressure_kpa", None, "kPa", "invalid")],
        "stale_gateway": [("vehicle.speed_kph", 0, "km/h", "stale")],
        "phone_drop_false_positive": [("imu.accel_xyz", [3.1, 0.2, 8.7], "m/s2", "degraded")],
        "speed_bump_false_positive": [("imu.accel_xyz", [2.4, -0.5, 10.2], "m/s2", "degraded")],
    }
    readings: list[dict[str, Any]] = []
    for seq, (signal, value, unit, quality) in enumerate(templates[request.scenario]):
        readings.append(
            {
                "schema": 1,
                "vehicle_id": "00000000-0000-4000-8000-000000000001",
                "gateway_id": "sim-gateway-01",
                "boot_id": request.seed,
                "seq": seq,
                "ts_utc": now.isoformat(),
                "ts_mono_ms": seq * 100,
                "signal": signal,
                "value": value,
                "unit": unit,
                "source": "vcan",
                "quality": quality,
                "sensor_id": f"sim-{signal}",
                "calib_version": 0,
            }
        )
    return {"scenario": request.scenario, "seed": request.seed, "simulated": True, "read_only": True, "readings": readings}


@app.get("/v1/profiles/{profile_id}")
def get_profile(profile_id: str) -> dict[str, Any]:
    if profile_id != "sim-ice-125-v1":
        raise HTTPException(status_code=404, detail="Vehicle profile not found")
    profile_path = "/srv/vehicle-profiles/sim-ice-125-v1.yaml"
    if not os.path.exists(profile_path):
        profile_path = os.path.join(os.path.dirname(__file__), "../../vehicle-profiles/sim-ice-125-v1.yaml")
    import yaml

    with open(profile_path, encoding="utf-8") as profile_file:
        return yaml.safe_load(profile_file)
