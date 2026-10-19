import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "skills/slither-finding-verifier/scripts/slither_json_to_triage.py"
spec = importlib.util.spec_from_file_location("slither_triage", MODULE_PATH)
slither_triage = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = slither_triage
spec.loader.exec_module(slither_triage)


class SlitherTriageTests(unittest.TestCase):
    def setUp(self):
        self.fixture_path = ROOT / "skills/slither-finding-verifier/examples/sample-slither.json"
        self.fixture = json.loads(self.fixture_path.read_text())

    def test_parses_standard_detectors_layout(self):
        findings = slither_triage.parse_findings(self.fixture)
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0]["check"], "example-detector-fixture")
        self.assertEqual(findings[0]["status"], "UNVERIFIED")
        self.assertIn("src/Example.sol:12,13,14", findings[0]["locations"][0])

    def test_empty_findings_does_not_claim_security(self):
        payload = {"success": True, "results": {"detectors": []}}
        report = slither_triage.markdown_report(slither_triage.parse_findings(payload), "empty.json")
        self.assertIn("not proof that the code is secure", report.lower())

    def test_failed_analysis_is_rejected(self):
        with self.assertRaises(ValueError):
            slither_triage.parse_findings({"success": False, "error": "compilation failed", "results": {}})

    def test_untrusted_description_cannot_break_out_of_markdown_code_fence(self):
        payload = {"success": True, "results": {"detectors": [{
            "check": "bad`\n## forged heading",
            "description": "untrusted ```\n[click](https://example.invalid)\n``` text",
            "elements": [],
        }]}}
        report = slither_triage.markdown_report(slither_triage.parse_findings(payload), "sample.json")
        self.assertIn("````text", report)
        self.assertIn("[click](https://example.invalid)", report)  # inert inside the longer code fence
        self.assertIn("\\# forged heading", report)

    def test_unrecognized_schema_does_not_masquerade_as_zero_findings(self):
        with self.assertRaisesRegex(ValueError, "refusing to infer zero findings"):
            slither_triage.parse_findings({"success": True, "results": {}})

    def test_malformed_detector_is_not_silently_dropped(self):
        findings = slither_triage.parse_findings({"success": True, "results": {"detectors": ["bad-entry"]}})
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0]["status"], "UNVERIFIED")
        self.assertEqual(findings[0]["check"], "Malformed finding object")

    def test_json_cli_output(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            output_path = Path(temp_dir) / "triage.json"
            proc = subprocess.run(
                [sys.executable, str(MODULE_PATH), str(self.fixture_path), "--format", "json", "--output", str(output_path)],
                text=True, capture_output=True, check=False,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            result = json.loads(output_path.read_text())
            self.assertEqual(result["verificationStatus"], "UNVERIFIED")
            self.assertEqual(result["importedFindings"], 1)


if __name__ == "__main__":
    unittest.main()
