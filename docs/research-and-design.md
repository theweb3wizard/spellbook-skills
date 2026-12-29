# Research notes and design rationale

This document explains why the beta Spellbook collection focuses on six workflows. It separates public-source evidence from product strategy and from hypotheses that still need user validation.

## What the public evidence supports

### Solidity developers report real debugging and testing friction

The Solidity team's [2025 Developer Survey results, published 15 April 2026](https://www.soliditylang.org/blog/2026/04/15/solidity-developer-survey-2025-results/) report 1,095 usable responses from 87 countries. The survey page reports Foundry as the primary framework for 57% of respondents who answered that question; stack-too-deep at 47%, bytecode-size limits at 33%, and debugging at 33% as recurring issues; 61% using AI for testing; and 45% reporting some distrust of AI-generated output. The survey was distributed through Solidity community channels and social media, and per-question respondent counts vary. It is useful evidence about this developer community, not a representative census of all Web3 builders and not direct evidence that users will install Spellbook.

**Product implication:** prioritize concrete debugging and test-generation workflows that show reproducible results and make uncertainty visible.

### Foundry invariants require meaningful modeling

The [official Foundry invariant-testing documentation](https://getfoundry.sh/forge/invariant-testing) covers target contracts/selectors and related configuration. The [Trail of Bits property-based testing skill](https://github.com/trailofbits/skills/blob/main/plugins/property-based-testing/skills/property-based-testing/SKILL.md) already includes Solidity invariant testing via Echidna or Medusa, and Pashov publishes [Fizz fuzz-suite generation](https://github.com/pashov/skills). These are strong adjacent solutions.

**Differentiation decision:** Spellbook must emphasize project-aware handler/scaffolding design, ghost-model cautions, call/revert quality, and a reproducible “known-bad example must fail” check. The product should not claim that no existing skill generates fuzz/invariant suites.

### Static finding verification is already a developed workflow

Trail of Bits' [`fp-check` skill](https://github.com/trailofbits/skills/blob/main/plugins/fp-check/skills/fp-check/SKILL.md) explicitly focuses on verifying suspected findings and has associated verification references. This overlaps substantially with the proposed Slither skill.

**Differentiation decision:** this skill is a focused Slither-output-to-triage workflow including normalized metadata, source-location preservation, project/toolchain provenance and a reproducible test requirement. Its helper script only formats analyzer output; it does not decide truth. Before promoting this as a differentiator, compare it directly with `fp-check` on a public fixture and be willing to revise or drop it if the new workflow adds little value.

### Upgrade-safety and common security workflows already have credible alternatives

OpenZeppelin's [`upgrade-solidity-contracts` skill](https://github.com/OpenZeppelin/openzeppelin-skills/blob/main/skills/upgrade-solidity-contracts/SKILL.md) covers proxy patterns, initializer rules and storage-layout concerns. The beta's release evidence workflow is intentionally narrower: it checks explicitly reviewed post-deployment expectations against supplied snapshot-bound values, using [EIP-1898](https://eips.ethereum.org/EIPS/eip-1898) for collection guidance and architecture-specific checks such as [EIP-1967](https://eips.ethereum.org/EIPS/eip-1967). It does not claim comprehensive upgrade safety, on-chain proofs or a new deployment platform. Its differentiator is a portable reviewed handoff and deterministic failure conditions, which still need external developer validation.

### RPC fallback exists, but reliability needs a complete data-processing design

Viem's [fallback transport documentation](https://viem.sh/docs/clients/transports/fallback) covers fallback transports, retry options and provider ranking. The actual need is larger than choosing a fallback transport: event ingestion must handle persistence, duplicate log delivery, reconnect backfill, canonical block state, and reorganization/replay. The [Foundry `cast run` reference](https://getfoundry.sh/cast/reference/run) illustrates the usefulness and limits of tool-assisted transaction tracing.

**Product implication:** the RPC skill guides the whole workflow and test plan. It should not merely wrap a library call or indiscriminately retry all errors.

## The six skills and what remains unproven

| Skill | Evidence-backed problem | Strategic hypothesis still to validate |
|---|---|---|
| EVM Release Evidence | Deployment and upgrade verification require independent observations and correct snapshot identity | Reviewed portable manifest + deterministic CI comparison helps engineers avoid false certainty and repeated release handoff work |
| EVM Transaction Failure Diagnoser | Debugging is a recurring pain point; existing transaction/trace tools can provide evidence | Developers prefer a packaged agent workflow over generic prompting plus current docs/tools |
| Foundry Invariant Test Scaffolder | Foundry is broadly used in survey respondents; stateful invariant test setup is nontrivial | Generated handlers/properties improve meaningful testing vs existing property-testing skills |
| Web3 AI-Agent Transaction Safety | Unsafe authority boundaries are a serious design risk whenever an agent can influence writes | Enough teams are building such systems now to drive near-term installs/leads |
| Slither Finding Verifier | Static-analysis findings require contextual interpretation; existing false-positive workflows exist | A Slither-specific report/test bridge adds enough value beyond `fp-check` to merit a slot |
| RPC & Event Reliability Hardener | Provider failures, duplicate logs and reorgs are real implementation failure modes; Viem supports fallback mechanics | A focused skill meaningfully reduces real integration time compared with established libraries and docs |

Demand for the exact skills, install-to-use conversion, and conversion to paid work are not established by the cited public sources. Validate them with external developers.

## Design references

- [Agent Skills specification](https://github.com/agentskills/agentskills/blob/main/docs/specification.mdx)
- [Solidity Developer Survey 2025 results](https://www.soliditylang.org/blog/2026/04/15/solidity-developer-survey-2025-results/)
- [Foundry invariant testing](https://getfoundry.sh/forge/invariant-testing)
- [Foundry `cast run`](https://getfoundry.sh/cast/reference/run)
- [Trail of Bits property-based testing skill](https://github.com/trailofbits/skills/blob/main/plugins/property-based-testing/skills/property-based-testing/SKILL.md)
- [Trail of Bits `fp-check`](https://github.com/trailofbits/skills/blob/main/plugins/fp-check/skills/fp-check/SKILL.md)
- [Pashov skills](https://github.com/pashov/skills)
- [OpenZeppelin upgrade skill](https://github.com/OpenZeppelin/openzeppelin-skills/blob/main/skills/upgrade-solidity-contracts/SKILL.md)
- [Slither JSON output format](https://github.com/crytic/slither/wiki/JSON-output)
- [Viem fallback transport](https://viem.sh/docs/clients/transports/fallback)
