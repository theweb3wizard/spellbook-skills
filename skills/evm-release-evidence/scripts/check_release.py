#!/usr/bin/env python3
"""Compare a reviewed EVM release manifest with independently collected observations.

Offline only. This tool never calls an RPC, constructs transactions, reads credentials,
or accepts evidence as proof of canonical on-chain state.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any

MAX_BYTES = 1_048_576
MAX_CHECKS = 200
UINT256 = 2**256 - 1
ID = re.compile(r"[a-z][a-z0-9-]{0,63}\Z")
ADDRESS = re.compile(r"0x[0-9a-fA-F]{40}\Z")
WORD = re.compile(r"0x[0-9a-fA-F]{64}\Z")
DATA = re.compile(r"0x(?:[0-9a-fA-F]{2}){4,1024}\Z")
DIGEST = re.compile(r"[0-9a-f]{64}\Z")
DECIMAL = re.compile(r"(?:0|[1-9][0-9]{0,77})\Z")


class InvalidInput(ValueError):
    """Malformed, unsupported or incorrectly bound input."""


def _pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result = {}
    for key, value in pairs:
        if key in result:
            raise InvalidInput("duplicate JSON object key")
        result[key] = value
    return result


def _invalid_number(_value: Any) -> Any:
    raise InvalidInput("floating point and non-finite numbers are unsupported")


def _json_int(value: str) -> int:
    if len(value) > 16:
        raise InvalidInput("JSON integer exceeds supported size; use decimal strings for EVM values")
    return int(value)


def load_json(path: Path) -> Any:
    """Read bounded UTF-8 JSON; reject ambiguous duplicate keys and floats."""
    try:
        with path.open("rb") as file:
            raw = file.read(MAX_BYTES + 1)
        if len(raw) > MAX_BYTES:
            raise InvalidInput("JSON file exceeds 1 MiB limit")
        parsed = json.loads(raw.decode("utf-8"), object_pairs_hook=_pairs,
                            parse_float=_invalid_number, parse_constant=_invalid_number,
                            parse_int=_json_int)
        pending = [(parsed, 1)]
        while pending:
            item, depth = pending.pop()
            if depth > 12:
                raise InvalidInput("JSON nesting exceeds supported depth")
            if isinstance(item, dict):
                pending.extend((child, depth + 1) for child in item.values())
            elif isinstance(item, list):
                pending.extend((child, depth + 1) for child in item)
        return parsed
    except (OSError, UnicodeError, json.JSONDecodeError, RecursionError) as exc:
        # Do not echo paths, raw values or potentially sensitive payloads.
        raise InvalidInput("cannot read valid UTF-8 JSON") from exc


def _object(value: Any, required: set[str], optional: set[str] | None = None) -> dict[str, Any]:
    if not isinstance(value, dict) or not required <= value.keys() or not value.keys() <= required | (optional or set()):
        raise InvalidInput("object has missing or unsupported fields")
    return value


def _string(value: Any, pattern: re.Pattern[str], field: str) -> str:
    if not isinstance(value, str) or not pattern.fullmatch(value):
        raise InvalidInput(f"invalid {field}")
    return value.lower()


def _uint(value: Any, field: str) -> int:
    if not isinstance(value, str) or not DECIMAL.fullmatch(value) or int(value) > UINT256:
        raise InvalidInput(f"invalid {field}; expected uint256 decimal string")
    return int(value)


def _chain(value: Any) -> int:
    if type(value) is not int or not (1 <= value <= 2**53 - 1):
        raise InvalidInput("chainId must be a positive safe integer")
    return value


def _version(value: Any) -> None:
    if type(value) is not int or value != 1:
        raise InvalidInput("unsupported schema version")


def _array(value: Any, *, allow_empty: bool = False) -> list[Any]:
    if not isinstance(value, list) or not (int(not allow_empty) <= len(value) <= MAX_CHECKS):
        raise InvalidInput("invalid check or observation count (maximum 200)")
    return value


def _address(value: Any) -> str:
    result = _string(value, ADDRESS, "contract address")
    if result == "0x" + "0" * 40:
        raise InvalidInput("zero target contract address")
    return result


def _word(value: Any, field: str) -> str:
    return _string(value, WORD, field)


def _nonzero_hash(value: Any, field: str) -> str:
    normalized = _word(value, field)
    if normalized == "0x" + "0" * 64:
        raise InvalidInput(f"zero {field}")
    return normalized


def _status(value: Any) -> str:
    if type(value) is not str or value not in ("0x0", "0x1"):
        raise InvalidInput("receipt status must be 0x0 or 0x1")
    return value


def _kind(value: Any) -> str:
    if type(value) is not str or value not in ("code-hash", "call-word", "storage-word", "receipt-status"):
        raise InvalidInput("unsupported check kind")
    return value


IDENTITY = {
    "code-hash": {"target"},
    "call-word": {"target", "from", "calldata"},
    "storage-word": {"target", "slot"},
    "receipt-status": {"txHash"},
}


def _identity(value: dict[str, Any], kind: str) -> dict[str, Any]:
    if kind == "receipt-status":
        return {"txHash": _nonzero_hash(value["txHash"], "transaction hash")}
    result = {"target": _address(value["target"])}
    if kind == "call-word":
        result["from"] = _string(value["from"], ADDRESS, "call from address")
        result["calldata"] = _string(value["calldata"], DATA, "call calldata")
    if kind == "storage-word":
        result["slot"] = _word(value["slot"], "storage slot")
    return result


def _check(value: Any) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise InvalidInput("check must be an object")
    kind = _kind(value.get("kind"))
    extra = {"minConfirmations"} if kind == "receipt-status" else set()
    _object(value, {"id", "kind", "expected"} | IDENTITY[kind] | extra)
    check = {"id": _string(value["id"], ID, "check id"), "kind": kind, **_identity(value, kind)}
    if kind == "receipt-status":
        check.update(expected=_status(value["expected"]), minConfirmations=_uint(value["minConfirmations"], "minConfirmations"))
        if not 1 <= check["minConfirmations"] <= 100_000:
            raise InvalidInput("minConfirmations must be 1 through 100000")
    else:
        check["expected"] = _word(value["expected"], "expected word")
        if kind == "code-hash" and check["expected"] in (
            "0x" + "0" * 64, "0xc5d2460186f7233c927e7db2dcc703c0e500b653ca82273b7bfad8045d85a470"
        ):
            raise InvalidInput("expected code hash cannot be empty or zero")
    return check


def validate_manifest(value: Any) -> dict[str, Any]:
    manifest = _object(value, {"version", "releaseId", "chainId", "minBlockNumber", "checks"}, {"requiredBlockHash"})
    _version(manifest["version"])
    checks = [_check(item) for item in _array(manifest["checks"])]
    if len({check["id"] for check in checks}) != len(checks):
        raise InvalidInput("duplicate manifest check id")
    if not any(check["kind"] == "code-hash" for check in checks):
        raise InvalidInput("manifest requires at least one nonempty deployed code hash check")
    targets = {check["target"] for check in checks if check["kind"] == "code-hash"}
    if any(check["target"] not in targets for check in checks if check["kind"] in ("call-word", "storage-word")):
        raise InvalidInput("every call or storage target requires a matching deployed code check")
    result = {"version": 1, "releaseId": _string(manifest["releaseId"], ID, "release id"), "chainId": _chain(manifest["chainId"]),
              "minBlockNumber": _uint(manifest["minBlockNumber"], "minBlockNumber"), "checks": checks}
    if "requiredBlockHash" in manifest:
        result["requiredBlockHash"] = _nonzero_hash(manifest["requiredBlockHash"], "required snapshot block hash")
    return result


def manifest_digest(manifest: Any) -> str:
    """Hash canonical UTF-8 JSON; key ordering and whitespace do not affect the digest."""
    validate_manifest(manifest)
    return hashlib.sha256(json.dumps(manifest, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False).encode()).hexdigest()


def _observation(value: Any) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise InvalidInput("observation must be an object")
    kind = _kind(value.get("kind"))
    if type(value.get("state")) is not str or value["state"] not in ("observed", "unavailable"):
        raise InvalidInput("unsupported observation state")
    shared = {"id", "kind", "state", "snapshotBlockHash"}
    observed = {"value"} | ({"receiptBlockNumber", "receiptBlockHash"} if kind == "receipt-status" else set())
    _object(value, shared | IDENTITY[kind] | (observed if value["state"] == "observed" else set()))
    output = {"id": _string(value["id"], ID, "observation id"), "kind": kind, "state": value["state"],
              "snapshotBlockHash": _nonzero_hash(value["snapshotBlockHash"], "observation snapshot hash"), **_identity(value, kind)}
    if value["state"] == "observed":
        output["value"] = _status(value["value"]) if kind == "receipt-status" else _word(value["value"], "observed word")
        if kind == "receipt-status":
            output.update(receiptBlockNumber=_uint(value["receiptBlockNumber"], "receiptBlockNumber"),
                          receiptBlockHash=_nonzero_hash(value["receiptBlockHash"], "receipt block hash"))
    return output


def assess(manifest_raw: Any, evidence_raw: Any) -> dict[str, Any]:
    manifest = validate_manifest(manifest_raw)
    digest = manifest_digest(manifest_raw)
    evidence = _object(evidence_raw, {"version", "manifestSha256", "chainId", "snapshot", "observations"})
    _version(evidence["version"])
    if not isinstance(evidence["manifestSha256"], str) or not DIGEST.fullmatch(evidence["manifestSha256"]) or evidence["manifestSha256"] != digest:
        raise InvalidInput("evidence does not match reviewed manifest digest")
    if _chain(evidence["chainId"]) != manifest["chainId"]:
        raise InvalidInput("evidence chainId does not match manifest")
    snapshot = _object(evidence["snapshot"], {"number", "hash"})
    block = {"number": _uint(snapshot["number"], "snapshot block number"), "hash": _nonzero_hash(snapshot["hash"], "snapshot block hash")}
    if block["number"] < manifest["minBlockNumber"]:
        raise InvalidInput("snapshot predates minimum manifest block")
    if manifest.get("requiredBlockHash", block["hash"]) != block["hash"]:
        raise InvalidInput("snapshot does not match required manifest block hash")

    observations: dict[str, dict[str, Any]] = {}
    expected_ids = {item["id"] for item in manifest["checks"]}
    for raw in _array(evidence["observations"], allow_empty=True):
        row = _observation(raw)
        if row["id"] in observations:
            raise InvalidInput("duplicate observation id")
        if row["id"] not in expected_ids:
            raise InvalidInput("observation id not in manifest")
        if row["snapshotBlockHash"] != block["hash"]:
            raise InvalidInput("observation was not bound to the evidence snapshot")
        observations[row["id"]] = row

    outcomes = []
    for check in manifest["checks"]:
        row = observations.get(check["id"])
        state, reason = "unverified", "observation missing"
        if row is not None:
            if any(row.get(field) != check[field] for field in {"kind"} | IDENTITY[check["kind"]]):
                raise InvalidInput("observation kind, target, sender, calldata, slot or transaction does not match manifest")
            if row["state"] == "unavailable":
                reason = "collector marked observation unavailable"
            elif check["kind"] == "receipt-status" and row["receiptBlockNumber"] > block["number"]:
                raise InvalidInput("receipt block is in the future relative to snapshot")
            elif check["kind"] == "receipt-status" and row["receiptBlockNumber"] == block["number"] and row["receiptBlockHash"] != block["hash"]:
                raise InvalidInput("receipt hash disagrees with snapshot at same block number")
            elif check["kind"] == "receipt-status" and block["number"] - row["receiptBlockNumber"] + 1 < check["minConfirmations"]:
                reason = "receipt does not meet minimum observed confirmation depth"
            elif row["value"] != check["expected"]:
                state, reason = "fail", "observed value differs from reviewed expectation"
            else:
                state, reason = "pass", "observed value matches reviewed expectation"
        outcomes.append({"id": check["id"], "kind": check["kind"], "state": state, "reason": reason})
    counts = {state: sum(row["state"] == state for row in outcomes) for state in ("pass", "fail", "unverified")}
    return {"releaseId": manifest["releaseId"], "chainId": manifest["chainId"], "manifestSha256": digest,
            "snapshot": {"number": str(block["number"]), "hash": block["hash"]},
            "status": "consistent" if counts["pass"] == len(outcomes) else "blocked",
            "counts": counts, "checks": outcomes,
            "scope": "Offline consistency of supplied observations only; no independent RPC, finality, signer, security audit, or release authorization."}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    digest = sub.add_parser("digest", help="print reviewed manifest canonical SHA-256")
    digest.add_argument("manifest", type=Path)
    compare = sub.add_parser("check", help="assess independently supplied observations")
    compare.add_argument("manifest", type=Path)
    compare.add_argument("evidence", type=Path)
    args = parser.parse_args(argv)
    try:
        manifest = load_json(args.manifest)
        if args.command == "digest":
            print(manifest_digest(manifest))
            return 0
        report = assess(manifest, load_json(args.evidence))
    except InvalidInput as exc:
        print(json.dumps({"status": "invalid", "error": str(exc)}), file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2))
    return 0 if report["status"] == "consistent" else 1


if __name__ == "__main__":
    raise SystemExit(main())
