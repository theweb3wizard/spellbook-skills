/**
 * Stable identity for one observed EVM log occurrence.
 * It does not determine canonicality or implement reorg rollback; callers must
 * use block hashes/parent hashes and a durable checkpoint to reconcile reorgs.
 */
function normalizeHash(value, field) {
  if (typeof value !== 'string' || !/^0x[0-9a-fA-F]{64}$/.test(value)) {
    throw new TypeError(`${field} must be a 32-byte 0x-prefixed hex string`);
  }
  return value.toLowerCase();
}

function normalizeLogIndex(value) {
  if (typeof value === 'number' && Number.isSafeInteger(value) && value >= 0) return String(value);
  if (typeof value === 'string' && /^(0|[1-9][0-9]*)$/.test(value)) return value;
  if (typeof value === 'string' && /^0x[0-9a-fA-F]+$/.test(value)) return BigInt(value).toString();
  throw new TypeError('logIndex must be a non-negative integer or hex quantity');
}

export function eventOccurrenceKey(log) {
  if (!log || typeof log !== 'object' || Array.isArray(log)) {
    throw new TypeError('log must be an object');
  }
  const chainId = log.chainId;
  if (!Number.isSafeInteger(chainId) || chainId <= 0) {
    throw new TypeError('chainId must be a positive safe integer');
  }
  const blockHash = normalizeHash(log.blockHash, 'blockHash');
  const transactionHash = normalizeHash(log.transactionHash, 'transactionHash');
  const logIndex = normalizeLogIndex(log.logIndex);
  return `${chainId}:${blockHash}:${transactionHash}:${logIndex}`;
}
