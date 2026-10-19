import { evaluateWriteTransaction } from '../assets/policy-gate.reference.mjs';

// Illustrative only: real applications must compute the fingerprint from a
// canonical normalized transaction in trusted code and authenticate approvers.
const intentFingerprint = 'example-fingerprint-from-trusted-app';
const policy = {
  version: 1,
  mode: 'approval-gated',
  allowedChainIds: [1],
  allowedContracts: [{
    chainId: 1,
    address: '0x1111111111111111111111111111111111111111',
    allowedSelectors: ['0x12345678'],
  }],
  limits: { maxNativeValueWei: '0', maxGasLimit: 300000 },
  controls: { requireSimulation: true, requireHumanApprovalForWrites: true },
};
const transaction = {
  chainId: 1,
  to: '0x1111111111111111111111111111111111111111',
  data: '0x12345678',
  valueWei: '0',
  gasLimit: '150000',
};
const context = {
  simulationStatus: 'passed',
  simulationIntentFingerprint: intentFingerprint,
  trustedIntentFingerprint: intentFingerprint,
  humanApproval: { approved: true, intentFingerprint },
};

const decision = evaluateWriteTransaction(transaction, policy, context);
console.log(decision);
// IMPORTANT: a successful decision is only one input to a real authorization
// architecture. This example does not sign or broadcast the transaction.
