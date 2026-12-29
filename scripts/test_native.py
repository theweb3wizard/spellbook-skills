#!/usr/bin/env python3
"""Run native Foundry and Slither positive/negative controls, no chain or wallet.

Install approved toolchain binaries separately and pin the documented forge-std revision.
This wrapper fails if tools are missing, compilation fails, the positive control fails,
or the deliberately broken control fails for a reason other than its named invariant.
"""
from __future__ import annotations
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
VAULT = ROOT / "skills/foundry-invariant-scaffold/examples/foundry-invariant-demo"
SLITHER = ROOT / "skills/slither-finding-verifier/examples/native/ForwarderFixture.sol"
TRIAGE = ROOT / "skills/slither-finding-verifier/scripts/slither_json_to_triage.py"
CONTROL = "invariant_accountingMustDetectOmittedDepositAccounting"


def run(command, cwd, env=None):
    result = subprocess.run(command, cwd=cwd, env=env, text=True, capture_output=True, timeout=180)
    return result.returncode, result.stdout + result.stderr


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--forge", default=shutil.which("forge"))
    parser.add_argument("--solc", default=shutil.which("solc"))
    parser.add_argument("--slither", default=shutil.which("slither"))
    args = parser.parse_args()
    if any(not value for value in (args.forge, args.solc, args.slither)):
        parser.error("forge, solc and slither are required; supply paths or install them into PATH")
    forge, solc, slither = (str(Path(x).resolve()) for x in (args.forge, args.solc, args.slither))
    if not (VAULT / "lib/forge-std/src/Test.sol").is_file():
        parser.error("forge-std missing; install documented dependency into the Foundry fixture")
    for name, executable in (("forge", forge), ("solc", solc), ("slither", slither)):
        code, output = run([executable, "--version"], ROOT)
        if code: raise RuntimeError(f"{name} version check failed")
        print(name + ": " + output.splitlines()[0], flush=True)
    # Copy only the project source and separately installed pinned forge-std. Do not use
    # stale caches or modify user's working tree/private home.
    with tempfile.TemporaryDirectory(prefix="spellbook-native-") as temp:
        tmp = Path(temp)
        vault = tmp / "vault"
        vault.mkdir()
        for directory in ("src", "test", "test-negative"):
            shutil.copytree(VAULT / directory, vault / directory)
        shutil.copy2(VAULT / "foundry.toml", vault)
        shutil.copytree(VAULT / "lib/forge-std", vault / "lib/forge-std", ignore=shutil.ignore_patterns(".git"))
        env = os.environ.copy()
        env["FOUNDRY_PROFILE"] = "default"
        env["FOUNDRY_OFFLINE"] = "true"
        code, text = run([forge, "test", "--use", solc, "--match-contract", "TinyVaultInvariantTest", "-vv"], vault, env)
        if code != 0 or "[PASS]" not in text or "invariant_accountingMatchesGhostModel" not in text or "invariant_handlerOperationsDoNotUnexpectedlyFail" not in text:
            raise RuntimeError("positive native Forge fixture did not pass:\n" + text[-4000:])
        calls = re.search(r"runs: (\d+), calls: (\d+), reverts: (\d+)", text)
        if calls is None or int(calls[1]) < 128 or int(calls[2]) < 4096 or int(calls[3]) != 0:
            raise RuntimeError("positive invariant call metrics missing, incomplete or reverting")
        print(f"PASS: Forge positive control; runs={calls[1]}, calls={calls[2]}, reverts={calls[3]}")
        env["FOUNDRY_PROFILE"] = "negative"
        code, text = run([forge, "test", "--use", solc, "--match-contract", "BrokenVaultInvariantTest", "-vv"], vault, env)
        if code == 0 or CONTROL not in text or "[FAIL: assertion failed" not in text or "Compiler run successful" not in text or "deposit(uint256,uint256)" not in text:
            raise RuntimeError("negative fixture did not produce the intended accounting counterexample:\n" + text[-4000:])
        print("PASS: Forge deliberate mutation detected by named accounting invariant; deposit counterexample reproduced")
        shutil.copy2(SLITHER, tmp)
        report = tmp / "slither.json"
        code, text = run([slither, "ForwarderFixture.sol", "--compile-force-framework", "solc", "--solc", solc,
                         "--detect", "unchecked-lowlevel", "--json", str(report)], tmp)
        # Slither intentionally uses nonzero status for findings. Require successful analyzer JSON and exact control.
        if code == 0 or not report.is_file():
            raise RuntimeError("Slither did not produce expected known-bug detection:\n" + text[-4000:])
        payload = json.loads(report.read_text())
        detections = payload.get("results", {}).get("detectors", [])
        if payload.get("success") is not True or len(detections) != 1 or detections[0].get("check") != "unchecked-lowlevel" or "BrokenForwarder.relay" not in detections[0].get("description", "") or "SafeForwarder" in detections[0].get("description", ""):
            raise RuntimeError("Slither report did not identify exactly the deliberately broken path")
        print("PASS: Slither native control; exactly one unchecked-lowlevel detection on BrokenForwarder")
        code, text = run([sys.executable, str(TRIAGE), str(report)], tmp)
        if code or "Imported findings:** 1" not in text or "UNVERIFIED" not in text or "BrokenForwarder" not in text:
            raise RuntimeError("native analyzer JSON did not pass through real triage CLI:\n" + text[-2000:])
        print("PASS: native Slither JSON imported with UNVERIFIED status")
    print("Native toolchain fixture validation passed; not a production security audit.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
