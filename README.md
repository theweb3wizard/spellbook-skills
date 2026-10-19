# Spellbook Skills by The Web3 Wizard

**Five focused, testable workflows for AI coding agents building and operating Web3 software.**

Spellbook is an open-source skill collection from [The Web3 Wizard](https://theweb3wizard.xyz/), an AI-native Web3 product studio. These skills help coding agents approach recurring EVM development tasks with repeatable steps, evidence-first reasoning, and validation—not just longer prompts.

> **Status:** initial public release candidate (`0.1.0`). The repository includes automated package/helper tests and reproducible examples. Native Foundry and Slither integration checks must be run in an environment where those tools and project dependencies are installed; see [Validation](#validation-and-limitations). Do not describe a skill as battle-tested in production until external projects have evaluated it.

## The five skills

| Skill | Best for | What it produces |
|---|---|---|
| [EVM Transaction Failure Diagnoser](skills/evm-tx-failure-diagnoser/SKILL.md) | Reverts, failed calls, confusing traces, gas/nonce/ABI/state issues | Evidence-based diagnosis, reproduction plan, candidate fix and regression-test ideas |
| [Foundry Invariant Test Scaffolder](skills/foundry-invariant-scaffold/SKILL.md) | Solidity projects that need meaningful stateful property/invariant tests | Handler and invariant-test scaffolding, explicit properties, configured runs and validation notes |
| [Web3 AI-Agent Transaction Safety](skills/web3-agent-tx-safety/SKILL.md) | Agents that read from chains or propose/execute transactions | Threat model, deny-by-default policy, approval/simulation gates and negative tests |
| [Slither Finding Verifier](skills/slither-finding-verifier/SKILL.md) | Teams that already have Slither/static-analysis findings | Structured triage worksheet, evidence requirements and optional reproducible tests |
| [RPC & Event Reliability Hardener](skills/rpc-event-reliability/SKILL.md) | RPC integrations, log ingestion and event-driven backends | Failure-mode review, safer retry/fallback design, reorg/replay plan and tests |

## Quick start

### Install using a compatible skills installer

After this repository is published to GitHub, a compatible installer such as the `skills` CLI can install skills from the repository. Verify the command against your actual GitHub owner/repository and the installer's current documentation before publishing it on your website:

```bash
# List the available Spellbook skills before installing
npx skills add theweb3wizard/spellbook-skills --list

# Install one chosen skill for Claude Code
npx skills add theweb3wizard/spellbook-skills --skill evm-tx-failure-diagnoser -a claude-code

# Install all five for Claude Code (the installer can prompt for confirmation)
npx skills add theweb3wizard/spellbook-skills --skill '*' -a claude-code
```

Replace `OWNER` with your actual GitHub username or organization. The `skills` CLI supports repository sources, selecting skill names, and choosing agent targets; verify the [current CLI reference](https://github.com/vercel-labs/skills) before publishing exact commands on the website, because flags and supported hosts can change.

### Manual installation

Copy the **whole directory** for the skill you want into the skill location supported by your coding agent. Do not copy only `SKILL.md` if the skill includes `scripts/`, `references/`, `assets/`, or examples.

Common project-level locations include `.claude/skills/<skill-name>/` for Claude Code and `.agents/skills/<skill-name>/` for Codex-compatible Agent Skills workflows. Verify the current host documentation because discovery locations and supported metadata can differ by host/version.

Each skill should be able to explain its prerequisites before making changes. None requires a paid API to follow its core workflow. Live RPC lookups, chain traces, or optional scanner executions require user-provided configuration and locally installed tools.

## Design principles

1. **Evidence before conclusions.** Distinguish observed facts, hypotheses, and unverified findings.
2. **No fabricated validation.** A generated test file is not a passing test; a passing test is not proof of security.
3. **Small and reversible.** Inspect before editing. Keep changes scoped. Avoid destructive commands and deployments unless explicitly authorized.
4. **No secret handling.** Never ask for private keys, seed phrases, signing credentials, or raw secret files. Avoid printing environment variables or authenticated RPC URLs.
5. **Prefer established tools.** Integrate existing Foundry, Slither, and Viem capabilities rather than recreating their core functionality.
6. **Respect project conventions.** Check installed versions and docs before emitting version-specific code.
7. **Fail visibly.** Report missing dependencies, failed commands, unsupported assumptions, and incomplete analysis.
8. **Keep skills focused.** Skills teach a repeatable workflow; they are not a claim that a standalone hosted agent or complete security platform has been delivered.

## Repository layout

```text
spellbook-skills/
├── skills/                  # Five installable Agent Skills
├── scripts/                 # Repository validation
├── tests/                   # Dependency-free automated tests
├── docs/                    # Research notes, evaluation, installation
├── website-integration/     # React section + scoped CSS + page copy
└── .github/workflows/       # CI for package/helper checks
```

## Validate this repository

Requirements for the dependency-free checks: Python 3.11+ and Node.js 20+.

```bash
python scripts/validate_repo.py
python -m unittest discover -s tests -p 'test_*.py' -v
node --test tests/*.test.mjs
```

If using the Foundry example, follow its README to install Forge and `forge-std`, then run `forge test` in that example directory. If using the Slither integration, install Slither and run it against your own project; the provided converter can be tested offline with the included fixture.

### Validation and limitations

- The root validator checks skill names/frontmatter, expected files, and release-critical conventions.
- Unit tests exercise the policy validator, transaction-policy decision helper, Slither JSON parser, and package checks using local fixtures.
- The Foundry demo is a self-contained example project apart from the `forge-std` development dependency. Forge was not available in the package-building environment, so its native compilation/test run is **not claimed** here.
- Slither itself was not available in the package-building environment. The converter is tested with representative fixture output, not a live compiler/analyzer run.
- External RPC providers, real mainnet transactions and hosted agents are not needed for offline checks and were not queried by the tests.
- A skill can be useful without being exhaustive. Security and transaction-safety output must never be presented as a formal audit or proof of safety.

## Documentation

- [Start here before publishing](START_HERE.md)
- [Install and configure](docs/installation.md)
- [Research and design decisions](docs/research-and-design.md)
- [Evaluation plan](docs/evaluation-plan.md)
- [Package validation results](docs/validation-results.md)
- [Website page copy](website-integration/skills-page-copy.md)
- [Website integration component](website-integration/SpellbookSkillsSection.tsx)

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md). When a tool's behavior may have changed, verify its official documentation and capture the version used in any reproduced result.

## License

The original skills, scripts and examples in this repository are released under the MIT License; see [LICENSE](LICENSE). Third-party tools, dependencies and linked documentation retain their own licenses and terms.
