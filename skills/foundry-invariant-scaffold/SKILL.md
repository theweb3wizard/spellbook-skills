---
name: foundry-invariant-scaffold
description: Design, scaffold, and validate Foundry stateful invariant tests for Solidity contracts. Use when a project needs handler-based fuzzing, meaningful state invariants, targeted selectors, ghost accounting, or diagnosis of invariant campaigns that revert without testing useful states.
license: MIT
metadata:
  author: The Web3 Wizard
  version: "0.1.0"
---

# Foundry Invariant Test Scaffolder

## Mission

Create invariant tests that express a protocol's intended properties and exercise realistic state transitions. The goal is **useful stateful coverage**, not merely a generated test file that compiles or a green `forge test` run.

## Safety and truthfulness rules

- Read the project's actual specification, contract code, tests, Foundry version and `foundry.toml` before proposing properties or configuration changes.
- Do not invent economic invariants, expected rounding, liquidation behavior, access rules, or protocol assumptions. If intended behavior is ambiguous, mark the candidate property as provisional and ask for clarification before treating it as a security assertion.
- Work on a branch or preserve a diff. Do not overwrite existing tests. Do not deploy or broadcast transactions.
- Do not swallow all handler reverts silently. If expected invalid actions are excluded or caught, explain why and track unexpected failures where appropriate. High revert rates can mean the fuzzer is not exploring meaningful states.
- A passing campaign demonstrates only that the encoded properties were not falsified within the configured executions and environment. It does not prove the contract is correct or secure.
- Never claim test runs occurred unless you captured the actual command output. Report skipped runs, tool versions and compilation failures.

## Workflow

### 1. Inspect and baseline

1. Identify Foundry/Forge version, Solidity compiler version, source/test layout, dependencies and existing test conventions.
2. Run the smallest applicable baseline first (`forge --version`, then the project's build/tests as appropriate). Preserve existing failures separately from generated-test failures.
3. Read public/external state-changing functions, access controls, modifiers, accounting variables, events, invariants in docs, and current tests.
4. Identify what is observable and what the specification says should always remain true.

### 2. Decide whether invariant testing fits

Use stateful invariants when a property should hold across sequences of operations, for example:

- Assets held by a vault equal its accounted liabilities, under the stated model.
- The sum of tracked claims is bounded by controlled assets.
- Total supply or shares remain consistent with a specified accounting rule.
- A user cannot withdraw more than their claim.
- Privileged state changes remain restricted to authorized roles.
- A protocol's monotonicity or solvency condition holds under specified assumptions.

Do not add a meaningless invariant just to use Foundry's invariant runner. Keep focused example/unit tests for simple one-call behavior. Record assumptions, exclusions and rounding/tolerance rules.

### 3. Design the state model before code

Create a short table of:

- **Property:** exact statement that must always hold.
- **Observable state:** contract getter or ghost variable used to assert it.
- **Actions:** which external calls change the relevant state.
- **Preconditions:** valid actor, balance, role, oracle/time or protocol state.
- **Assumptions/exclusions:** any condition that must be explicit.
- **Counterexample:** a sequence that should cause the test to fail if the implementation violates the property.

Use ghost variables only when on-chain state is not enough to express the oracle. Make ghost updates match successful actions exactly; never use ghost logic that duplicates the contract bug in a way that makes the assertion tautological.

### 4. Scaffold handler(s) and targeted calls

- Prefer handler contracts when valid state transitions require bounded inputs, actors, setup or coordinated calls.
- Use a small actor set if the property depends on interactions among users.
- Bound values based on documented protocol ranges; don't invent arbitrary limits that hide failures.
- Target only intended handlers/selectors when direct calls to the whole protocol create excessive invalid reverts or bypass setup assumptions. Explain exclusions so they don't create blind spots.
- Track action counts, success/revert rates or unexpected failures when useful. Avoid catching a revert and pretending the action succeeded.
- For multi-contract systems, decide explicitly which contracts and functions the fuzzer should target.

### 5. Configure the campaign deliberately

Read the installed Foundry documentation/version before generating configuration because invariant options and defaults can evolve. Consider `runs`, `depth`, target selectors/contracts, `fail_on_revert`, and metrics. Do not blindly paste settings into an existing `foundry.toml`; merge minimally and preserve user config.

Start with a small campaign to establish compilation and logic, then increase runs/depth for a broader check. Capture seeds and a useful failing sequence/counterexample where available.

### 6. Execute and evaluate

1. Build the project and run the focused invariant test.
2. Investigate compilation errors and unexpected reverts before interpreting a green campaign.
3. Inspect handler call metrics/revert rates where available; determine whether meaningful actions happened.
4. Verify at least one known-bad variant fails the intended property when feasible. This guards against vacuous/weak tests.
5. Run relevant existing tests and check the final diff.
6. If Forge is absent, do not infer success. Provide scaffolded files and exact commands to run in the correct environment.

### 7. Report

Include properties and their sources, files added/changed, tool versions, exact commands, results, assumptions/exclusions, revert/call coverage notes, counterexample details, known blind spots and recommended next properties. Distinguish **compiled**, **tests passed**, and **property meaningfully exercised** as separate claims.

## Completion criteria

The work is complete only when each generated property has a documented rationale, the scaffold fits the target project's installed Foundry version, relevant tests are actually run where possible, and limitations/vacuity risks are made explicit.
