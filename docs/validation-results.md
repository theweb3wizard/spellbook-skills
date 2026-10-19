# Validation results for the Spellbook Skills release candidate

**Status:** local package/helper checks pass. This is not a claim of full native toolchain, live-agent, production, security-audit, or on-chain validation.

## Checks performed in the package-building environment

| Check | Result | Scope / caveat |
|---|---|---|
| `python scripts/validate_repo.py` | PASS | Five expected skill folders, basic metadata/content checks, required files and local Markdown links. This checks packaging, not actual agent behavior. |
| `python -m unittest discover -s tests -p 'test_*.py' -v` | PASS — 23 tests | Policy JSON validation, Slither JSON parsing, malformed/unrecognized schema handling, Markdown escaping and website/package checks. |
| `node --test tests/*.test.mjs` | PASS — 21 tests | Transaction policy decision helper and event occurrence identity edge cases. |
| Read-only policy example validation | PASS | Validated configuration shape; does not prove that a consuming application enforces it. |
| Approval-gated policy example validation | PASS | Validated configuration shape; signer/broadcast boundary was not tested. |
| TypeScript syntax/type check for website section | PASS with temporary minimal React/JSX/CSS type stub | Confirms the TSX parses and basic types pass; this is not a compile against the live site's exact dependencies or framework configuration. |
| GitHub repository validator's local Markdown-link check | PASS | Verifies relative local Markdown links. It does not guarantee that remote URLs stay available. |

## Checks not performed

- **Foundry / Forge compile and invariant run:** not executed because `forge` is not installed in this environment. Install Foundry and the example's `forge-std` dependency, then run `forge test` from `skills/foundry-invariant-scaffold/examples/foundry-invariant-demo/`.
- **Live Slither scan:** not executed because `slither` is not installed. The JSON-to-triage converter was tested with a checked-in representative fixture, including malformed input and untrusted Markdown content; that is not a live analyzer test.
- **Claude Code / Codex / other hosted coding-agent end-to-end evaluation:** not executed. The host agents and their runtime context were not available here. Run the evaluation plan using actual supported agent versions before claiming agent-level effectiveness.
- **On-chain / live RPC tests:** not run. No transaction was broadcast and no production RPC was queried.
- **Website production build/deployment:** not run. The React section was type-checked with a minimal type stub, and a static HTML preview is included, but the live website repository/build pipeline was not available.
- **Public installation:** not tested against the final GitHub repository because the repository has not yet been published and the GitHub owner is not known here.

## Release gate before making strong public claims

1. Run Forge compilation and invariants on the included demo, then test on at least one more representative project with a known-bug control.
2. Run Slither on a version-pinned local sample and compare the triage output against the current Trail of Bits `fp-check` workflow. Keep or promote this skill only if there is a documented practical distinction.
3. Test the agent safety examples at the actual signer/broadcast boundary; a helper predicate and tests are not a complete wallet security solution.
4. Inject provider failures, duplicate events, crashes and reorg scenarios into a small event-pipeline fixture before claiming reliability improvements.
5. Recruit external developers to install and use the skills; record tool/model versions, input, changed files, command outputs, expected vs observed outcomes, and human review.
6. Test the public install command and website links after creating the actual GitHub repository and integrating the website component.
