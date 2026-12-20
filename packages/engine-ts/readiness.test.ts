import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { evaluateHealth, evaluateReadiness, type ComponentResult } from "./readiness";

const healthy: ComponentResult = {
  id: "brake-front",
  state: "OK",
  score: 90,
  coverage: 1,
  confidence: 0.9,
  safetyCritical: true,
  essentialForRide: true,
  reasons: [],
};

test("critical component overrides watch", () => {
  const result = evaluateReadiness([
    healthy,
    { ...healthy, id: "brake-rear", state: "CRITICAL" },
  ]);
  assert.equal(result.readiness, "DO_NOT_RIDE_PENDING_INSPECTION");
});

test("missing essential measurement is not healthy", () => {
  const result = evaluateReadiness([{ ...healthy, state: "UNVERIFIED", coverage: 0 }]);
  assert.equal(result.readiness, "INSPECT_BEFORE_RIDING");
});

test("empty checklist is unverified rather than ready", () => {
  const result = evaluateHealth([]);
  assert.equal(result.readiness, "INSPECT_BEFORE_RIDING");
  assert.equal(result.vhi, null);
  assert.equal(result.coverage, 0);
});

test("incomplete coverage cannot improve readiness", () => {
  const complete = evaluateReadiness([healthy]).readiness;
  const incomplete = evaluateReadiness([{ ...healthy, coverage: 0.8 }]).readiness;
  assert.equal(complete, "READY");
  assert.equal(incomplete, "INSPECT_BEFORE_RIDING");
});

test("VHI excludes unmeasured score and reports its coverage separately", () => {
  const result = evaluateHealth([
    healthy,
    { ...healthy, id: "tyre-front", state: "UNVERIFIED", score: 0, coverage: 0 },
  ]);
  assert.equal(result.vhi, 90);
  assert.equal(result.coverage, 0.5);
  assert.equal(result.readiness, "INSPECT_BEFORE_RIDING");
});

test("golden readiness vectors have matching outputs", () => {
  const vectors = JSON.parse(readFileSync("packages/contracts/golden-readiness-vectors.json", "utf8")) as Array<{
    name: string;
    components: Array<{ state: ComponentResult["state"]; safetyCritical: boolean; essentialForRide: boolean }>;
    readiness: string;
  }>;
  for (const vector of vectors) {
    const components = vector.components.map((item, index) => ({
      ...healthy,
      ...item,
      id: `${vector.name}-${index}`,
    }));
    assert.equal(evaluateReadiness(components).readiness, vector.readiness, vector.name);
  }
});

test("shared golden VHI and readiness vectors have matching outputs", () => {
  const vectors = JSON.parse(readFileSync("packages/contracts/golden-health-vectors.json", "utf8")) as Array<{
    name: string;
    components: ComponentResult[];
    expected: ReturnType<typeof evaluateHealth>;
  }>;
  for (const vector of vectors) {
    assert.deepEqual(evaluateHealth(vector.components), vector.expected, vector.name);
  }
});

test("invalid score ranges are rejected", () => {
  assert.throws(() => evaluateHealth([{ ...healthy, score: 101 }]), RangeError);
});
