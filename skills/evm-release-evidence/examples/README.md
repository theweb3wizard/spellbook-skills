# Synthetic demonstration

All addresses, code hashes, receipts and block hashes in this folder are intentionally invented fixtures on chain ID 31337. They are not real release records.

From this skill's root, run:

```bash
python scripts/check_release.py check examples/reviewed-manifest.json examples/observed-match.json
# Exit 0; 5 passed, 0 failed, 0 unverified
python scripts/check_release.py check examples/reviewed-manifest.json examples/observed-owner-drift.json
# Exit 1; 4 passed, 1 failed, 0 unverified
python scripts/check_release.py check examples/reviewed-manifest.json examples/observed-partial.json
# Exit 1; 4 passed, 0 failed, 1 unverified
```

Use the exit code in CI to block a gated review when a check fails or remains unverified. Do not interpret exit 0 as a formal security audit or authorization to release.
