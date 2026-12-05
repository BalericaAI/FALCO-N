import unittest
from pathlib import Path
import sys
import tempfile
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from gate01_checker import check, ROOT, REQUIRED

class Gate01Tests(unittest.TestCase):
    def test_repository(self):
        self.assertEqual(check(ROOT), [])
    def test_missing_files_fail(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(check(Path(d)), REQUIRED)
    def test_response_disabled(self):
        self.assertIn("enabled: false", (ROOT / "deploy/helm/falcon-foundation/values.yaml").read_text())

if __name__ == "__main__":
    unittest.main()
