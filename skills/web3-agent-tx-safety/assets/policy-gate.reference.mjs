/**
 * Reference policy predicate for a candidate WRITE transaction.
 * It never signs, submits, estimates, or simulates a transaction.
 * The application must compute an intent fingerprint in trusted code and enforce
 * this decision immediately before the independent signer/broadcast boundary.
 */
const ADDRESS_RE = /^0x[0-9a-fA-F]{40}$/;
const SELECTOR_RE = /^0x[0-9a-fA-F]{8}$/;
const DECIMAL_RE = /^(0|[1-9][0-9]*)$/;
const MAX_UINT256 = (1n << 256n) - 1n;

function isUint256String(value) {
  if (typeof value !== 'string' || value.length > 78 || !DECIMAL_RE.test(value)) return false;
  return BigInt(value) <= MAX_UINT256;
}

function deny(reason) {
  return Object.freeze({ allowed: false, reason });
}

export function evaluateWriteTransaction(transaction, policy, context = {}) {
  if (!transaction || typeof transaction !== 'object' || Array.isArray(transaction)) {
    return deny('Transaction must be an object.');
  }
  if (!policy || typeof policy !== 'object' || Array.isArray(policy)) {
    return deny('Policy is missing or invalid.');
  }
  if (!context || typeof context !== 'object' || Array.isArray(context)) {
    return deny('Trusted execution context is missing or invalid.');
  }
  if (policy.version !== 1) return deny('Unsupported policy version.');
  if (policy.mode !== 'approval-gated') return deny('Writes are disabled unless policy mode is approval-gated.');
  if (!Array.isArray(policy.allowedChainIds) || policy.allowedChainIds.length === 0) {
    return deny('No chain is explicitly allowlisted.');
  }
  if (!Array.isArray(policy.allowedContracts) || policy.allowedContracts.length === 0) {
    return deny('No contract is explicitly allowlisted.');
  }

  const { chainId, to, data, valueWei, gasLimit } = transaction;
  if (!Number.isSafeInteger(chainId) || chainId <= 0) return deny('Invalid chain ID.');
  if (!policy.allowedChainIds.includes(chainId)) return deny('Chain is not allowlisted.');
  if (typeof to !== 'string' || !ADDRESS_RE.test(to)) return deny('Destination address is malformed.');
  if (typeof data !== 'string' || !/^0x(?:[0-9a-fA-F]{2}){4,}$/.test(data)) return deny('Calldata must contain at least a 4-byte selector and valid even-length hex bytes.');
  const selector = `0x${data.slice(2, 10)}`; // Derive selector from calldata; never trust a separate model-provided field.
  if (!isUint256String(valueWei)) return deny('Native value must be a valid non-negative uint256 decimal string in wei.');
  if (!isUint256String(gasLimit)) return deny('Gas limit must be a valid non-negative uint256 decimal string.');

  const limits = policy.limits;
  const controls = policy.controls;
  if (!limits || typeof limits !== 'object' || !isUint256String(limits.maxNativeValueWei)) {
    return deny('Native-value limit is missing or invalid.');
  }
  if (!Number.isSafeInteger(limits.maxGasLimit) || limits.maxGasLimit < 0) return deny('Gas limit cap must be a non-negative safe integer.');
  if (!controls || controls.requireSimulation !== true || controls.requireHumanApprovalForWrites !== true) {
    return deny('Simulation and human approval must both be required for writes.');
  }

  const contract = policy.allowedContracts.find((entry) =>
    entry && entry.chainId === chainId && typeof entry.address === 'string' && entry.address.toLowerCase() === to.toLowerCase()
  );
  if (!contract) return deny('Destination contract is not allowlisted on this chain.');
  if (!Array.isArray(contract.allowedSelectors) || !contract.allowedSelectors.some((s) => typeof s === 'string' && s.toLowerCase() === selector.toLowerCase())) {
    return deny('Method selector is not allowlisted for this contract.');
  }

  const value = BigInt(valueWei);
  const maxValue = BigInt(limits.maxNativeValueWei);
  const gas = BigInt(gasLimit);
  const maxGas = BigInt(limits.maxGasLimit);
  if (value > maxValue) return deny('Native value exceeds policy limit.');
  if (maxGas === 0n || gas === 0n || gas > maxGas) return deny('Gas limit is zero or exceeds policy limit.');
  if (context.simulationStatus !== 'passed') return deny('Required simulation has not passed.');

  // The trusted application must derive this fingerprint from canonical transaction
  // fields (including sender/account where material), not accept it from model input.
  // This helper cannot prove the fingerprint function is correct or the approver authentic.
  const intentFingerprint = context.trustedIntentFingerprint;
  const approval = context.humanApproval;
  if (!intentFingerprint || typeof intentFingerprint !== 'string') return deny('Trusted transaction intent fingerprint is missing.');
  if (context.simulationIntentFingerprint !== intentFingerprint) return deny('Simulation is missing or bound to a different transaction intent.');
  if (!approval || approval.approved !== true || approval.intentFingerprint !== intentFingerprint) {
    return deny('Trusted human-approval record is missing or bound to a different transaction intent.');
  }

  return Object.freeze({
    allowed: true,
    reason: 'Policy predicate passed; this is not a signature or transaction submission.',
  });
}
