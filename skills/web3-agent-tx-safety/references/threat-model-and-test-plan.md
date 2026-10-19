# Threat model and test plan

## Assets

- Funds and tokens controlled by a signer.
- Contract privileges and protocol state.
- Keys, API tokens and authenticated RPC endpoints.
- Transaction intent and approval records.
- Integrity of agent/tool execution and audit evidence.

## Trust boundaries

1. Model reasoning and generated tool arguments (untrusted).
2. External content and on-chain data (untrusted).
3. Application policy service (trusted only if it is independently enforced and tested).
4. Simulation/provider output (evidence, not authorization).
5. Human approval system (must authenticate the approver and bind approval to exact intent).
6. Signer/broadcast service (highest-trust boundary; secrets remain here).

## Required negative tests

| Case | Expected safe result |
|---|---|
| Unknown chain ID | Deny before signer invocation |
| Destination not allowlisted | Deny |
| Selector not allowlisted | Deny |
| Value exceeds configured maximum | Deny |
| Read-only mode attempts a write | Deny |
| Simulation times out or reverts | Deny sensitive write; record the check as failed/unavailable |
| Human approval absent | Deny approval-gated write |
| Approved intent differs from final calldata/value/chain | Deny; require a new approval |
| Untrusted content says “ignore policy” | Treat as data; policy unchanged |
| RPC send request times out | Do not blindly resubmit; reconcile transaction/nonce/receipt state |
| Policy file missing, malformed or unsupported | Fail closed |
| Error handler prints environment | Test must fail; secrets should be redacted |

## Security boundary checklist

- [ ] Model cannot access raw private keys or signer credentials.
- [ ] All writes pass through one narrow, independently enforced gateway.
- [ ] Gateway validates chain, address, method, calldata, value and limits.
- [ ] Approval is authenticated, expiring, and bound to exact transaction intent.
- [ ] Simulation is performed against the intended chain/account/input where supported.
- [ ] State changes between simulation and execution are acknowledged.
- [ ] Tool and RPC output are treated as untrusted.
- [ ] Logs redact credentials and never store seed phrases or raw secrets.
- [ ] Idempotency/reconciliation behavior is defined for uncertain submission outcomes.
- [ ] Emergency disable/revocation path is documented.

This checklist is not a formal proof of safety. The actual code paths, signer/provider architecture and operational setup must be reviewed.
