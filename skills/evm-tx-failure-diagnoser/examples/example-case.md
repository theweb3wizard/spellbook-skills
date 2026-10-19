# Example case (illustrative, not a real transaction)

**Input:** A developer reports that `withdraw(50)` reverts in a Foundry test.

**Evidence collected:** The test caller's `balanceOf` is 20 units; the contract has 200 units available; the decoded custom error is `InsufficientBalance(20, 50)` using the project's ABI.

**Diagnosis:** The test attempts to withdraw more than the caller's recorded balance. The contract-level balance is not the limiting value in this reproduction.

**Verification:** Re-run the local test with `withdraw(20)` and with `withdraw(21)`. The former should be evaluated against the intended success behavior, and the latter should revert if the recorded balance remains 20.

**Report wording:** “Confirmed in the supplied local test that the caller's recorded balance is below the requested withdrawal. This does not establish anything about a separate live transaction.”
