# Slither examples

The [sample JSON](sample-slither.json) is representative synthetic data for offline parser tests. A native compiler/analyzer control is provided at [ForwarderFixture.sol](native/ForwarderFixture.sol). The fixture includes one checked low-level call and one deliberately unchecked call; never deploy it.

With verified Slither 0.11.6 and Solidity compiler 0.8.24 available, run from the repository root:

```bash
slither skills/slither-finding-verifier/examples/native/ForwarderFixture.sol \
  --compile-force-framework solc --detect unchecked-lowlevel --json /tmp/spellbook-slither.json
python skills/slither-finding-verifier/scripts/slither_json_to_triage.py /tmp/spellbook-slither.json
```

Expected: the analyzer reports one unchecked-lowlevel finding in BrokenForwarder and no finding from this detector in SafeForwarder, with successful JSON analysis metadata. A nonzero exit can be expected because a detector found a problem. The converter must keep the finding UNVERIFIED until someone validates it against the relevant code and threat model. No findings from a single detector is not proof of safety.

From a full Spellbook checkout, run the documented native tooling gate, `python scripts/test_native.py`, which requires successful analysis JSON, the exact expected finding and correct triage output.
