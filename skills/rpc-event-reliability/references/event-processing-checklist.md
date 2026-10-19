# RPC and event reliability checklist

## Provider client

- [ ] Provider URLs/keys are secret-managed and redacted from logs.
- [ ] All configured endpoints are checked against the expected chain ID.
- [ ] Retry policy is bounded and handles transient transport errors only.
- [ ] Exponential backoff includes jitter or another strategy to avoid synchronized retry storms.
- [ ] Rate limits and provider-specific log range limits are handled deliberately.
- [ ] Fallback does not silently change chain, archive capability, or finality assumptions.
- [ ] Metrics exist for latency, error class, retries, fallback usage, lag, and exhausted retries.

## Event ingestion

- [ ] Cursor includes chain ID, block number and block hash.
- [ ] Fetch results are idempotent using a log-occurrence key (chain + block hash + tx hash + log index).
- [ ] Multiple logs emitted by one transaction are not incorrectly collapsed.
- [ ] Data persistence and checkpoint movement are atomic or have a documented recovery protocol.
- [ ] Parent-hash/canonical continuity is checked.
- [ ] Reorg policy can reverse or rebuild derived state for orphaned blocks.
- [ ] Reconnect recovery uses backfill from a durable checkpoint.
- [ ] Block-range size can be adjusted if provider limits are hit.
- [ ] Confirmation/finality policy is specific to the target chain and business risk.

## Transaction submission

- [ ] Transaction writes do not share indiscriminate retry behavior with read-only calls.
- [ ] A timeout after submission triggers reconciliation, not immediate blind resubmission.
- [ ] Nonce, transaction hash and pending/mined state handling are documented.
- [ ] A fallback provider's pending-state view is not assumed identical to the primary provider.

## Operational tests

- [ ] 429/5xx/timeouts have bounded retry tests.
- [ ] Deterministic JSON-RPC errors are not retried endlessly.
- [ ] Duplicate logs and same-tx multiple-log scenarios pass.
- [ ] A simulated reorg causes rollback/reconciliation and replay.
- [ ] A crash around persistence/cursor update recovers correctly.
- [ ] A submission timeout does not cause a duplicate write.
