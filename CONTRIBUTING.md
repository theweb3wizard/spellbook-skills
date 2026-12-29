# Contributing

Thanks for helping make Spellbook useful for real Web3 developers.

## Before opening a pull request

1. Describe the concrete workflow/problem and provide a reproduction or first-hand example where possible.
2. Inspect the relevant official tool documentation and state the versions used.
3. Keep each skill focused. Avoid adding a new dependency unless the gain is clear.
4. Do not remove safety constraints to make an example look successful.
5. Add or update offline tests/fixtures for deterministic helpers.
6. Clearly mark behavior that has not been verified against a real compiler, chain, RPC provider, or protocol.
7. Run:

   ```bash
   python scripts/validate_repo.py
   python -m unittest discover -s tests -v
   node --test tests/*.test.mjs
   ```

8. For Foundry changes, run the example's `forge test` in an environment with Forge and `forge-std` installed and include the version/output in the PR. For Slither-related changes, include the version and a minimized fixture or sanitized JSON output. For native tests see [the guide](docs/native-tools.md); negative controls must fail for the specified reason, not compilation/setup failure.

## Style

- Favor imperative, concrete workflows and explicit preconditions.
- Distinguish observed evidence, hypotheses, and unsupported conclusions.
- Include expected output and recovery paths when a command fails.
- Never claim that a skill completely secures a contract, wallet or agent.
- Keep all examples free of real secrets and avoid broadcasting transactions.

## Scope control

This collection targets six workflows: EVM release evidence, EVM transaction diagnosis, Foundry invariant scaffolding, Web3 AI-agent transaction safety, Slither finding verification, and RPC/event reliability. Discuss broader features before adding them; this repository is intentionally not an all-in-one Web3 agent.
