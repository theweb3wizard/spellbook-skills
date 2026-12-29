# Foundry invariant demo

A small teaching fixture showing handler + ghost accounting and a deliberate known-bug mutation. It is not a security library or production vault.

Requirements: Forge, Solidity compiler 0.8.24 and forge-std v1.9.7 at commit 77041d2ce690e692d6e03cc812b57d1ddaa4d505 installed in lib/forge-std.

```bash
mkdir -p lib
git clone --depth 1 --branch v1.9.7 https://github.com/foundry-rs/forge-std lib/forge-std
forge test -vv --match-contract TinyVaultInvariantTest
```

Expected positive properties: accounted deposits minus withdrawals match the independent handler's ghost model; the vault's ETH balance matches the accounting counter **within this controlled fixture**; handler operations do not unexpectedly revert. Force-sent ETH and other production states are not modeled, so an exact equality invariant must not be copied blindly.

Run the separate negative profile, which deploys only to Forge's in-process test VM and deliberately omits accounting on deposit:

```bash
FOUNDRY_PROFILE=negative forge test --match-contract BrokenVaultInvariantTest -vv
```

The negative run must exit nonzero and report `invariant_accountingMustDetectOmittedDepositAccounting` with an assertion failure and deposit counterexample. An unrelated compile or setup failure is **not** a successful known-bug control. The default profile excludes the mutation. From a full Spellbook repository checkout, run the documented native test gate, `python scripts/test_native.py`, for an automated positive/negative check.

The teaching contracts are intentionally narrow and should never be deployed to a live network.
