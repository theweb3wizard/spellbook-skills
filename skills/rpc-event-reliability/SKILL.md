---
name: rpc-event-reliability
description: Review and harden EVM RPC clients, provider fallback/retry logic, and event-indexing pipelines. Use when a Web3 backend is affected by rate limits, transient RPC errors, duplicate/missing logs, reconnect gaps, cursor bugs, or chain reorganizations.
license: MIT
metadata:
  author: The Web3 Wizard
  version: "0.1.0"
---

# RPC & Event Reliability Hardener

## Mission

Make the system's behavior under provider failure, replay, duplicate delivery and chain reorganization explicit and testable. Do not equate “we added retries” with reliability.

## Safety and reliability rules

- Inspect installed SDK/provider versions and current official docs before producing version-specific code. This package's examples are references; adapt and compile them against the project's pinned version.
- Never print API keys or authenticated RPC URLs. Use environment variables or secret managers and redact endpoints from logs.
- Do not blindly retry state-changing transaction submission after a timeout. The provider may have accepted the request even if the client did not receive the response. Reconcile transaction hash, sender nonce and receipt state before deciding what to do.
- Distinguish transport failures (timeouts, HTTP 429/5xx, connection resets) from deterministic JSON-RPC/application errors (invalid params, contract revert, unsupported method). Do not retry all errors indiscriminately.
- A fallback endpoint can have different lag, archive access, supported methods, mempool view or chain view. Never assume multiple providers are perfectly interchangeable.
- Do not persist an event cursor ahead of the durable commit of the events it represents.
- Event logs can be duplicated, delivered out of order, removed/reorged, or missed during reconnects. A WebSocket subscription alone is not a durable indexer.
- Confirmations/finality policy is chain-specific. Do not hard-code a universal confirmation count without an explicit chain/risk rationale.
- Generated code must not claim to guarantee complete event delivery without a tested backfill/reconciliation path.

## Workflow

### 1. Map the current path

Inspect the client/provider SDK and version, chain ID, HTTP/WebSocket transports, request patterns, retry implementation, log filters, subscription lifecycle, persistence store, cursor scheme, and how writes are submitted. Identify whether reads and writes share the same transport and retry policy.

Redact credentials before inspecting logs. Do not call live endpoints unless the user configured them and the query is necessary.

### 2. Classify error behavior

Build a table of observed errors and handling:

- HTTP 429 / provider quota.
- HTTP 5xx / timeout / connection reset.
- Invalid parameters or unsupported RPC method.
- Contract execution revert.
- Empty/incomplete results or range limit.
- WebSocket disconnect / subscription gap.
- Out-of-order or duplicated events.
- Reorg, removed log, conflicting block hash.
- Timeout after submitting a transaction (acceptance uncertain).

For each, state whether retry, fallback, smaller range, backfill, reconciliation, or immediate failure is appropriate and why.

### 3. Improve read-only provider resiliency

- Use fallback transports where appropriate and supported by the installed SDK.
- Configure bounded retries, exponential backoff and jitter for transient errors; respect provider limits and avoid retry storms.
- Avoid infinite retry loops and synchronized client retries.
- Check chain ID and expected network for every configured provider during startup; do not fail over across chains.
- Monitor provider health/lag, error codes, request latency and exhausted retries without leaking credentials.
- Ensure that a fallback does not silently change assumptions for historical/archive queries or log-range limits.

See `assets/viem-fallback-read-client.example.ts`. It shows a read-only public-client pattern only; it does not define safe transaction broadcasting.

### 4. Make log ingestion recoverable

- Use a durable cursor with chain ID, block number and block hash (and preferably parent hash for continuity checks).
- Fetch in bounded block ranges; adapt range size if a provider rejects `eth_getLogs` due to limits.
- Persist decoded/raw logs and update the cursor atomically, or use an explicit recovery strategy if that is impossible.
- Use an idempotency key for the exact log occurrence, e.g. chain ID + block hash + transaction hash + log index. Do not deduplicate only by transaction hash; one transaction can emit multiple relevant logs.
- Detect block-hash/parent-hash discontinuities. When a reorg occurs, identify affected blocks, roll back/revert derived state or rebuild from a known checkpoint, then replay the canonical range.
- Treat `removed` logs (where supplied) as reorg signals; do not simply discard them without reconciling previously persisted state.
- On reconnect, backfill from the last durable checkpoint before trusting live subscription delivery.
- Choose confirmation/finality handling appropriate to the chain and application risk. Record the rationale.

### 5. Treat writes separately

- Never wrap transaction broadcast in generic retry middleware without an idempotency/reconciliation design.
- If submission times out, do not assume failure; check known hash, sender nonce and receipt/pending state before resubmitting.
- Do not switch RPC providers blindly for writes when providers may disagree about pending state.
- Keep signing and authorization separate from reliability retries. Repeating an approved read is not equivalent to repeating a token transfer or contract call.

### 6. Add failure-injection tests

Include deterministic tests for:

- HTTP 429, 500, timeout and network reset.
- Non-retryable invalid request / revert errors.
- Provider chain ID mismatch and a lagging/failing fallback.
- `eth_getLogs` range rejection and chunk-size reduction.
- Duplicate event delivery and multiple logs from the same transaction.
- Same-height different block hash / parent-hash discontinuity.
- Crash before and after database commit/cursor update.
- WebSocket reconnect followed by backfill.
- A transaction submission timeout where the transaction may have been accepted.

Assert that events are neither silently lost nor applied twice and that write submissions are never duplicated blindly.

### 7. Report and validate

Deliver the smallest targeted patch, test fixtures, retry/error policy table, cursor/reorg design, metrics/alert suggestions and a recovery runbook. Execute the relevant tests and report versions, commands, skipped checks and assumptions. Don't state “production-ready” solely because unit tests passed.

## Completion criteria

Complete only when failure paths are explicit, read and write retry semantics are separated, event state can be reconciled from a durable checkpoint, and the evidence/remaining limits are documented.
