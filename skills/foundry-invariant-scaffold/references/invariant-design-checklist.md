# Invariant design checklist

## Property quality

- [ ] The property is grounded in a specification, documented economic rule, or existing contract behavior the user confirms.
- [ ] It can be falsified by a concrete sequence; it is not a tautology or a restatement of the exact implementation expression.
- [ ] Its oracle is independent enough to catch a bug (for example, a ghost model updated from successful external actions rather than copied from the same internal variable under test).
- [ ] Units, precision, rounding, fees, rebase behavior, donations, forced ETH and other exceptions are explicitly considered.
- [ ] The property isn't invalidated by legitimate protocol states such as paused operation, oracle staleness, debt, accrued interest, or temporarily unbacked assets.

## Handler quality

- [ ] Handler actions reflect real protocol user operations.
- [ ] Actor addresses and roles are modeled intentionally.
- [ ] Fuzzed inputs are bounded to meaningful ranges without excluding edge cases.
- [ ] Preconditions are explicit.
- [ ] Reverts aren't broadly swallowed without tracking or explanation.
- [ ] The campaign demonstrates that useful actions actually executed.
- [ ] Target selector restrictions are documented and reviewed for blind spots.

## Campaign quality

- [ ] Foundry version and actual configuration are recorded.
- [ ] Runs/depth are chosen intentionally and can be increased in CI/nightly runs.
- [ ] The original project test suite still runs.
- [ ] At least one negative-control mutation or known-bad example causes the property to fail, when feasible.
- [ ] A green campaign is not described as proof of correctness or security.
