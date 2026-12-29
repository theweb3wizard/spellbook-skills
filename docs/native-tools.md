# Native compiler and analyzer test gate

This repository keeps ordinary package/helper validation dependency-free. The separate native gate exercises the actual Foundry and Slither entry points with a known-bug control. It is suitable for local CI or a carefully configured development environment, not mainnet. No wallet, RPC endpoint, paid key or private code needed.

## Toolchain tested

- Foundry Forge v1.11.0 (commit a85487150c92bfc121bd8e574288c60373253c0c)
- Solidity compiler 0.8.24+commit.e11b9ed9
- forge-std v1.9.7 (commit 77041d2ce690e692d6e03cc812b57d1ddaa4d505)
- Slither 0.11.6
- Python 3.12.16; Node 24.24.0 for package checks

Use official [Foundry installation and releases](https://github.com/foundry-rs/foundry/releases), [Solidity binaries](https://binaries.soliditylang.org/) and [Slither](https://github.com/crytic/slither). Verify release sources/checksums before installing. In your trusted environment, install exactly the documented versions if reproducing this result. Use a virtual environment for Python dependencies. Example fixture dependency setup from the repository root:

```bash
cd skills/foundry-invariant-scaffold/examples/foundry-invariant-demo
mkdir -p lib
git clone --depth 1 --branch v1.9.7 https://github.com/foundry-rs/forge-std lib/forge-std
git -C lib/forge-std rev-parse HEAD
# Expect 77041d2ce690e692d6e03cc812b57d1ddaa4d505
```

If you've already installed the fixture dependency, inspect its revision instead of replacing it. A checkout's ignored lib, out and cache directories are never part of the skill package.

## Run native tests

From the Spellbook repository root with Forge, solc and Slither on PATH:

```bash
python scripts/test_native.py
```

Or point to verified executables:

```bash
python scripts/test_native.py --forge /path/to/forge --solc /path/to/solc --slither /path/to/slither
```

The wrapper copies fixture code to a temporary directory to avoid stale caches. It sets Foundry offline mode, runs the healthy invariant fixture, requires a real named accounting failure and its deposit counterexample from the intentional negative control, runs Slither on the two-contract fixture, then passes the generated analyzer JSON into the actual triage CLI. All four must pass the expected gate behavior. Missing dependencies, compilation errors, no expected detector or an unrelated failing test are not successful negative-control results.

No live agent behavior or production security is demonstrated. Any final audit, signer, on-chain release or permission check must be assessed in the actual target environment.

## Manually run a single control

The [Foundry fixture README](../skills/foundry-invariant-scaffold/examples/foundry-invariant-demo/README.md) documents the positive and negative Foundry profiles. The [Slither example](../skills/slither-finding-verifier/examples/README.md) documents real analyzer and converter usage. Do not deploy the intentionally broken teaching contracts.
