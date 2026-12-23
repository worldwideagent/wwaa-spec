# Joint integration audit

**23 December 2026 · Review candidate only.** Select the settlement engine and forum by agreement. Bind failure handling before reliance. Limit automatic action to the scope a current owner can enforce. Preserve earned rights, authorized exit and independent assistance when another effect is unknown.

[Proposed clauses](../docs/proposals/uncertainty/README.md) · [Private evidence and independent panels](../docs/proposals/uncertainty/REVIEW.md) · [Example agreement](../docs/proposals/uncertainty/booking.json) · [Decision matrix](UNCERTAINTY.md) · [Partition study](../research/partition-reconciliation/README.md) · [Reconciliation amendments](../research/partition-reconciliation/PROPOSAL.md)

## Evidence and reliance follow-up

[Proposed CORE-103](../docs/proposals/evidence-reliance/README.md) extends the consuming owner's duties across [all 28 registered interactions](../docs/proposals/evidence-reliance/MATRIX.md). The [integration record](../docs/proposals/evidence-reliance/INTEGRATION.md) keeps verification, reliance, authority and execution distinct. It preserves the earlier evidence and product pins.

## Temporal Standing follow-up

[Proposed CORE-102](../docs/proposals/temporal-standing/README.md) makes the receiver's point-of-use obligation falsifiable when the initial grant remains unrevoked. The [follow-up review](STANDING.md) covers the 21 conformance histories, product observations and remaining limits. The [decision matrix](UNCERTAINTY.md) now includes a material change for each registered interaction. The earlier results below are the baseline at `1b9ea8d`. They are not certifications of the new rule.

The [second receiver review](DOWNSTREAM.md) adds TS-06 through TS-08, executable queue tests and a separate [operator exercise](downstream/EXCHANGE.md). It targets a follow-up SDK revision without changing the pinned evidence or qualifying any new production boundary.

## What was integrated

| Source snapshot | Disposition |
| --- | --- |
| Spec main `c0a36a2` | First parent. Preserve the ten challenges and published v5.3, v5.6 and proposed v5.6.2 bytes. |
| [Draft PR 1](https://github.com/worldwideagent/wwaa-spec/pull/1), hardening `ce5f990` | Historical proposal already inherited by the observer branch. Preserve its 781-page reading copy, builder and public reply draft. Its 24 conflicting paths are included in the 27 below. No second application of CORE-101 or CLS-T17. |
| Liquidity review `29fa7df` | Integrate the branch history. The master, economic insert and research match main. Keep main's v5.6.2 verifier, guide and manifest. Restore and explicitly verify both parent hashes. |
| [Tooling PR 2](https://github.com/worldwideagent/wwaa-spec/pull/2), `2c9e8bb` | Already in main. Retain the newer input pins, evidence, graph, reviewer gates, grant overlap fixes and economic checks. |
| Partition research `1e3578b` | Integrate study and experiments. Tighten input checks and add four regressions. The paper, historical snapshots and saved outputs remain intact. |
| [SDK main](https://github.com/worldwideagent/wwaa/tree/7dd2e9cc4989a974c050456dc452c5e6e566fde5) | Both public topic branches already integrated. The five-file delta from pinned `21efdfc` touches release negotiation, citation/scope handling and tests. Replay separately. Do not substitute this revision for the historical evidence pin. |
| [OpenStay main](https://github.com/worldwideagent/wwaa-poc/tree/63d24e6a594568a43a12de6efb7ef8940e8f17f4) | Hardening already integrated. Source tree matches pinned `eb8b146`. |

At the 1b9ea8d baseline, the public organization review found one open PR, the historical spec draft. [SDK PR 3](https://github.com/worldwideagent/wwaa/pull/3) opened later. This candidate leaves all source refs and PRs alone. Preserving merge ancestry means a subsequent merge into main can affect GitHub's treatment of the older draft. Confirm archival intent before promotion. The SDK and OpenStay remain independent repositories. No implementation code is vendored here.

The 27 overlapping paths comprised the root README, one CI template, 22 composition files and three v5.6.2 files. The composition register, code, schedules and evidence are one internally consistent set. Mixing old schedule evidence with new input revisions would overstate coverage. Root and edition navigation now distinguish proposals from published editions. CI remains a template under `ci/`.

## Findings that change the contract

1. **The last unit can change beneficiaries.** The [SDK split](https://github.com/worldwideagent/wwaa/blob/7dd2e9cc4989a974c050456dc452c5e6e566fde5/wwaa_core/vouch.py#L76) gives the designated audit pool all residue when present and otherwise breaks ties by account. The [OpenStay helper](https://github.com/worldwideagent/wwaa-poc/blob/63d24e6a594568a43a12de6efb7ef8940e8f17f4/protocol/wwaa_core/vouch/royalty.py#L85) uses largest remainder with policy-order ties. Three units at 70/28/2 yield [2,0,1] and [2,1,0]. Both give [70,28,2] at 100. Across the deliberately small integer totals 0 through 100, 78 vectors differed. This is a synthetic policy comparison, not a frequency estimate, a wire-equivalence claim or a live loss. Block automatic interchange until the accepted semantics match. No historical balance is repriced. The edition asks for largest-remainder allocation with stable ties ([page 142](../docs/v5.6.2/wwaa-master-specification-v5.6.2.md#page-142)) and binds the exact policy ([MOD-007](../docs/v5.6.2/wwaa-master-specification-v5.6.2.md#page-469)). That gives [2,1,0]. The rule of the SDK is a different policy and needs a name of its own. Which policy a contract uses is a choice of its parties. [UNC-09](../docs/proposals/uncertainty/README.md) now requires an engine with a different, missing or unknown rule to divide nothing.
2. **Uncertainty has independent clocks.** A dispute limit cannot settle a pending charge. Refilings must share one budget per underlying exposure. A separately funded substitute can continue without implying non-use. Late credits can create overlap that no single authority can reverse alone.
3. **Malformed observations can look affirmative.** In the offline study a nonempty text value representing false could satisfy a truth test. A negative quorum could pass an empty panel. The revised model rejects those inputs and checks typed boundaries for authority, grouping, settlement and time. Source authentication and independence still require external evidence.
4. **Portability requires enforceable exit.** A compatible archive can reconstruct a past view while a second writer would still be unsafe. No merchant, bridge or arbitrator inherits a capability by reading a journal. Test withdrawal, provider failure, unsupported amendments, inaccessible evidence and conflicting outcomes before enabling automated substitution.

## What was actually tested

These are overlapping observations from the 1b9ea8d baseline snapshot, never a single aggregate pass rate. For the later reruns and added tests, see [the candidate review](REVIEW-2026-12-23.md#results-of-the-checks).

| Scope | Observation and limit |
| --- | --- |
| Editions | The historical builder reproduced its 113 manifest entries. v5.6.2 retained 781 folios plus 34 additions with 1,298 compared PDF links and 853 Markdown targets. The economic models replayed 30 checks, 11 scenarios and a 1,681-point grid. |
| Baseline | All 10 challenge examples passed. Eight structural receipts accepted and 45 rejected. Booking model matched the saved output. |
| Composition | 21 checker regressions and the pinned graph passed. [Coverage](REPORT.md) includes 28 interactions, 401 resource links, 21 local product subsets and seven finite-model-only interactions. Of 1,013 baseline clause candidates, 89 have direct challenge links and 924 only family routing. |
| Additional contract tests | 13 tests, including every registered link under six adverse inputs, all 24 four-owner delivery permutations and 1,078 ordered two-draw cases. These exercise a common contract model, not 401 product integrations. |
| Private review | Six additional model tests enumerate 2,187 seven-seat ballots and exercise disclosure limits, selection and appeal. Error correlation and actual provider independence remain empirical questions. |
| Reconciliation | 34 tests, six structural examples, 21 refusals and one valid-shaped conservation counterexample. The saved histories, actual Automerge 3.6.0 output and deterministic graph measures were compared separately. |
| Pinned SDK | Inventory and seven journey outputs matched. Observer passed 74 tests including LIQ-T01–12. The 27-case SDK subset of verify20 passed before the Docker peer step stopped. |
| Current SDK | 319 passes and one signer subprocess failure. All 138 commerce tests passed. A 100-schedule run exercised both capture and void and all six event orders. All seven journey outputs matched. |
| OpenStay | 193 distinct native passes across gate, money, closure and host UI. Three local checkout exercises passed. Native exports matched 100 schemas, eight service snapshots and four generated files. One of seven required named cases ran successfully. Six could not initialize the cold-device fixture. |

**Release is withheld.** Docker was unavailable. The host denied Unix-domain sockets used by the SDK signer and OpenStay fixtures. These results do not replace the Docker, independent receiver, full product or extended stress gates. Rerun those checks on a capable host without weakening the fixtures. The production gate rejects all 28 combinations. No production rail, independent ownership, service availability or real-world adjudication was qualified.

## Reproduce and decide

Start at the repository root with Python 3.12. For the exact historical builder, [install the documented dependencies](../docs/v5.6.1/BUILD.md). For the second edition use PyMuPDF 1.26.6. The standalone partition tests use the [lab instructions](../research/partition-reconciliation/README.md).

```sh
python3 -B composition/check.py fast
python3 -B tools/challenge_examples.py
python3 -B tools/publish_561.py --check
python3 -B docs/v5.6.2/verify.py --parent docs/v5.6.1
python3 -B research/partition-reconciliation/verify.py --wire --benchmark
```

With clean [pinned checkouts](CHECKS.md) and SDK dependencies, run the following. The comparison detects changes to two historical policy counterexamples. A successful comparison reproduces the disagreement. It does not enable shared settlement.

```sh
python3 -B composition/compare_allocation.py --sdk "$SDK" --poc "$POC"
python3 -B composition/check.py inputs --sdk "$SDK" --poc "$POC"
python3 -B composition/check.py observer --sdk "$SDK"
python3 -B composition/check.py verify20 --sdk "$SDK" --poc "$POC"
```

Before an implementation claim, require an independent review of the [seven missing adapters](BOUNDARIES.md), the actual deployment configuration, funded recovery limits and each final writer. Track unresolved value and age per owner, false holds per independently reviewed case, remedy overlap, restore and exit success, and protected service interruptions. Include unresolved cases in the denominator and publish missing coverage. Use explicit operational thresholds agreed by participants. No observed percentage excuses an unauthorized debit or a duplicate commitment.
