# Installation and compatibility

Spellbook follows the open Agent Skills directory format: each skill is a directory with `SKILL.md` plus optional scripts, references, assets and examples. The standard requires a lowercase hyphenated `name` that matches the directory and a description saying what the skill does and when to use it. See the official [Agent Skills specification](https://github.com/agentskills/agentskills/blob/main/docs/specification.mdx), [skills CLI reference](https://www.skills.sh/docs/cli), [Claude Agent Skills overview](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview), and [OpenAI Skills guide](https://developers.openai.com/api/docs/guides/tools-skills).

## Recommended installation route

Choose the public default branch for the original five skills or explicitly clone the public 0.2.0 beta review branch for its six skills. Until the beta is merged, the default repository shorthand cannot discover the new release evidence skill.

```bash
# List detected skills before installing
npx skills add theweb3wizard/spellbook-skills --list

# Install one skill for Claude Code
npx skills add theweb3wizard/spellbook-skills --skill evm-tx-failure-diagnoser -a claude-code

# Install all skills for Claude Code (check branch first)
npx skills add theweb3wizard/spellbook-skills --skill '*' -a claude-code
```

For a reviewed beta checkout, use the public branch and pass its local path from your project root:

```bash
git clone -b release/overnight-beta-20261229 https://github.com/theweb3wizard/spellbook-skills.git
# From your project root, use the actual absolute path to the reviewed checkout:
npx skills add /absolute/path/to/spellbook-skills --list
npx skills add /absolute/path/to/spellbook-skills --skill evm-release-evidence -a codex --copy
```

Install only the reviewed skill you need. A clean remote beta checkout was also successfully copied in full into an isolated Codex project; all six skills and 41 exact file matches were verified. See the [official CLI repository](https://github.com/vercel-labs/skills) for source formats and flags. Exact executed installation evidence is in [validation results](validation-results.md), not a claim of model behavior. Do not execute a third-party skill automatically just because an installer lists it. A local checkout listing and copy into an isolated Codex project were verified with skills CLI 1.12.2; this also verified that the complete release-evidence fixture survives installation.

## Manual installation

Copy a whole chosen skill folder into the supported skills directory for your coding agent. Example locations include:

- Claude Code project-level skills: `.claude/skills/<skill-name>/`
- Codex-compatible project skills: `.agents/skills/<skill-name>/`

Confirm the current product documentation and scope for your version. Personal/global locations differ from project-level locations. Keep a skill's scripts/references/assets beside `SKILL.md` when it uses them.

## Dependencies by skill

| Skill | Optional tools / dependencies | Can be useful without them? |
|---|---|---|
| EVM Release Evidence | Python 3.11+; independently reviewed manifest and observations | Yes; supplied synthetic fixtures run completely offline |
| EVM Transaction Failure Diagnoser | Foundry `cast`/`forge`, project ABI/source, a user-configured read-only RPC or explorer data | Yes, for local logs/source-level triage; exact on-chain diagnosis may be limited |
| Foundry Invariant Test Scaffolder | Foundry/Forge, Solidity compiler, project dependencies, often `forge-std` | Can plan properties without Forge, but cannot claim compilation/test success |
| Web3 AI-Agent Transaction Safety | Python 3.11+ for policy validator; Node 20+ for policy predicate tests; target agent/wallet SDK to implement the pattern | Yes for threat modeling; actual safety depends on application enforcement |
| Slither Finding Verifier | Slither plus compatible compiler/dependencies for new analysis; Python 3.11+ for JSON converter | Yes for triage of existing JSON, with limited verification if source/tooling is missing |
| RPC & Event Reliability Hardener | Existing SDK/provider stack; Viem for the provided fallback example; test framework and persistence store | Yes for architecture review; code must be adapted and tested in the project's pinned versions |

No skill requires a paid API to follow its core workflow. Chain/provider calls may require a user-supplied endpoint, which must remain secret if authenticated.

## Safety during installation/use

Inspect scripts before executing them. Do not run deployment, signing, transaction broadcast, or state-mutating commands as part of diagnosis unless the user expressly authorizes the exact action. Never pass secret keys or seed phrases into the agent context. Generated policy/configuration is not an enforcement boundary until the target application validates it at the trusted signer/broadcast boundary.
