import unittest

from baselines import compensate_gauge_pressure, pressure_trend


class BaselineTests(unittest.TestCase):
    def test_pressure_compensation_normalizes_temperature(self):
        self.assertAlmostEqual(compensate_gauge_pressure(200, 20), 200)
        self.assertLess(compensate_gauge_pressure(200, 40), 200)

    def test_pressure_estimate_reports_uncertainty(self):
        estimate = pressure_trend([200, 198, 202], warn_below_kpa=180, sensor_error_kpa=2)
        self.assertLessEqual(estimate.lower, estimate.value)
        self.assertGreaterEqual(estimate.upper, estimate.value)
        self.assertLess(estimate.confidence, 1)
        self.assertTrue(estimate.simulated)
        self.assertEqual(estimate.status, "WITHIN_PROFILE_LIMIT")

    def test_limit_within_uncertainty_is_not_reported_as_healthy(self):
        estimate = pressure_trend([180, 184], warn_below_kpa=183, sensor_error_kpa=2)
        self.assertEqual(estimate.status, "UNCERTAIN_NEAR_PROFILE_LIMIT")

    def test_pressure_requires_profile_limit(self):
        with self.assertRaises(ValueError):
            pressure_trend([200], warn_below_kpa=0, sensor_error_kpa=1)


if __name__ == "__main__":
    unittest.main()
