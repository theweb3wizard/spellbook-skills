# Foundry invariant demo

This small demo is a teaching fixture. It shows the structure of a handler + ghost accounting model; it is not a security library or a model of a production vault.

## Requirements

- Foundry (`forge`)
- `forge-std` installed in `lib/forge-std`

To create a local Foundry project and add the dependency, follow the official Foundry installation docs, then use the current documented `forge install foundry-rs/forge-std` workflow. Dependency installation was not run in the package-building environment.

Run from this directory:

```bash
forge test -vvv
```

Expected properties: accounted deposits minus withdrawals match the handler's ghost model; the vault's ETH balance matches its accounting counter; handler operations do not unexpectedly revert. The test is intentionally narrow, so it demonstrates plumbing but not comprehensive vault security.
