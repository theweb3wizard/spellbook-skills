/**
 * Strict offline intent-binding example for EIP-1559 contract calls only.
 * No signing, RPC, approval authentication, persistent reservation or execution.
 * The caller MUST create application/request IDs, records, policy and the clock
 * at trusted boundaries, and atomically consume approval IDs before signing.
 */
import { createHash } from 'node:crypto';
import { evaluateWriteTransaction } from './policy-gate.reference.mjs';

const MAX_UINT256 = (1n << 256n) - 1n;
const ADDRESS = /^0x[0-9a-fA-F]{40}(?![\s\S])/;
const WORD = /^0x[0-9a-fA-F]{64}(?![\s\S])/;
const SELECTOR = /^0x[0-9a-fA-F]{8}(?![\s\S])/;
const DATA = /^0x(?:[0-9a-fA-F]{2}){4,8192}(?![\s\S])/;
const ID = /^[a-zA-Z0-9][a-zA-Z0-9_.:-]{0,127}(?![\s\S])/;

function exactObject(value, keys) {
  if (!value || typeof value !== 'object' || Array.isArray(value)) return false;
  const proto = Object.getPrototypeOf(value);
  if (proto !== Object.prototype && proto !== null) return false;
  const descriptors = Object.getOwnPropertyDescriptors(value);
  return Reflect.ownKeys(descriptors).length === keys.length &&
    keys.every(key => Object.hasOwn(descriptors, key) && 'value' in descriptors[key] && descriptors[key].enumerable);
}
function uint(value) {
  return typeof value === 'string' && /^(0|[1-9][0-9]{0,77})(?![\s\S])/.test(value) && BigInt(value) <= MAX_UINT256;
}
function denseArray(value) {
  if (!Array.isArray(value) || Object.getPrototypeOf(value) !== Array.prototype || !value.length || value.length > 200) return false;
  const keys = Object.keys(value);
  return keys.length === value.length && keys.every((key,i)=>key === String(i) &&
    Object.hasOwn(Object.getOwnPropertyDescriptor(value,key),'value'));
}
function positiveChain(value) {
  return Number.isSafeInteger(value) && value > 0;
}
function address(value) {
  return typeof value === 'string' && ADDRESS.test(value) && value !== '0x'+'0'.repeat(40);
}
function identifier(value) { return typeof value === 'string' && ID.test(value); }
function ms(value) { return Number.isSafeInteger(value) && value >= 0; }
function hash(value) {
  // Each call site builds a fixed-order array of validated primitives; no arbitrary JSON objects.
  return createHash('sha256').update(JSON.stringify(value), 'utf8').digest('hex');
}
function policyShape(policy) {
  if (!exactObject(policy, ['version','mode','allowedChainIds','allowedContracts','limits','controls']) ||
      policy.version !== 1 || policy.mode !== 'approval-gated' ||
      !denseArray(policy.allowedChainIds) ||
      !policy.allowedChainIds.every(positiveChain) || new Set(policy.allowedChainIds).size !== policy.allowedChainIds.length ||
      !denseArray(policy.allowedContracts) ||
      !exactObject(policy.limits, ['maxNativeValueWei','maxGasLimit']) || !uint(policy.limits.maxNativeValueWei) ||
      !Number.isSafeInteger(policy.limits.maxGasLimit) || policy.limits.maxGasLimit <= 0 ||
      !exactObject(policy.controls, ['requireSimulation','requireHumanApprovalForWrites']) ||
      policy.controls.requireSimulation !== true || policy.controls.requireHumanApprovalForWrites !== true) return null;
  const contracts = [];
  const seen = new Set();
  for (const item of policy.allowedContracts) {
    if (!exactObject(item, ['chainId','address','allowedSelectors']) ||
        !policy.allowedChainIds.includes(item.chainId) || !address(item.address) ||
        !denseArray(item.allowedSelectors) ||
        !item.allowedSelectors.every(v => typeof v === 'string' && SELECTOR.test(v))) return null;
    const target = item.address.toLowerCase();
    const selectors = item.allowedSelectors.map(s => s.toLowerCase());
    if (new Set(selectors).size !== selectors.length || seen.has(item.chainId+':'+target)) return null;
    seen.add(item.chainId+':'+target);
    contracts.push([item.chainId,target,selectors]);
  }
  return [policy.version, policy.mode, policy.allowedChainIds, contracts, policy.limits.maxNativeValueWei,
    policy.limits.maxGasLimit, true, true];
}
function intentShape(intent) {
  if (!exactObject(intent, ['applicationId','requestId','type','chainId','from','to','data','valueWei','gasLimit','nonce',
      'maxFeePerGasWei','maxPriorityFeePerGasWei']) || !identifier(intent.applicationId) || !identifier(intent.requestId) ||
      intent.type !== 'eip1559' || !positiveChain(intent.chainId) || !address(intent.from) || !address(intent.to) ||
      typeof intent.data !== 'string' || !DATA.test(intent.data) ||
      !['valueWei','gasLimit','nonce','maxFeePerGasWei','maxPriorityFeePerGasWei'].every(k => uint(intent[k])) ||
      BigInt(intent.gasLimit) === 0n || BigInt(intent.nonce) > (1n << 64n) - 1n || BigInt(intent.maxFeePerGasWei) === 0n ||
      BigInt(intent.maxPriorityFeePerGasWei) > BigInt(intent.maxFeePerGasWei)) return null;
  return [intent.applicationId,intent.requestId,intent.type,intent.chainId,intent.from.toLowerCase(),intent.to.toLowerCase(),
    intent.data.toLowerCase(),intent.valueWei,intent.gasLimit,intent.nonce,intent.maxFeePerGasWei,intent.maxPriorityFeePerGasWei];
}
function limitsShape(limits) {
  if (!exactObject(limits, ['policyRevision','maxFeePerGasWei','maxTotalCostWei','maxSimulationAgeMs','maxApprovalLifetimeMs']) ||
      !identifier(limits.policyRevision) || !uint(limits.maxFeePerGasWei) || !uint(limits.maxTotalCostWei) ||
      !Number.isSafeInteger(limits.maxSimulationAgeMs) || limits.maxSimulationAgeMs < 1 || limits.maxSimulationAgeMs > 600_000 ||
      !Number.isSafeInteger(limits.maxApprovalLifetimeMs) || limits.maxApprovalLifetimeMs < 1 || limits.maxApprovalLifetimeMs > 3_600_000) return null;
  return [limits.policyRevision,limits.maxFeePerGasWei,limits.maxTotalCostWei,limits.maxSimulationAgeMs,limits.maxApprovalLifetimeMs];
}

/** Deterministic binding for one exact request and reviewed policy (throws on unsupported shape). */
export function intentFingerprint(intent, policy, limits) {
  const i = intentShape(intent), p = policyShape(policy), l = limitsShape(limits);
  if (!i || !p || !l) throw new TypeError('Invalid intent, policy or trust-boundary limits.');
  return hash(['spellbook-intent-envelope-v1',i,p,l]);
}

const deny = reason => Object.freeze({allowed:false,reason});

/** Requires a context that came from the trusted application, never from the model. */
export function evaluateBoundIntent(intent, policy, limits, context) {
  try {
    const fingerprint = intentFingerprint(intent,policy,limits);
    if (BigInt(intent.maxFeePerGasWei) > BigInt(limits.maxFeePerGasWei) ||
        BigInt(intent.valueWei) + BigInt(intent.gasLimit)*BigInt(intent.maxFeePerGasWei) > BigInt(limits.maxTotalCostWei)) {
      return deny('Maximum fee or total native cost exceeds the trusted cap.');
    }
    if (!exactObject(context,['nowMs','simulation','approval']) || !ms(context.nowMs)) return deny('Invalid trusted context.');
    const {nowMs,simulation:s,approval:a} = context;
    if (!exactObject(s,['status','fingerprint','observedAtMs','blockHash','canonicalConfirmed']) ||
        s.status !== 'passed' || s.fingerprint !== fingerprint || !ms(s.observedAtMs) ||
        s.observedAtMs > nowMs || nowMs-s.observedAtMs > limits.maxSimulationAgeMs ||
        typeof s.blockHash !== 'string' || !WORD.test(s.blockHash) || s.blockHash === '0x'+'0'.repeat(64) ||
        s.canonicalConfirmed !== true) return deny('Simulation is stale, unbound or not confirmed canonical.');
    if (!exactObject(a,['id','approved','fingerprint','simulationBlockHash','simulationObservedAtMs','issuedAtMs','expiresAtMs','consumed']) ||
        !identifier(a.id) || a.approved !== true || a.fingerprint !== fingerprint ||
        a.simulationBlockHash !== s.blockHash || a.simulationObservedAtMs !== s.observedAtMs ||
        !ms(a.issuedAtMs) || !ms(a.expiresAtMs) || a.issuedAtMs < s.observedAtMs || a.issuedAtMs > nowMs ||
        a.expiresAtMs <= nowMs || a.expiresAtMs-a.issuedAtMs > limits.maxApprovalLifetimeMs ||
        a.consumed !== false) return deny('Approval is absent, expired, consumed, unbound or precedes the simulation.');
    const result = evaluateWriteTransaction(intent,policy,{
      trustedIntentFingerprint:fingerprint,simulationStatus:'passed',simulationIntentFingerprint:fingerprint,
      humanApproval:{approved:true,intentFingerprint:fingerprint}
    });
    if (!result.allowed) return deny(result.reason);
    return Object.freeze({allowed:true, fingerprint, approvalId:a.id,
      reason:'Predicate passed. Atomically reserve this approval and revalidate at the signing boundary; this is not authorization or execution.'});
  } catch {
    return deny('Invalid or unsupported intent, policy or context.');
  }
}
