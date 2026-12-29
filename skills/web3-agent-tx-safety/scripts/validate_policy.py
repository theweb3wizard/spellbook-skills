#!/usr/bin/env python3
"""Validate the shape of a Spellbook transaction policy. No RPC or signing."""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

ADDRESS_RE = re.compile(r"^0x[0-9a-fA-F]{40}$")
SELECTOR_RE = re.compile(r"^0x[0-9a-fA-F]{8}$")
DECIMAL_RE = re.compile(r"^(0|[1-9][0-9]*)$")


class PolicyError(ValueError):
    pass


def _object(value: Any, where: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise PolicyError(f"{where} must be an object")
    return value


def _only_keys(obj: dict[str, Any], keys: set[str], where: str) -> None:
    extra = set(obj) - keys
    missing = keys - set(obj)
    if extra:
        raise PolicyError(f"{where} has unknown key(s): {', '.join(sorted(extra))}")
    if missing:
        raise PolicyError(f"{where} is missing key(s): {', '.join(sorted(missing))}")


def validate_policy(data: Any) -> list[str]:
    """Return policy warnings if valid; raise PolicyError otherwise.

    This checks configuration shape only. It does not establish that an application
    enforces the policy, and an empty allowlist deliberately grants no access.
    """
    policy = _object(data, "policy")
    _only_keys(policy, {"version", "mode", "allowedChainIds", "allowedContracts", "limits", "controls"}, "policy")
    if type(policy["version"]) is not int or policy["version"] != 1:
        raise PolicyError("version must be integer 1")
    mode = policy["mode"]
    if not isinstance(mode, str) or mode not in {"read-only", "approval-gated"}:
        raise PolicyError("mode must be 'read-only' or 'approval-gated'")

    chains = policy["allowedChainIds"]
    if not isinstance(chains, list) or any(not isinstance(c, int) or isinstance(c, bool) or not 1 <= c <= 9_007_199_254_740_991 for c in chains):
        raise PolicyError("allowedChainIds must be an array of positive JavaScript-safe integer chain IDs")
    if len(chains) != len(set(chains)):
        raise PolicyError("allowedChainIds contains duplicates")

    contracts = policy["allowedContracts"]
    if not isinstance(contracts, list):
        raise PolicyError("allowedContracts must be an array")
    contract_keys: set[tuple[int, str]] = set()
    for idx, item in enumerate(contracts):
        contract = _object(item, f"allowedContracts[{idx}]")
        _only_keys(contract, {"chainId", "address", "allowedSelectors"}, f"allowedContracts[{idx}]")
        chain_id = contract["chainId"]
        if not isinstance(chain_id, int) or isinstance(chain_id, bool) or chain_id <= 0:
            raise PolicyError(f"allowedContracts[{idx}].chainId must be a positive integer")
        if chain_id not in chains:
            raise PolicyError(f"allowedContracts[{idx}].chainId must also appear in allowedChainIds")
        address = contract["address"]
        if not isinstance(address, str) or not ADDRESS_RE.fullmatch(address):
            raise PolicyError(f"allowedContracts[{idx}].address must be a 20-byte 0x-prefixed hex address")
        selectors = contract["allowedSelectors"]
        if not isinstance(selectors, list) or not selectors:
            raise PolicyError(f"allowedContracts[{idx}].allowedSelectors must be a non-empty array (no wildcard selector)")
        if any(not isinstance(s, str) or not SELECTOR_RE.fullmatch(s) for s in selectors):
            raise PolicyError(f"allowedContracts[{idx}].allowedSelectors entries must be 4-byte function selectors")
        normalized_selectors = [s.lower() for s in selectors]
        if len(normalized_selectors) != len(set(normalized_selectors)):
            raise PolicyError(f"allowedContracts[{idx}].allowedSelectors contains duplicates")
        key = (chain_id, address.lower())
        if key in contract_keys:
            raise PolicyError(f"duplicate contract policy for chain {chain_id} / {address}")
        contract_keys.add(key)

    limits = _object(policy["limits"], "limits")
    _only_keys(limits, {"maxNativeValueWei", "maxGasLimit"}, "limits")
    max_value = limits["maxNativeValueWei"]
    if not isinstance(max_value, str) or len(max_value) > 78 or not DECIMAL_RE.fullmatch(max_value):
        raise PolicyError("limits.maxNativeValueWei must be a non-negative uint256 base-10 integer string")
    if int(max_value) > (2**256 - 1):
        raise PolicyError("limits.maxNativeValueWei exceeds uint256")
    max_gas = limits["maxGasLimit"]
    if not isinstance(max_gas, int) or isinstance(max_gas, bool) or max_gas < 0:
        raise PolicyError("limits.maxGasLimit must be a non-negative integer")

    controls = _object(policy["controls"], "controls")
    _only_keys(controls, {"requireSimulation", "requireHumanApprovalForWrites"}, "controls")
    if not isinstance(controls["requireSimulation"], bool):
        raise PolicyError("controls.requireSimulation must be boolean")
    if not isinstance(controls["requireHumanApprovalForWrites"], bool):
        raise PolicyError("controls.requireHumanApprovalForWrites must be boolean")

    if mode == "read-only":
        warnings = ["Read-only mode denies state-changing transactions; allowedContracts are not an execution grant."]
        if max_value != "0":
            raise PolicyError("read-only mode requires maxNativeValueWei='0'")
        if not controls["requireHumanApprovalForWrites"]:
            raise PolicyError("requireHumanApprovalForWrites must stay true")
        return warnings

    if not chains or not contracts:
        raise PolicyError("approval-gated mode requires at least one explicitly allowlisted chain and contract")
    if not controls["requireSimulation"]:
        raise PolicyError("approval-gated mode requires requireSimulation=true")
    if not controls["requireHumanApprovalForWrites"]:
        raise PolicyError("approval-gated mode requires requireHumanApprovalForWrites=true")
    if max_gas <= 0:
        raise PolicyError("approval-gated mode requires maxGasLimit greater than zero")
    if max_gas > 9_007_199_254_740_991:
        raise PolicyError("limits.maxGasLimit must fit in a JavaScript safe integer")
    return ["Configuration shape validated only; verify enforcement at the signer/broadcast boundary."]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("policy", type=Path, help="path to a policy JSON file")
    args = parser.parse_args(argv)
    try:
        data = json.loads(args.policy.read_text(encoding="utf-8"))
        warnings = validate_policy(data)
    except (OSError, json.JSONDecodeError, PolicyError) as exc:
        print(f"INVALID POLICY: {exc}", file=sys.stderr)
        return 2
    print("Policy JSON shape: VALID")
    for warning in warnings:
        print(f"NOTE: {warning}")
    print("This check does not test the running application's enforcement path.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
