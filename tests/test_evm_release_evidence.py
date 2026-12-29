from copy import deepcopy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SKILL = Path(__file__).resolve().parents[1] / "skills/evm-release-evidence"
SCRIPT = SKILL / "scripts/check_release.py"
SPEC = importlib.util.spec_from_file_location("release_checker", SCRIPT)
checker = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(checker)


def example(name):
    return json.loads((SKILL / "examples" / name).read_text())


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        self.manifest = example("reviewed-manifest.json")
        self.evidence = example("observed-match.json")

    def evaluate(self, manifest=None, evidence=None):
        return checker.assess(self.manifest if manifest is None else manifest,
                              self.evidence if evidence is None else evidence)

    def assertInvalid(self, mutate_manifest=None, mutate_evidence=None, *, rebind=False):
        if mutate_manifest:
            mutate_manifest(self.manifest)
        if rebind:
            self.evidence["manifestSha256"] = checker.manifest_digest(self.manifest)
        if mutate_evidence:
            mutate_evidence(self.evidence)
        with self.assertRaises(checker.InvalidInput):
            self.evaluate()

    def test_full_match(self):
        result = self.evaluate()
        self.assertEqual(result["status"], "consistent")
        self.assertEqual(result["counts"], {"pass": 5, "fail": 0, "unverified": 0})
        self.assertIn("no independent RPC", result["scope"])

    def test_owner_drift_blocks(self):
        result = self.evaluate(evidence=example("observed-owner-drift.json"))
        self.assertEqual(result["status"], "blocked")
        self.assertEqual(result["counts"]["fail"], 1)
        self.assertEqual([r["id"] for r in result["checks"] if r["state"] == "fail"], ["vault-owner"])

    def test_missing_slot_is_unverified(self):
        result = self.evaluate(evidence=example("observed-partial.json"))
        self.assertEqual(result["status"], "blocked")
        self.assertEqual(result["counts"]["unverified"], 1)

    def test_all_missing_never_looks_green(self):
        self.evidence["observations"] = []
        self.assertEqual(self.evaluate()["counts"], {"pass": 0, "fail": 0, "unverified": 5})

    def test_unavailable_requires_no_value_and_blocks(self):
        row = self.evidence["observations"][0]
        row.pop("value")
        row["state"] = "unavailable"
        self.assertEqual(self.evaluate()["counts"]["unverified"], 1)
        row["value"] = self.manifest["checks"][0]["expected"]
        with self.assertRaises(checker.InvalidInput):
            self.evaluate()

    def test_manifest_edit_breaks_digest(self):
        self.assertInvalid(mutate_manifest=lambda m: m.update(minBlockNumber="101"))

    def test_wrong_chain(self):
        self.assertInvalid(mutate_evidence=lambda e: e.update(chainId=1))

    def test_bool_is_not_chain_id(self):
        self.assertInvalid(mutate_manifest=lambda m: m.update(chainId=True))

    def test_unsigned_chain_bound(self):
        self.assertInvalid(mutate_manifest=lambda m: m.update(chainId=2**53))

    def test_explicit_snapshot_mismatch(self):
        self.assertInvalid(mutate_evidence=lambda e: e["snapshot"].update(hash="0x" + "b"*64))

    def test_snapshot_predates_review_minimum(self):
        self.assertInvalid(mutate_evidence=lambda e: e["snapshot"].update(number="99"))

    def test_mixed_block(self):
        self.assertInvalid(mutate_evidence=lambda e: e["observations"][0].update(snapshotBlockHash="0x" + "b"*64))

    def test_duplicate_observation_rejected(self):
        self.assertInvalid(mutate_evidence=lambda e: e["observations"].append(deepcopy(e["observations"][0])))

    def test_duplicate_manifest_id(self):
        self.assertInvalid(mutate_manifest=lambda m: m["checks"].append(deepcopy(m["checks"][0])))

    def test_unexpected_observation(self):
        self.assertInvalid(mutate_evidence=lambda e: e["observations"][0].update(id="unknown"))

    def test_target_mismatch(self):
        self.assertInvalid(mutate_evidence=lambda e: e["observations"][0].update(target="0x"+"22"*20))

    def test_calldata_mismatch(self):
        self.assertInvalid(mutate_evidence=lambda e: e["observations"][1].update(calldata="0xdeadbeef"))

    def test_sender_mismatch(self):
        self.assertInvalid(mutate_evidence=lambda e: e["observations"][1].update(**{"from":"0x"+"55"*20}))

    def test_storage_slot_mismatch(self):
        self.assertInvalid(mutate_evidence=lambda e: e["observations"][2].update(slot="0x"+"a"*64))

    def test_receipt_transaction_mismatch(self):
        self.assertInvalid(mutate_evidence=lambda e: e["observations"][4].update(txHash="0x"+"a"*64))

    def test_receipt_failure_blocks(self):
        self.evidence["observations"][4]["value"] = "0x0"
        self.assertEqual(self.evaluate()["counts"]["fail"], 1)

    def test_receipt_depth_too_shallow(self):
        self.evidence["observations"][4]["receiptBlockNumber"] = "104"
        self.assertEqual(self.evaluate()["counts"]["unverified"], 1)

    def test_future_receipt_rejected(self):
        self.assertInvalid(mutate_evidence=lambda e: e["observations"][4].update(receiptBlockNumber="106"))

    def test_receipt_wrong_snapshot_hash_at_same_height(self):
        self.assertInvalid(mutate_evidence=lambda e: e["observations"][4].update(receiptBlockNumber="105"))

    def test_zero_actual_code_is_failure_not_pass(self):
        self.evidence["observations"][0]["value"] = "0x" + "0"*64
        self.assertEqual(self.evaluate()["counts"]["fail"], 1)

    def test_empty_expected_code_not_allowed(self):
        self.assertInvalid(mutate_manifest=lambda m: m["checks"][0].update(expected="0xc5d2460186f7233c927e7db2dcc703c0e500b653ca82273b7bfad8045d85a470"))

    def test_manifest_requires_code_for_call_target(self):
        self.assertInvalid(mutate_manifest=lambda m: m["checks"].pop(0))

    def test_empty_manifest(self):
        self.assertInvalid(mutate_manifest=lambda m: m.update(checks=[]))

    def test_unsupported_kind(self):
        self.assertInvalid(mutate_manifest=lambda m: m["checks"][0].update(kind="run-shell"))

    def test_unknown_payload_not_echoed(self):
        self.assertInvalid(mutate_evidence=lambda e: e.update(secret="do-not-output-this"))

    def test_malformed_call_word_rejected(self):
        self.assertInvalid(mutate_evidence=lambda e: e["observations"][1].update(value="0x01"))

    def test_4byte_calldata_required(self):
        self.assertInvalid(mutate_manifest=lambda m: m["checks"][1].update(calldata="0x123"))

    def test_uint256_overflow_and_exponent_rejected(self):
        for invalid in (str(2**256), "1e6", "-1", "00", 100):
            with self.subTest(invalid=invalid):
                m = deepcopy(self.manifest); m["minBlockNumber"] = invalid
                with self.assertRaises(checker.InvalidInput):
                    self.evaluate(manifest=m)

    def test_case_insensitive_observed_hex(self):
        row = self.evidence["observations"][1]
        row["calldata"] = "0x" + row["calldata"][2:].upper()
        self.assertEqual(self.evaluate()["status"], "consistent")

    def test_canonical_key_order_does_not_change_digest(self):
        reordered = dict(reversed(list(self.manifest.items())))
        self.assertEqual(checker.manifest_digest(reordered), checker.manifest_digest(self.manifest))

    def test_bounds_for_checks(self):
        self.assertInvalid(mutate_manifest=lambda m: m.update(checks=m["checks"]*41))

    def test_duplicate_json_keys_and_float_and_too_large(self):
        for content in ('{"a":1,"a":2}', '{"a":1.5}', '{"a":NaN}', '{"a":12345678901234567}', '{"a":"'+"x"*(checker.MAX_BYTES)+'"}', '['*2000+']'*2000):
            with tempfile.TemporaryDirectory() as tmp:
                file = Path(tmp) / "input.json"; file.write_text(content)
                with self.assertRaises(checker.InvalidInput):
                    checker.load_json(file)

    def test_cli_exit_codes(self):
        manifest = SKILL / "examples/reviewed-manifest.json"
        for fixture, code in (("observed-match.json", 0), ("observed-owner-drift.json", 1), ("observed-partial.json", 1)):
            with self.subTest(fixture=fixture):
                run = subprocess.run([sys.executable, str(SCRIPT), "check", str(manifest), str(SKILL/"examples"/fixture)], capture_output=True, text=True)
                self.assertEqual(run.returncode, code)
                self.assertIn(json.loads(run.stdout)["status"], ("consistent", "blocked"))
        with tempfile.TemporaryDirectory() as tmp:
            file = Path(tmp) / "bad.json"; file.write_text('{"secret":"never-display-this"}')
            run = subprocess.run([sys.executable, str(SCRIPT), "check", str(manifest), str(file)], capture_output=True, text=True)
            self.assertEqual(run.returncode, 2)
            self.assertEqual(json.loads(run.stderr)["status"], "invalid")
            self.assertNotIn("never-display-this", run.stderr+run.stdout)


if __name__ == "__main__":
    unittest.main()
