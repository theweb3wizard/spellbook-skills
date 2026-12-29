# Release evidence v1

The format intentionally has a small, strict schema. There are no API URLs, raw error strings, private keys, custom snippets or free-form executable fields. Every field is validated; duplicate JSON keys, unknown fields, floating-point numbers, unsafe chain identifiers, excessive file/check counts and inconsistent observations are rejected. Inputs are local UTF-8 JSON, at most 1 MiB each, at most 200 checks/observations.

## Reviewed manifest

See the synthetic [example manifest](../examples/reviewed-manifest.json).

- `version`: integer 1.
- `releaseId`: lowercase slug, at most 64 characters.
- `chainId`: integer from 1 through 2^53−1 (not booleans).
- `minBlockNumber`: unsigned 256-bit decimal string; minimum acceptable observation block (not a freshness guarantee).
- `requiredBlockHash`: optional nonzero 32-byte hex hash. If supplied, the entire evidence snapshot must use this exact hash.
- `checks`: nonempty list with unique lowercase slug IDs. Require at least one nonempty expected runtime code hash, and a code-hash assertion for each call or storage check target.

| Check kind | Required identity fields besides id/kind | Expected value |
|---|---|---|
| code-hash | target, nonzero 20-byte address | expected: 32-byte Keccak-256 hash of deployed runtime bytecode, not creation bytecode or Python SHA3-256 |
| call-word | target, from, calldata (4–1024 bytes of even-length hex; selector + arguments) | expected: exactly one raw 32-byte return ABI word. Interpret as address, bool, uint256, bytes32 only with the reviewed ABI. Use zero ETH value and fixed caller; callers may affect return data. |
| storage-word | target, slot (32-byte hex) | expected: one raw 32-byte slot word; know the layout before interpreting |
| receipt-status | txHash (nonzero 32-byte hex), minConfirmations (decimal string 1–100000) | expected: exact RPC success `0x1` or revert `0x0`. Pick explicitly; success alone is not deployment correctness. |

Hash/address/hex comparisons are case-insensitive; the digest binds the exact JSON field values including their original case, plus list order. Canonical form here is the Python JSON representation with sorted keys, comma/colon separators, ASCII escaped values and no insignificant whitespace, hashed with SHA-256. This is a deterministic local binding, not a signature or attestation. It is not claimed to implement general JSON canonicalization standards.

For ERC-1967, verify the architecture and use the implementation slot defined in [EIP-1967](https://eips.ethereum.org/EIPS/eip-1967). A beacon proxy or custom upgrade system requires additional architecture-specific observations. A proxy code hash alone does not pin implementation or permissions. For linked library/immutable code, resolve deployment-specific runtime bytecode independently before setting the expected hash.

## Independent evidence envelope

See [matching observations](../examples/observed-match.json) and [ownership drift](../examples/observed-owner-drift.json).

- `version`: 1.
- `manifestSha256`: lower-case 64-digit digest printed by the helper.
- `chainId`: must match manifest.
- `snapshot`: block `number` as unsigned decimal string; nonzero `hash` as 32-byte hex.
- `observations`: array. Every row has manifest `id`, exact `kind` and identity fields shown above, except minConfirmations (policy remains in manifest). Every row also has `snapshotBlockHash` and `state` = observed or unavailable. An observed row has `value` using its kind's expected-value format. Observed receipts also record `receiptBlockNumber` and `receiptBlockHash`. Unavailable rows omit values and receipt block data. Missing rows count as unverified, not as zero.
- Receipt depth is snapshot.number − receiptBlockNumber + 1. This is not a guarantee of finality or that a receipt is on the canonical chain. Receipt number cannot exceed snapshot number. At the same number, receipt and snapshot hashes must match.

## Example: ownership drift

The supplied fixture changes the vault owner's return word but preserves the reviewed manifest and all other observations. Expected outcome is blocked; the report shows one failed ownership check and four passing checks. The [partial observation fixture](../examples/observed-partial.json) leaves the implementation slot unverified. Neither fixture is a live chain read or a real vault.
