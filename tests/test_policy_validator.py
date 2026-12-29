import importlib.util
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "skills/web3-agent-tx-safety/scripts/validate_policy.py"
spec = importlib.util.spec_from_file_location("policy_validator", MODULE_PATH)
policy_validator = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = policy_validator
spec.loader.exec_module(policy_validator)


class PolicyValidatorTests(unittest.TestCase):
    def setUp(self):
        self.read_only = json.loads((ROOT / "skills/web3-agent-tx-safety/assets/transaction-policy.example.json").read_text())
        self.approval_gated = {
            "version": 1,
            "mode": "approval-gated",
            "allowedChainIds": [1],
            "allowedContracts": [{
                "chainId": 1,
                "address": "0x1111111111111111111111111111111111111111",
                "allowedSelectors": ["0x12345678"],
            }],
            "limits": {"maxNativeValueWei": "0", "maxGasLimit": 300000},
            "controls": {"requireSimulation": True, "requireHumanApprovalForWrites": True},
        }

    def test_read_only_example_valid_and_warns(self):
        warnings = policy_validator.validate_policy(self.read_only)
        self.assertTrue(any("denies" in warning.lower() for warning in warnings))

    def test_approval_gated_policy_valid(self):
        self.assertTrue(policy_validator.validate_policy(self.approval_gated))

    def test_unknown_top_level_key_rejected(self):
        self.read_only["allowEverything"] = True
        with self.assertRaises(policy_validator.PolicyError):
            policy_validator.validate_policy(self.read_only)

    def test_duplicate_chain_rejected(self):
        self.approval_gated["allowedChainIds"] = [1, 1]
        with self.assertRaises(policy_validator.PolicyError):
            policy_validator.validate_policy(self.approval_gated)

    def test_contract_chain_must_be_allowlisted(self):
        self.approval_gated["allowedContracts"][0]["chainId"] = 10
        with self.assertRaises(policy_validator.PolicyError):
            policy_validator.validate_policy(self.approval_gated)

    def test_wildcard_selector_rejected(self):
        self.approval_gated["allowedContracts"][0]["allowedSelectors"] = ["*"]
        with self.assertRaises(policy_validator.PolicyError):
            policy_validator.validate_policy(self.approval_gated)

    def test_malformed_address_rejected(self):
        self.approval_gated["allowedContracts"][0]["address"] = "0x123"
        with self.assertRaises(policy_validator.PolicyError):
            policy_validator.validate_policy(self.approval_gated)

    def test_approval_gated_requires_simulation(self):
        self.approval_gated["controls"]["requireSimulation"] = False
        with self.assertRaises(policy_validator.PolicyError):
            policy_validator.validate_policy(self.approval_gated)

    def test_read_only_cannot_set_nonzero_native_cap(self):
        self.read_only["limits"]["maxNativeValueWei"] = "1"
        with self.assertRaises(policy_validator.PolicyError):
            policy_validator.validate_policy(self.read_only)

    def test_approval_gated_requires_positive_gas_cap(self):
        self.approval_gated["limits"]["maxGasLimit"] = 0
        with self.assertRaises(policy_validator.PolicyError):
            policy_validator.validate_policy(self.approval_gated)

    def test_oversized_uint256_native_cap_rejected(self):
        self.approval_gated["limits"]["maxNativeValueWei"] = "9" * 79
        with self.assertRaises(policy_validator.PolicyError):
            policy_validator.validate_policy(self.approval_gated)

    def test_numeric_float_version_rejected(self):
        self.read_only["version"] = 1.0
        with self.assertRaises(policy_validator.PolicyError):
            policy_validator.validate_policy(self.read_only)

    def test_unsafe_chain_id_rejected(self):
        self.approval_gated["allowedChainIds"] = [2**53]
        with self.assertRaises(policy_validator.PolicyError):
            policy_validator.validate_policy(self.approval_gated)

    def test_unhashable_mode_rejected_cleanly(self):
        self.read_only["mode"] = {"all": "allowed"}
        with self.assertRaises(policy_validator.PolicyError):
            policy_validator.validate_policy(self.read_only)


if __name__ == "__main__":
    unittest.main()
