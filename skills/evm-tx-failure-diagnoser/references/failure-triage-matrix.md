# EVM failure triage matrix

Use this as a hypothesis generator. No row is a verdict by itself.

| Symptom | Checks that discriminate | Common trap |
|---|---|---|
| `execution reverted` without reason | Receipt status, revert data, trace at relevant state, ABI/custom errors, caller and args | Assuming the contract's current ABI/implementation matches at the transaction block |
| Custom error data | Selector, ABI version, proxy implementation, exact calldata and trace | Treating a selector database match as proof of the decoded error |
| `eth_estimateGas` fails | Simulate exact call parameters; check caller, value, state, allowance, pause/deadline/roles; compare provider error | Raising the gas limit when the call would revert regardless of gas |
| Out-of-gas / gas limit | Receipt gas used, call depth/loops, estimator context, block gas limit and execution path | Raising max fee instead of gas limit, or optimizing without reproducing |
| Insufficient funds | Native balance, transaction value, fee estimate, token balance vs native gas balance | Confusing ERC-20 balance with native coin required for gas |
| Nonce too low / replacement underpriced | Chain ID, pending/mined nonce, pending transaction hashes, replacement policy | Retrying a write request blindly and creating duplicate effects |
| Wrong function or argument | ABI and selector, encoded calldata, argument order, tuple layouts, units/decimals | Decoding calldata with an ABI from a different build |
| Access denied | `msg.sender`, role/access-control state at block, initializer, proxy admin, ownership transfer | Assuming the locally configured signer is the actual on-chain caller |
| Works locally but not on chain | chain ID, deployed bytecode, config, deployment address, block/state/time, RPC provider | Blaming the chain without comparing the deployed code/configuration |
| Proxy-only failure | Proxy address, implementation at transaction block, storage/initializer state, ABI selection | Inspecting implementation code while calling a proxy or vice versa |
| RPC timeout / 429 / 5xx | HTTP status, JSON-RPC error code, provider health, request size and method support | Calling a transport failure a contract revert or retrying deterministic errors forever |
| Log/event mismatch | Chain ID, address/topic filter, block range, confirmation/reorg state, ABI | Assuming no logs means no state change, or scanning the wrong network |

## Read-only commands (check local help first)

Commands can differ by tool version. Never include an authenticated URL in a public report.

```bash
forge --version
cast --version
cast tx <TX_HASH> --rpc-url "$RPC_URL"
cast receipt <TX_HASH> --rpc-url "$RPC_URL"
cast run <TX_HASH> --rpc-url "$RPC_URL"
```

Run only commands relevant to the failure. `cast run` re-executes a published transaction in a local environment and prints a trace; whether the state matches historical execution depends on state availability and options. State this caveat.

## Confidence language

- **Confirmed:** a minimal reproduction or strong trace proves the stated causal condition in the specified environment.
- **High-confidence hypothesis:** several independent artifacts support it, but a reproduction is not available.
- **Unverified hypothesis:** plausible but not demonstrated.
- **Unknown:** available evidence is insufficient to rank causes responsibly.
