import unittest
import json
from pathlib import Path

from readiness import ComponentResult, evaluate_health, evaluate_readiness


def component(state, critical=False, essential=False, score=50, coverage=1, confidence=1, weight=1):
    return ComponentResult(
        id="test",
        state=state,
        score=score,
        coverage=coverage,
        confidence=confidence,
        safety_critical=critical,
        essential_for_ride=essential,
        weight=weight,
    )


class ReadinessTests(unittest.TestCase):
    def test_critical_safety_override(self):
        readiness, _ = evaluate_readiness([component("WATCH"), component("CRITICAL", critical=True)])
        self.assertEqual(readiness, "DO_NOT_RIDE_PENDING_INSPECTION")

    def test_unverified_essential_override(self):
        readiness, _ = evaluate_readiness([component("UNVERIFIED", essential=True)])
        self.assertEqual(readiness, "INSPECT_BEFORE_RIDING")

    def test_missing_never_improves_readiness(self):
        healthy = evaluate_readiness([component("OK")])[0]
        missing = evaluate_readiness([component("UNVERIFIED", essential=True)])[0]
        self.assertNotEqual(healthy, "MONITOR")
        self.assertEqual(missing, "INSPECT_BEFORE_RIDING")

    def test_ready_only_when_healthy(self):
        readiness, _ = evaluate_readiness([component("OK")])
        self.assertEqual(readiness, "READY")

    def test_empty_checklist_is_not_ready(self):
        readiness, _ = evaluate_readiness([])
        self.assertEqual(readiness, "INSPECT_BEFORE_RIDING")
        self.assertEqual(evaluate_health([])["vhi"], None)

    def test_incomplete_essential_coverage_requires_inspection(self):
        readiness, _ = evaluate_readiness([component("OK", essential=True, coverage=0.5)])
        self.assertEqual(readiness, "INSPECT_BEFORE_RIDING")

    def test_vhi_ignores_unmeasured_score_but_displays_coverage(self):
        result = evaluate_health([
            component("OK", score=80, coverage=1),
            component("UNVERIFIED", essential=True, score=0, coverage=0),
        ])
        self.assertEqual(result["vhi"], 80)
        self.assertEqual(result["coverage"], 0.5)
        self.assertEqual(result["readiness"], "INSPECT_BEFORE_RIDING")

    def test_vhi_bounds_are_validated(self):
        with self.assertRaises(ValueError):
            evaluate_health([component("OK", score=101)])

    def test_golden_vectors_match(self):
        vectors_path = Path(__file__).parents[1] / "contracts" / "golden-readiness-vectors.json"
        vectors = json.loads(vectors_path.read_text(encoding="utf-8"))
        for vector in vectors:
            components = [
                component(
                    item["state"],
                    critical=item["safetyCritical"],
                    essential=item["essentialForRide"],
                )
                for item in vector["components"]
            ]
            self.assertEqual(evaluate_readiness(components)[0], vector["readiness"], vector["name"])

    def test_shared_golden_health_vectors_match(self):
        vectors_path = Path(__file__).parents[1] / "contracts" / "golden-health-vectors.json"
        vectors = json.loads(vectors_path.read_text(encoding="utf-8"))
        for vector in vectors:
            components = [
                ComponentResult(
                    id=item["id"],
                    state=item["state"],
                    score=item["score"],
                    coverage=item["coverage"],
                    confidence=item["confidence"],
                    safety_critical=item["safetyCritical"],
                    essential_for_ride=item["essentialForRide"],
                    weight=item["weight"],
                    reasons=tuple(item["reasons"]),
                )
                for item in vector["components"]
            ]
            self.assertEqual(evaluate_health(components), vector["expected"], vector["name"])


if __name__ == "__main__":
    unittest.main()
