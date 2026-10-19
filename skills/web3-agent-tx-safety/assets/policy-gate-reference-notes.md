# Policy predicate reference helper

`policy-gate.reference.mjs` is an offline policy **predicate** that denies a candidate call when it fails a small allowlist/limit/simulation/approval policy. It never signs or broadcasts a transaction.

The application embedding this helper must:

1. Canonicalize transaction intent in trusted code (include chain ID, signer/account, destination, calldata, value, gas limit and any other material fields).
2. Compute `context.trustedIntentFingerprint` from those canonical fields outside model control.
3. Ensure simulation was performed against that same fingerprint and put it in `context.simulationIntentFingerprint` only after independently verifying the result.
4. Populate `context.humanApproval` from an authenticated approval system and bind it to the exact same fingerprint.
5. Re-run the checks at the trusted signing/broadcast boundary; do not rely on an earlier model-side result.
6. Ensure there is no alternate signer path that bypasses the policy.

The strings used as example fingerprints in demos are fixtures, not a secure hashing scheme. This helper does not decode ABI arguments or enforce ERC-20/ERC-721/permit/approval spend limits. If you allow token-related selectors, add ABI-aware asset/amount checks to trusted application code and tests before the signing boundary. This helper is not a wallet, signer, simulation engine, approval service, or complete security mechanism. Have the implementation reviewed before connecting it to funds or production permissions.
