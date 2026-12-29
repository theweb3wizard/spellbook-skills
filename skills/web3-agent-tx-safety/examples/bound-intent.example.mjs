import {intentFingerprint, evaluateBoundIntent} from '../assets/intent-envelope.reference.mjs';

const target = '0x'+'11'.repeat(20);
const intent = {
  applicationId:'demo-app', requestId:'demo-request-001', type:'eip1559',
  chainId:31337, from:'0x'+'22'.repeat(20), to:target,
  data:'0x12345678', valueWei:'0', gasLimit:'100000', nonce:'0',
  maxFeePerGasWei:'100', maxPriorityFeePerGasWei:'10'
};
const policy = {
  version:1, mode:'approval-gated', allowedChainIds:[31337],
  allowedContracts:[{chainId:31337,address:target,allowedSelectors:['0x12345678']}],
  limits:{maxNativeValueWei:'0',maxGasLimit:100000},
  controls:{requireSimulation:true,requireHumanApprovalForWrites:true}
};
const limits = {policyRevision:'demo-r1',maxFeePerGasWei:'100',maxTotalCostWei:'10000000',
  maxSimulationAgeMs:1000,maxApprovalLifetimeMs:3000};
const fingerprint = intentFingerprint(intent,policy,limits);

// These are fictitious records for an offline demonstration. A production caller
// MUST establish them using independent trusted mechanisms and its own clock.
const context = {nowMs:1000,
  simulation:{status:'passed',fingerprint,observedAtMs:500,blockHash:'0x'+'aa'.repeat(32),canonicalConfirmed:true},
  approval:{id:'fixture-approval',approved:true,fingerprint,simulationBlockHash:'0x'+'aa'.repeat(32),simulationObservedAtMs:500,issuedAtMs:750,expiresAtMs:1200,consumed:false}};
console.log('Original:',evaluateBoundIntent(intent,policy,limits,context));
console.log('Changed nonce:',evaluateBoundIntent({...intent,nonce:'1'},policy,limits,context));
console.log('Expired:',evaluateBoundIntent(intent,policy,limits,{...context,nowMs:1300}));
// No signer, RPC call, asset movement or approval-service assertion is performed.
