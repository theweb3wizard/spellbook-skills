import test from 'node:test';
import assert from 'node:assert/strict';
import { eventOccurrenceKey } from '../skills/rpc-event-reliability/assets/event-identity.mjs';

const blockA = `0x${'a'.repeat(64)}`;
const blockB = `0x${'b'.repeat(64)}`;
const txHash = `0x${'c'.repeat(64)}`;
const log = { chainId: 1, blockHash: blockA, transactionHash: txHash, logIndex: 0 };

test('same observed log produces stable key despite hex casing', () => {
  assert.equal(eventOccurrenceKey(log), eventOccurrenceKey({ ...log, blockHash: blockA.toUpperCase().replace('0X', '0x'), transactionHash: txHash.toUpperCase().replace('0X', '0x') }));
});
test('multiple logs from one transaction remain distinct', () => {
  assert.notEqual(eventOccurrenceKey(log), eventOccurrenceKey({ ...log, logIndex: 1 }));
});
test('same transaction at a new block hash has a distinct occurrence identity', () => {
  assert.notEqual(eventOccurrenceKey(log), eventOccurrenceKey({ ...log, blockHash: blockB }));
});
test('supports JSON-RPC hex log index', () => {
  assert.equal(eventOccurrenceKey({ ...log, logIndex: '0x0' }), eventOccurrenceKey(log));
});
test('rejects malformed hashes and chain IDs', () => {
  assert.throws(() => eventOccurrenceKey({ ...log, blockHash: '0x123' }), /blockHash/);
  assert.throws(() => eventOccurrenceKey({ ...log, chainId: 0 }), /chainId/);
});
