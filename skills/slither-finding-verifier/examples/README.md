# Slither JSON fixture

`sample-slither.json` is synthetic test data. It is not output from a live Slither scan and does not describe a real vulnerability.

Run:

```bash
python ../../scripts/slither_json_to_triage.py sample-slither.json --format md
```

The path above is relative to this example directory. All findings remain `UNVERIFIED` until a human/agent investigates the source and reproduces or refutes the specific claim.
