"""Small interpretable baselines; model outputs are advisory and uncertain."""

from dataclasses import dataclass
from math import sqrt


@dataclass(frozen=True)
class Estimate:
    value: float
    lower: float
    upper: float
    confidence: float
    status: str
    simulated: bool


def compensate_gauge_pressure(pressure_kpa: float, temperature_c: float, reference_c: float = 20) -> float:
    """Ideal-gas temperature compensation with absolute pressure conversion."""
    if pressure_kpa < 0 or temperature_c <= -273.15 or reference_c <= -273.15:
        raise ValueError("pressure and temperatures are outside physical bounds")
    absolute = pressure_kpa + 101.325
    compensated_absolute = absolute * (reference_c + 273.15) / (temperature_c + 273.15)
    return compensated_absolute - 101.325


def pressure_trend(
    samples_kpa: list[float],
    *,
    warn_below_kpa: float,
    sensor_error_kpa: float,
    simulated: bool = True,
) -> Estimate:
    """Return a transparent low-pressure trend and interval; threshold is profile-supplied."""
    if not samples_kpa or warn_below_kpa <= 0 or sensor_error_kpa < 0:
        raise ValueError("samples and profile-supplied limits are required")
    if any(value < 0 for value in samples_kpa):
        raise ValueError("pressure cannot be negative")
    mean = sum(samples_kpa) / len(samples_kpa)
    spread = sqrt(sum((value - mean) ** 2 for value in samples_kpa) / len(samples_kpa))
    interval = sensor_error_kpa + spread
    confidence = min(0.99, len(samples_kpa) / (len(samples_kpa) + 10))
    status = (
        "BELOW_PROFILE_LIMIT"
        if mean + interval < warn_below_kpa
        else "UNCERTAIN_NEAR_PROFILE_LIMIT"
        if mean - interval < warn_below_kpa
        else "WITHIN_PROFILE_LIMIT"
    )
    return Estimate(
        value=mean,
        lower=max(0, mean - interval),
        upper=mean + interval,
        confidence=confidence,
        status=status,
        simulated=simulated,
    )
