# Validation evidence — 0.2.0-beta.1

**Status:** package/helper, isolated remote install, native teaching fixture gates and static documentation browser checks passed. This does not establish real-world agent behavior, production security, public site deployment, independent RPC verification or commercial demand.

## Executed results

Environment: Linux; Python 3.12.16, Node 24.24.0; Foundry 1.11.0 and solc 0.8.24 verified against official release digests; Slither 0.11.6; forge-std commit 77041d2ce690e692d6e03cc812b57d1ddaa4d505.

| Check | Observed result | Scope |
|---|---|---|
| python scripts/validate_repo.py | PASS | 6 folders, frontmatter, expected docs and local Markdown links. Not agent behavior. |
| python -m unittest discover -s tests -p 'test_*.py' -v | PASS — 60 tests | Existing policy and parser checks plus 38 release-evidence tests including malformed inputs, chain/snapshot/request mismatches, ownership drift and limits. |
| node --test tests/*.test.mjs | PASS — 44 tests | Existing policy and RPC identity checks plus 23 exact-intent cases including sender/nonce/calldata changes, expired/consumed approvals, swapped simulation, unsupported transaction type and fee limits. |
| Release evidence checker, matching fixture | Exit 0; 5 pass | Synthetic inputs; no state was retrieved from a chain. |
| Release evidence checker, owner drift fixture | Exit 1; 4 pass, 1 fail | Known-defect fixture. |
| Release evidence checker, incomplete fixture | Exit 1; 4 pass, 1 unverified | A missing implementation slot never passes. |
| python scripts/test_native.py with explicit tool paths | PASS | All four native gates below. |
| Forge healthy fixture | PASS | 128 runs; 4,096 calls; no unexpected reverts. Two named invariant properties passed in one Forge campaign. |
| Forge deliberate accounting mutation | EXPECTED FAIL | Foundry exit 1, named invariant fails on one minimized deposit action. Wrapper treats only this expected failure as successful detector behavior. |
| Native Slither fixture | EXPECTED DETECTION | Analyzer returned successful JSON and exactly one unchecked-lowlevel finding on BrokenForwarder; no finding from that detector on SafeForwarder. |
| Native JSON triage | PASS | Original analyzer JSON imported through actual Python CLI; finding kept UNVERIFIED. |
| Vercel Skills CLI 1.12.2 local source | PASS | Listed all six skills; copied EVM Release Evidence into a clean Codex project skill directory, then ran the copied helper and its synthetic matching fixture successfully. |
| Clean remote beta checkout + Skills CLI 1.12.2 | PASS | All six skills installed in a separate Codex project. 41 file-content SHA-256 matches; copied owner-drift fixture correctly blocked. |
| Static documentation guide, Chromium 158 | PASS | The exact beta guide rendered at 1440×960 and 390×844 with no page errors or horizontal overflow. 18 links observed; mobile internal example anchor and expandable FAQ worked. Screenshots independently reviewed. This is local static-page QA, not hosting, indexing or a general browser/device guarantee. |

See [native testing](native-tools.md) and [installation](installation.md) for reproducible steps. The healthy and deliberately broken contracts are teaching examples; tests are not proofs that arbitrary vaults are secure.

## Remaining release gates

- No actual signed or submitted transaction, live-chain state, external provider reliability or independent live RPC observation workflow evaluated.
- The intent predicate is not an authenticated approval service or durable atomic replay protection. A real integrating service must supply independently verified approval/simulation and perform atomic consumption at its signer.
- No end-to-end hosted agent/model evaluation yet. CLI installation and passing helper tests do not demonstrate compliance by every agent.
- No independent external developer pilot comparing value against other skills. The [evaluation plan](evaluation-plan.md) describes success and stop signals.
- The standalone static guide passed local browser checks. No actual hosted web marketplace build, domain or search engine indexing verified in this branch. Repository documentation and llms.txt are discoverability artifacts, not search-ranking promises.
- Verify any production deployment and native tool versions again against the actual application environment, pinned inputs and user authorization.

A beta may be useful with clearly established boundaries; do not advertise comprehensive auditing, guaranteed correct outputs, established buyer demand or a production-ready signer based on these tests.
