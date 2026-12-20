import unittest
import json
from uuid import uuid4
from pathlib import Path

from fastapi.testclient import TestClient
from jsonschema import Draft202012Validator

from main import Base, app, engine


class ApiTests(unittest.TestCase):
    def setUp(self):
        Base.metadata.create_all(engine)
        self.client = TestClient(app)

    def test_health_declares_simulated_and_read_only(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["simulated"])
        self.assertTrue(response.json()["read_only"])

    def test_unverified_essential_measurement_requires_inspection(self):
        response = self.client.post(
            "/v1/readiness",
            json={
                "components": [{
                    "id": "front-brake",
                    "state": "UNVERIFIED",
                    "score": 0,
                    "coverage": 0,
                    "confidence": 0,
                    "safety_critical": True,
                    "essential_for_ride": True,
                }]
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["readiness"], "INSPECT_BEFORE_RIDING")
        self.assertIsNone(response.json()["vhi"])

    def test_empty_checklist_does_not_report_ready(self):
        response = self.client.post("/v1/readiness", json={"components": []})
        self.assertEqual(response.json()["readiness"], "INSPECT_BEFORE_RIDING")
        self.assertIsNone(response.json()["vhi"])

    def test_non_simulated_readiness_is_disabled(self):
        response = self.client.post("/v1/readiness", json={"components": [], "simulated": False})
        self.assertEqual(response.status_code, 403)

    def test_event_is_simulation_only_without_external_dispatch(self):
        response = self.client.post(
            "/v1/events",
            json={"event_type": "CRASH_CONFIRMED", "severity": "SEVERE"},
        )
        self.assertEqual(response.status_code, 202)
        self.assertTrue(response.json()["simulated"])
        self.assertFalse(response.json()["external_dispatch"])

    def test_signal_ingestion_is_idempotent(self):
        vehicle_id = str(uuid4())
        reading = {
            "schema": 1,
            "vehicle_id": vehicle_id,
            "gateway_id": f"test-{uuid4()}",
            "boot_id": 1,
            "seq": 0,
            "ts_utc": "2026-12-20T14:00:00Z",
            "ts_mono_ms": 100,
            "signal": "tyre.front.pressure_kpa",
            "value": 212.5,
            "unit": "kPa",
            "source": "vcan",
            "quality": "good",
            "sensor_id": "test-sensor",
            "calib_version": 1,
        }
        response = self.client.post("/v1/signals", json={"readings": [reading, reading]})
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json(), {"accepted": 1, "duplicates": 1, "simulated": True})

    def test_invalid_signal_is_rejected(self):
        response = self.client.post("/v1/signals", json={"readings": [{"signal": "bad signal"}]})
        self.assertEqual(response.status_code, 422)

    def test_simulator_output_matches_shared_signal_schema(self):
        response = self.client.post(
            "/v1/simulator/scenarios",
            json={"scenario": "sensor_dropout", "seed": 1},
        )
        self.assertEqual(response.status_code, 200)
        schema_path = Path(__file__).parents[2] / "packages" / "contracts" / "signal-envelope.schema.json"
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        validator = Draft202012Validator(schema, format_checker=Draft202012Validator.FORMAT_CHECKER)
        for reading in response.json()["readings"]:
            validator.validate(reading)

    def test_real_device_sources_are_disabled_without_consent_and_identity(self):
        response = self.client.post("/v1/signals", json={"readings": [{
            "schema": 1,
            "vehicle_id": str(uuid4()),
            "gateway_id": f"test-{uuid4()}",
            "boot_id": 1,
            "seq": 0,
            "ts_utc": "2026-12-20T14:00:00Z",
            "ts_mono_ms": 100,
            "signal": "vehicle.speed_kph",
            "value": 0,
            "unit": "km/h",
            "source": "can",
            "quality": "good",
            "sensor_id": "test-sensor",
            "calib_version": 1,
        }]})
        self.assertEqual(response.status_code, 403)

    def test_missing_essential_data_and_critical_fault_keep_critical_override(self):
        response = self.client.post("/v1/readiness", json={"components": [
            {"id":"front-brake","state":"CRITICAL","score":0,"coverage":1,"confidence":0.9,"safety_critical":True,"essential_for_ride":True},
            {"id":"rear-brake","state":"UNVERIFIED","score":0,"coverage":0,"confidence":0,"safety_critical":True,"essential_for_ride":True}
        ]})
        self.assertEqual(response.json()["readiness"], "DO_NOT_RIDE_PENDING_INSPECTION")


if __name__ == "__main__":
    unittest.main()
