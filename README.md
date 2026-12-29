# Spellbook Skills — Web3 engineering workflows for AI coding agents

**Diagnose failed EVM transactions. Verify a deployment's intended state. Test contract invariants. Constrain AI-agent transaction intent. Triage analyzer output. Harden RPC and event pipelines.**

[![MIT License](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![Release status](https://img.shields.io/badge/release-0.2.0--beta.1-6f55c1)](CHANGELOG.md)
[![Agent Skills](https://img.shields.io/badge/format-Agent%20Skills-blue)](https://agentskills.io/)

Spellbook is an open-source collection of six portable, evidence-first Agent Skills by [The Web3 Wizard](https://theweb3wizard.xyz/), an independent AI-native Web3 product studio. Use these skills with compatible coding agents such as Claude Code and Codex. They package repeatable domain workflows, deterministic helpers and local examples, without replacing your existing Foundry, Slither, Viem or application toolchain.

**Status:** public beta (0.2.0-beta.1). The repository includes automated package/helper tests, native Solidity toolchain fixtures and independent local installation checks. These are not live-agent, production, paid-adoption or formal security-audit guarantees. See [validation evidence](docs/validation-results.md) for exact results.

## Start with the problem you have

| Your problem | Installable skill | What you get |
|---|---|---|
| A deployment succeeded but ownership, implementation or configuration could be wrong | [EVM Release Evidence](skills/evm-release-evidence/SKILL.md) | Reviewed manifest, block-bound observation envelope, deterministic comparison and fail-closed CI result |
| A call, send or estimate failed and the actual cause is unclear | [EVM Transaction Failure Diagnoser](skills/evm-tx-failure-diagnoser/SKILL.md) | Evidence-based root-cause worksheet, reproduction plan, candidate fix and regression-test ideas |
| A Solidity contract needs useful stateful tests rather than examples alone | [Foundry Invariant Test Scaffolder](skills/foundry-invariant-scaffold/SKILL.md) | Handler and property scaffolding, native control fixture and demonstrated counterexample |
| An AI agent can propose or trigger wallet/contract actions | [Web3 AI-Agent Transaction Safety](skills/web3-agent-tx-safety/SKILL.md) | Deny-by-default policy, strict intent fingerprint, fee caps, simulation and approval age, negative tests and signer-boundary design |
| Slither returned findings but you need concrete verification evidence | [Slither Finding Verifier](skills/slither-finding-verifier/SKILL.md) | Structured unverified triage worksheet, location metadata and focused verification steps |
| Duplicate events, unreliable RPCs, missed logs or reorgs affect your app | [RPC & Event Reliability Hardener](skills/rpc-event-reliability/SKILL.md) | Failure-mode review, retry/fallback design, reorg/replay checklist and identity tests |

## Try the release evidence checker in 30 seconds

Clone the public default branch, which contains all six skills. Run the following with Python 3.11+; no API keys, wallet or paid service required.

```bash
git clone https://github.com/theweb3wizard/spellbook-skills.git
cd spellbook-skills
python skills/evm-release-evidence/scripts/check_release.py check \
  skills/evm-release-evidence/examples/reviewed-manifest.json \
  skills/evm-release-evidence/examples/observed-match.json
```

Expected result: five consistent checks. Now substitute `observed-owner-drift.json` for `observed-match.json`. The deliberately incorrect owner produces exit code 1 and a blocked report. `observed-partial.json` demonstrates missing evidence: unverified, never assumed correct.

Exit code 0 means the supplied observations match reviewed expectations, **not** that the chain was independently verified or that a release is authorized. These examples are synthetic, not chain data. [Full evidence workflow and schema](skills/evm-release-evidence/SKILL.md).

## Install a skill in your coding agent

Use the open [skills CLI](https://github.com/vercel-labs/skills) with the public repository or a reviewed local checkout. List the six available skills first, then install only a workflow you have reviewed.

```bash
# Discover names first
npx skills add theweb3wizard/spellbook-skills --list

# Review the files, then install only the workflow you need
npx skills add theweb3wizard/spellbook-skills --skill evm-release-evidence -a codex
npx skills add theweb3wizard/spellbook-skills --skill evm-release-evidence -a claude-code
```

**Prefer a reviewed local checkout?** Clone the repository, inspect the chosen skill and pass the local path as the source:

```bash
git clone https://github.com/theweb3wizard/spellbook-skills.git
# Run from your project's root; substitute the real reviewed checkout path.
npx skills add /path/to/spellbook-skills --list
npx skills add /path/to/spellbook-skills --skill evm-release-evidence -a codex --copy
# Or select only the same reviewed skill for Claude Code:
npx skills add /path/to/spellbook-skills --skill evm-release-evidence -a claude-code --copy
```

Copy the entire chosen skill folder when installing manually. Examples and scripts are part of the workflow, not optional decorations. Project-level locations commonly include `.agents/skills/<name>/` and `.claude/skills/<name>/`; confirm your host version. For steps and safety guidance see [installation](docs/installation.md).

Example requests:

- "Use EVM Release Evidence to review this deployment manifest and observation file. Tell me what is missing, without writing to a chain."
- "Use Web3 AI-Agent Transaction Safety to identify how an approval could become stale or be reused before my signer."
- "Use Foundry Invariant Test Scaffolder to prove this invariant detects a known defect, not just passes the happy path."

## How Spellbook fits the ecosystem

- **Foundry and Slither still do the native work.** Spellbook helps frame the problem, create useful tests, demand reproducible evidence, and carry limitations into the report.
- **OpenZeppelin's contracts/tools and Trail of Bits' security skills remain excellent options.** Spellbook is an independent operational workflow collection focused on narrow, testable handoffs for EVM applications; it does not claim to supersede those projects or replace audits.
- **Not a hosted product or another generic prompt library.** Clone it, inspect it, run its deterministic tools locally, adapt its docs and contribute failures that improve future releases.

## Validate

Python 3.11+ and Node 20+:

```bash
python scripts/validate_repo.py
python -m unittest discover -s tests -p 'test_*.py' -v
node --test tests/*.test.mjs
```

For the real Solidity compiler and analyzer fixture gate, install the version-pinned native tools in [native testing guide](docs/native-tools.md), then run:

```bash
python scripts/test_native.py
```

This runs the healthy invariant fixture, requires detection of an intentional accounting mutation, selects a deliberately unsafe Slither control, and tests the JSON through the actual triage CLI. No provider or broadcast is required.

**Trust boundaries:** never paste private keys, seed phrases or authenticated RPC URLs into an agent. Skills and helper verdicts are not a transaction-authorizing boundary. If using the strict EIP-1559 intent reference, authenticate simulation/approval records independently, enforce all fee and token limits, atomically reserve the exact approval before signing, and revalidate the real signer path. [Safety reference](skills/web3-agent-tx-safety/assets/intent-envelope-notes.md).

## FAQ

**Are these skills free?** Yes. Original materials are MIT licensed. Core workflows require no paid API. Optional tools and RPC providers have separate licenses or pricing.

**Do they work with any coding agent?** They use the open Agent Skills format. Tested package installation and native tools are described in [validation](docs/validation-results.md). An installer success does not prove every model follows the instructions.

**Is a passing report a smart contract audit?** No. It is bounded evidence. Independent review, actual tool execution and production threat modeling remain necessary.

**Can Spellbook execute or sign blockchain transactions?** No. The included tools are offline validators, fixtures and reference predicates. The instructions favor read-only diagnosis and require explicit authorization and independent enforcement for any actual write path in your application.

**Who maintains Spellbook?** The Web3 Wizard, an independent Web3 software engineering and AI integration studio. Explore [our product studio](https://theweb3wizard.xyz/), [the Spellbook directory](https://spellbook.theweb3wizard.xyz/skills) and [engineering inquiries](https://www.theweb3wizard.xyz/start). For skill issues, contribute reproducible fixtures through this repository.

## Documentation and contribution

- [Installation and compatibility](docs/installation.md)
- [Native testing and known-bug controls](docs/native-tools.md)
- [Validation evidence and limitations](docs/validation-results.md)
- [Design decisions](docs/research-and-design.md)
- [Evaluation plan and external pilot](docs/evaluation-plan.md)
- [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [Changelog](CHANGELOG.md) · [Machine-readable discovery](llms.txt)

The original skills, helpers and fixtures are released under the [MIT License](LICENSE). Third-party tools and linked documentation retain their own licenses and terms.
