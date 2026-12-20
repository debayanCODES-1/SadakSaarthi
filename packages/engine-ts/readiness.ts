export type ComponentState = "OK" | "WATCH" | "DEGRADED" | "CRITICAL" | "UNVERIFIED";
export type RideReadiness = "READY" | "MONITOR" | "SERVICE_SOON" | "INSPECT_BEFORE_RIDING" | "DO_NOT_RIDE_PENDING_INSPECTION";

export interface ComponentResult {
  id: string;
  state: ComponentState;
  score: number;
  coverage: number;
  confidence: number;
  safetyCritical: boolean;
  essentialForRide: boolean;
  reasons: string[];
  weight?: number;
}

export function evaluateReadiness(components: ComponentResult[]): { readiness: RideReadiness; reasons: string[] } {
  if (components.length === 0) {
    return { readiness: "INSPECT_BEFORE_RIDING", reasons: ["No ride checks are available"] };
  }
  if (components.some((item) => item.safetyCritical && item.state === "CRITICAL")) {
    return { readiness: "DO_NOT_RIDE_PENDING_INSPECTION", reasons: ["A safety-critical component is CRITICAL"] };
  }
  if (components.some((item) => item.essentialForRide && (item.state === "UNVERIFIED" || item.coverage < 1))) {
    return { readiness: "INSPECT_BEFORE_RIDING", reasons: ["An essential ride check is UNVERIFIED or incomplete"] };
  }
  if (components.some((item) => item.safetyCritical && item.state === "DEGRADED") ||
      components.some((item) => !item.safetyCritical && item.state === "CRITICAL")) {
    return { readiness: "SERVICE_SOON", reasons: ["A degraded or critical component requires service"] };
  }
  if (components.some((item) => item.state === "WATCH")) {
    return { readiness: "MONITOR", reasons: ["A component is in WATCH state"] };
  }
  return { readiness: "READY", reasons: ["No actionable component state detected"] };
}

export function evaluateHealth(components: ComponentResult[]) {
  for (const item of components) {
    const weight = item.weight ?? 1;
    if (weight <= 0 || !Number.isFinite(weight)) throw new RangeError("component weight must be positive");
    if (!Number.isFinite(item.score) || item.score < 0 || item.score > 100) throw new RangeError("score must be within 0..100");
    if (!Number.isFinite(item.coverage) || item.coverage < 0 || item.coverage > 1 ||
        !Number.isFinite(item.confidence) || item.confidence < 0 || item.confidence > 1) {
      throw new RangeError("coverage and confidence must be within 0..1");
    }
  }
  const totalWeight = components.reduce((sum, item) => sum + (item.weight ?? 1), 0);
  const measured = components.filter((item) => item.state !== "UNVERIFIED" && item.coverage > 0);
  const measuredWeight = measured.reduce((sum, item) => sum + (item.weight ?? 1), 0);
  const vhi = measuredWeight
    ? measured.reduce((sum, item) => sum + (item.weight ?? 1) * item.score, 0) / measuredWeight
    : null;
  const coverage = totalWeight
    ? components.reduce((sum, item) => sum + (item.weight ?? 1) * item.coverage, 0) / totalWeight
    : 0;
  const confidence = measuredWeight
    ? measured.reduce((sum, item) => sum + (item.weight ?? 1) * item.confidence, 0) / measuredWeight
    : 0;
  return {
    vhi: vhi === null ? null : Number(vhi.toFixed(2)),
    coverage: Number(coverage.toFixed(3)),
    confidence: Number(confidence.toFixed(3)),
    ...evaluateReadiness(components),
    component_count: components.length,
    measured_component_count: measured.length,
  };
}
