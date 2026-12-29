import test from 'node:test';
import assert from 'node:assert/strict';
import { intentFingerprint, evaluateBoundIntent } from '../skills/web3-agent-tx-safety/assets/intent-envelope.reference.mjs';
const to='0x'+'11'.repeat(20), from='0x'+'22'.repeat(20), data='0x12345678';
const intent={applicationId:'safe-app',requestId:'request-001',type:'eip1559',chainId:1,from,to,data,
  valueWei:'0',gasLimit:'100000',nonce:'7',maxFeePerGasWei:'100',maxPriorityFeePerGasWei:'10'};
const policy={version:1,mode:'approval-gated',allowedChainIds:[1],allowedContracts:[{chainId:1,address:to,allowedSelectors:[data]}],
  limits:{maxNativeValueWei:'0',maxGasLimit:150000},controls:{requireSimulation:true,requireHumanApprovalForWrites:true}};
const limits={policyRevision:'r1',maxFeePerGasWei:'100',maxTotalCostWei:'10000000',maxSimulationAgeMs:1000,maxApprovalLifetimeMs:3000};
const fingerprint=intentFingerprint(intent,policy,limits);
const context={nowMs:1000,simulation:{status:'passed',fingerprint,observedAtMs:500,blockHash:'0x'+'ab'.repeat(32),canonicalConfirmed:true},
  approval:{id:'approval-001',approved:true,fingerprint,simulationBlockHash:'0x'+'ab'.repeat(32),simulationObservedAtMs:500,issuedAtMs:700,expiresAtMs:1200,consumed:false}};
const check=(i=intent,p=policy,l=limits,c=context)=>evaluateBoundIntent(i,p,l,c);
test('fully bound reference predicate passes; exposes reservation ID, not execution',()=>{
  const r=check(); assert.equal(r.allowed,true);assert.equal(r.approvalId,'approval-001');assert.match(r.fingerprint,/^[0-9a-f]{64}$/);
});
for (const [field,value] of Object.entries({requestId:'request-002',applicationId:'other-app',chainId:2,
  from:'0x'+'33'.repeat(20),to:'0x'+'44'.repeat(20),data:'0x1234567800',nonce:'8',
  gasLimit:'99999',maxFeePerGasWei:'99',maxPriorityFeePerGasWei:'9',valueWei:'1'})) {
  test('mutation rejects: '+field,()=>assert.equal(check({...intent,[field]:value}).allowed,false));
}
test('unknown transaction fields and alternate types are unsupported',()=>{
  assert.equal(check({...intent,accessList:[]}).allowed,false);
  assert.equal(check({...intent,type:'eip7702'}).allowed,false);
  assert.equal(check({...intent,authorizationList:[]}).allowed,false);
});
test('policy revision and policy edits invalidate approval',()=>{
  assert.equal(check(intent,policy,{...limits,policyRevision:'r2'}).allowed,false);
  assert.equal(check(intent,{...policy,limits:{...policy.limits,maxGasLimit:150001}}).allowed,false);
});
test('malformed unrelated policy entry fails closed',()=>{
  assert.equal(check(intent,{...policy,allowedContracts:[...policy.allowedContracts,null]}).allowed,false);
  assert.equal(check(intent,{...policy,allowedContracts:[...policy.allowedContracts,policy.allowedContracts[0]]}).allowed,false);
  assert.equal(check(intent,{...policy,allowedChainIds:[1,1]}).allowed,false);
});
test('fresh binding cannot override fee cap',()=>{
  const i={...intent,maxFeePerGasWei:'101'}; const f=intentFingerprint(i,policy,limits);
  assert.equal(check(i,policy,limits,{...context,simulation:{...context.simulation,fingerprint:f},approval:{...context.approval,fingerprint:f}}).allowed,false);
});
test('fresh binding cannot override maximum native cost',()=>{
  const i={...intent,gasLimit:'100001'}; const f=intentFingerprint(i,policy,limits);
  assert.equal(check(i,policy,limits,{...context,simulation:{...context.simulation,fingerprint:f},approval:{...context.approval,fingerprint:f}}).allowed,false);
});
test('simulation stale, future or not independently canonical all deny',()=>{
  for (const change of [{observedAtMs:1001},{observedAtMs:0,status:'failed'},{canonicalConfirmed:false},{blockHash:'0x'+'0'.repeat(64)}]) {
    assert.equal(check(intent,policy,limits,{...context,simulation:{...context.simulation,...change}}).allowed,false);
  }
  assert.equal(check(intent,policy,limits,{...context,nowMs:1600,approval:{...context.approval,expiresAtMs:2000}}).allowed,false);
});
test('approval expired, consumed, predates simulation, future or too long all deny',()=>{
  for (const change of [{expiresAtMs:1000},{consumed:true},{issuedAtMs:499},{issuedAtMs:1001},{expiresAtMs:4000},{approved:false}]) {
    assert.equal(check(intent,policy,limits,{...context,approval:{...context.approval,...change}}).allowed,false);
  }
});
test('computed intent handles hex case uniformly; malformed values reject',()=>{
  const i={...intent,data:'0x12345678',to:'0x'+to.slice(2).toUpperCase()};
  assert.equal(intentFingerprint(i,policy,limits),fingerprint);
  for (const value of ['01','1e9','-1',(2n**256n).toString()]) assert.equal(check({...intent,nonce:value}).allowed,false);
});
test('model-provided generic approval or extra context fields cannot pass',()=>{
  assert.equal(check(intent,policy,limits,{approved:true}).allowed,false);
  assert.equal(check(intent,policy,limits,{...context,fingerprint}).allowed,false);
});
test('trailing newline and sparse arrays are rejected',()=>{
  for (const key of ['applicationId','from','to','nonce','data']) {
    const i={...intent,[key]:intent[key]+'\n'};
    assert.throws(()=>intentFingerprint(i,policy,limits),TypeError);
  }
  const chainIds=[1,,];
  assert.equal(check(intent,{...policy,allowedChainIds:chainIds}).allowed,false);
  const selectors=[data,,];
  assert.equal(check(intent,{...policy,allowedContracts:[{...policy.allowedContracts[0],allowedSelectors:selectors}]}).allowed,false);
});
test('approval cannot be substituted across simulation blocks or observation timestamps',()=>{
  for(const change of [{blockHash:'0x'+'bc'.repeat(32)},{observedAtMs:499}]){
    assert.equal(check(intent,policy,limits,{...context,simulation:{...context.simulation,...change}}).allowed,false);
  }
});
