import test from 'node:test';
import assert from 'node:assert/strict';
import { evaluateWriteTransaction } from '../skills/web3-agent-tx-safety/assets/policy-gate.reference.mjs';

const address = '0x1111111111111111111111111111111111111111';
const selector = '0x12345678';
const fingerprint = 'trusted-fingerprint-001';
const policy = {
  version: 1,
  mode: 'approval-gated',
  allowedChainIds: [1],
  allowedContracts: [{ chainId: 1, address, allowedSelectors: [selector] }],
  limits: { maxNativeValueWei: '0', maxGasLimit: 300000 },
  controls: { requireSimulation: true, requireHumanApprovalForWrites: true },
};
const tx = { chainId: 1, to: address, data: selector, valueWei: '0', gasLimit: '150000' };
const goodContext = { simulationStatus: 'passed', simulationIntentFingerprint: fingerprint, trustedIntentFingerprint: fingerprint, humanApproval: { approved: true, intentFingerprint: fingerprint } };

function withChanges(base, changes) { return { ...base, ...changes }; }

test('allows only a fully checked matching approval-gated candidate', () => {
  assert.equal(evaluateWriteTransaction(tx, policy, goodContext).allowed, true);
});
test('read-only policy always denies writes', () => {
  assert.equal(evaluateWriteTransaction(tx, { ...policy, mode: 'read-only' }, goodContext).allowed, false);
});
test('denies an unapproved chain', () => {
  assert.match(evaluateWriteTransaction(withChanges(tx, { chainId: 10 }), policy, goodContext).reason, /Chain/);
});
test('denies an unlisted contract', () => {
  assert.match(evaluateWriteTransaction(withChanges(tx, { to: '0x2222222222222222222222222222222222222222' }), policy, goodContext).reason, /not allowlisted/);
});
test('denies an unlisted selector', () => {
  assert.match(evaluateWriteTransaction(withChanges(tx, { data: '0xa9059cbb' }), policy, goodContext).reason, /selector/);
});
test('denies value above the configured limit', () => {
  assert.match(evaluateWriteTransaction(withChanges(tx, { valueWei: '1' }), policy, goodContext).reason, /exceeds/);
});
test('denies malformed and negative values', () => {
  assert.equal(evaluateWriteTransaction(withChanges(tx, { valueWei: '-1' }), policy, goodContext).allowed, false);
  assert.equal(evaluateWriteTransaction(withChanges(tx, { valueWei: '1e9' }), policy, goodContext).allowed, false);
  assert.equal(evaluateWriteTransaction(withChanges(tx, { valueWei: '9'.repeat(79) }), policy, goodContext).allowed, false);
});
test('denies missing or failed simulation', () => {
  assert.equal(evaluateWriteTransaction(tx, policy, { ...goodContext, simulationStatus: 'unavailable' }).allowed, false);
});
test('denies missing approval', () => {
  assert.equal(evaluateWriteTransaction(tx, policy, { simulationStatus: 'passed' }).allowed, false);
});
test('denies simulation bound to a different intent', () => {
  const context = { ...goodContext, simulationIntentFingerprint: 'different' };
  assert.equal(evaluateWriteTransaction(tx, policy, context).allowed, false);
});
test('denies approval bound to a different intent', () => {
  const context = { ...goodContext, humanApproval: { approved: true, intentFingerprint: 'different' } };
  assert.equal(evaluateWriteTransaction(tx, policy, context).allowed, false);
});
test('denies gas limit above cap and zero gas', () => {
  assert.equal(evaluateWriteTransaction(withChanges(tx, { gasLimit: '300001' }), policy, goodContext).allowed, false);
  assert.equal(evaluateWriteTransaction(withChanges(tx, { gasLimit: '0' }), policy, goodContext).allowed, false);
});
test('fails closed on missing policy', () => {
  assert.equal(evaluateWriteTransaction(tx, null, goodContext).allowed, false);
});
test('fails closed on malformed execution context', () => {
  assert.equal(evaluateWriteTransaction(tx, policy, null).allowed, false);
});
test('derives selector from calldata instead of trusting a separate selector field', () => {
  const txWithUntrustedSelector = { ...tx, selector: '0xa9059cbb' };
  assert.equal(evaluateWriteTransaction(txWithUntrustedSelector, policy, goodContext).allowed, true);
});
test('denies calldata without a full four-byte selector', () => {
  assert.equal(evaluateWriteTransaction(withChanges(tx, { data: '0x1234' }), policy, goodContext).allowed, false);
});
