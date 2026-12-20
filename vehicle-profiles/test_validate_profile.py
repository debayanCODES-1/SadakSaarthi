import tempfile
import unittest
from pathlib import Path

from validate_profile import validate


class ProfileValidationTests(unittest.TestCase):
    def test_demo_profile_may_mark_thresholds_as_placeholders(self):
        path = Path(__file__).with_name("sim-ice-125-v1.yaml")
        self.assertEqual(validate(path), [])

    def test_unresolved_threshold_is_rejected_outside_demo(self):
        source = Path(__file__).with_name("sim-ice-125-v1.yaml").read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as directory:
            profile_path = Path(directory) / "production.yaml"
            profile_path.write_text(source.replace("demo: true", "demo: false", 1), encoding="utf-8")
            errors = validate(profile_path)
        self.assertTrue(any("unresolved" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
