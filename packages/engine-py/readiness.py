"""Pure safety-engine primitives. No I/O."""

from dataclasses import dataclass
from math import isfinite
from typing import Iterable, Literal

ComponentState = Literal["OK", "WATCH", "DEGRADED", "CRITICAL", "UNVERIFIED"]
RideReadiness = Literal["READY", "MONITOR", "SERVICE_SOON", "INSPECT_BEFORE_RIDING", "DO_NOT_RIDE_PENDING_INSPECTION"]


@dataclass(frozen=True)
class ComponentResult:
    id: str
    state: ComponentState
    score: float
    coverage: float
    confidence: float
    safety_critical: bool
    essential_for_ride: bool
    reasons: tuple[str, ...] = ()
    weight: float = 1.0


def evaluate_readiness(components: Iterable[ComponentResult]) -> tuple[RideReadiness, tuple[str, ...]]:
    items = tuple(components)
    if not items:
        return "INSPECT_BEFORE_RIDING", ("No ride checks are available",)
    if any(item.safety_critical and item.state == "CRITICAL" for item in items):
        return "DO_NOT_RIDE_PENDING_INSPECTION", ("A safety-critical component is CRITICAL",)
    if any(item.essential_for_ride and (item.state == "UNVERIFIED" or item.coverage < 1) for item in items):
        return "INSPECT_BEFORE_RIDING", ("An essential ride check is UNVERIFIED or incomplete",)
    if (any(item.safety_critical and item.state == "DEGRADED" for item in items)
            or any(not item.safety_critical and item.state == "CRITICAL" for item in items)):
        return "SERVICE_SOON", ("A degraded or critical component requires service",)
    if any(item.state == "WATCH" for item in items):
        return "MONITOR", ("A component is in WATCH state",)
    return "READY", ("No actionable component state detected",)


def evaluate_health(components: Iterable[ComponentResult]) -> dict[str, object]:
    """Return transparent weighted VHI, data coverage, confidence, and separate readiness."""
    items = tuple(components)
    if any(not isfinite(item.weight) or item.weight <= 0 for item in items):
        raise ValueError("component weight must be positive")
    if any(not isfinite(item.score) or not 0 <= item.score <= 100 for item in items):
        raise ValueError("component score must be within 0..100")
    if any(
        not isfinite(item.coverage)
        or not 0 <= item.coverage <= 1
        or not isfinite(item.confidence)
        or not 0 <= item.confidence <= 1
        for item in items
    ):
        raise ValueError("coverage and confidence must be within 0..1")

    weight_total = sum(item.weight for item in items)
    measured = [item for item in items if item.state != "UNVERIFIED" and item.coverage > 0]
    measured_weight = sum(item.weight for item in measured)
    vhi = (
        sum(item.weight * item.score for item in measured) / measured_weight
        if measured_weight
        else None
    )
    coverage = (
        sum(item.weight * item.coverage for item in items) / weight_total
        if weight_total
        else 0.0
    )
    confidence = (
        sum(item.weight * item.confidence for item in measured) / measured_weight
        if measured_weight
        else 0.0
    )
    readiness, reasons = evaluate_readiness(items)
    return {
        "vhi": round(vhi, 2) if vhi is not None else None,
        "coverage": round(coverage, 3),
        "confidence": round(confidence, 3),
        "readiness": readiness,
        "reasons": list(reasons),
        "component_count": len(items),
        "measured_component_count": len(measured),
    }
