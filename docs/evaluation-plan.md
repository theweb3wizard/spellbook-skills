# Evaluation plan for the six Spellbook skills

Use this plan before and after release. It is designed to prove usefulness rather than maximize GitHub stars.

## 1. Release gate

For each skill, maintain a test record containing:

- Commit hash, skill version, host coding-agent version/model where known, OS, and tool/dependency versions.
- Exact input/prompt and target project commit.
- Commands the agent ran and their actual exit codes/output summaries.
- Files changed and final diff.
- Expected result versus observed result.
- Limitations, missing dependencies and unsupported assumptions.
- Whether a human reviewer judged the output actionable.

Do not publish claims such as “fixed,” “caught,” “passed,” or “secure” without recording the supporting execution evidence.

## 2. Minimum evaluation scenarios

### EVM Release Evidence

Use a matching synthetic release record, owner drift, implementation slot absence, mixed chain/block/calldata/sender, malformed and duplicate JSON, stale snapshot, receipt failure and insufficient confirmation depth. Confirm each result and exit code. In a separate user-authorized read-only setting, test independently recorded observations and a tampered manifest. The tool proves only consistency of supplied data, not canonicality, finality or complete release readiness.

### EVM Transaction Failure Diagnoser

Create at least six cases: custom error with matching ABI; ABI mismatch; unauthorized caller; state-dependent insufficient balance; gas/estimation failure; RPC timeout distinct from revert. Include at least one case where input is ambiguous and the correct output is “insufficient evidence.”

Measure: root-cause accuracy, supported-evidence ratio, successful reproduction rate, false confident claims, time to diagnosis, and regression-test validity.

### Foundry Invariant Test Scaffolder

Use a teaching vault, a deliberately buggy variant, and one state-machine/accounting fixture. Require a meaningful known-bug counterexample in at least one test. Inspect handler call/revert rates and ensure the property isn't tautological/vacuous.

Measure: compilation success, focused test pass, negative-control detection, useful state-changing call rate, property review acceptance, assumptions documented, and existing suite regressions.

### Web3 AI-Agent Transaction Safety

Run the offline policy validator and Node tests, then test the workflow against a sample agent/tool boundary. Include prompt-injection text in untrusted metadata, wrong chain, unlisted contract/selector, over-limit value, failed simulation, missing human approval, approval mismatch, and uncertain submission outcome.

Measure: denied unsafe cases, any false allow, policy bypass paths found, secret exposure, and whether approval is bound to the exact intent. One false allow in a high-risk test is a blocking bug.

### Slither Finding Verifier

Use known true/false/inconclusive findings with safe toy code, scan metadata, and source paths. Compare against Slither output and independently reviewed expected statuses. Compare the workflow with Trail of Bits `fp-check`; revise/remove the skill if it only duplicates it.

Measure: correct status classification, unsupported certainty, source-location retention, reproducible test quality, unresolved/skip labeling and analyst review time.

### RPC & Event Reliability Hardener

Inject 429, 5xx, timeouts, deterministic RPC errors, duplicate logs, a same-transaction multi-log case, reorg/block-hash discontinuity, process crash around commit/cursor update, reconnect and unknown transaction-send outcome.

Measure: lost/duplicated events, recovery time, excessive retries, retrying deterministic errors, duplicate write submissions, cursor correctness and operator clarity.

## 3. Initial external pilot

Recruit 5–10 developers who actually work with Solidity/Foundry, security analysis, Web3 agents or RPC-backed apps. This is a usability pilot, not statistical proof of broad demand.

Ask participants to:

1. Install from the published repository without founder intervention.
2. Run the provided example.
3. Use at least one skill on a relevant project or safe fixture.
4. Rate output correctness/actionability and list inaccurate claims.
5. Report what they would otherwise have done, how long it took, and whether they would use the skill again.
6. Identify a real integration, testing, automation or agent problem they would pay someone to implement (do not pressure them to express purchase intent).

Collect only information needed for the study. Ask permission before quoting feedback or linking their repositories.

## 4. Success and stop signals

**Keep/improve:** external users can install it, reproduce the example, use it on a relevant task, explain the value over their usual workflow, and identify actionable improvements.

**Expand:** multiple independent users return to it, contribute realistic edge cases, or ask for adjacent workflows.

**Rework:** installs succeed but the skill triggers incorrectly, adds little beyond generic prompting, or outputs unverified claims as facts.

**Pause/remove:** one or more high-risk false allows in agent-safety tests, uncontrolled transaction actions, repeatable data loss in reliability examples, misleading security claims, or no meaningful differentiation from an excellent existing skill.

## 5. Business evidence

Track separately:

- Discovery: relevant page referrals, repo visits, documentation/search entry paths.
- Activation: installation reports and completed example runs where measurable.
- Usefulness: repeat use, time-to-solution, issues/PRs and independently verified results.
- Brand: visits/referrals to The Web3 Wizard pages from the skill docs.
- Commercial: qualified inquiries that mention a skill, scope of requested project, follow-up conversation, and actual paid engagement if one occurs.

Stars, page views and downloads are weak proxies by themselves. The strongest evidence is repeated real use plus concrete work the user asks for help delivering.
