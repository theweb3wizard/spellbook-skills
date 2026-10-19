import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class ReleaseValidatorTests(unittest.TestCase):
    def test_repository_validator_passes(self):
        proc = subprocess.run([sys.executable, str(ROOT / "scripts/validate_repo.py")], capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr + proc.stdout)
        self.assertIn("PASSED", proc.stdout)


if __name__ == "__main__":
    unittest.main()
