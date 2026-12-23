# How to challenge a reliance decision

**CORE-103 integration review.** Apply [ER-01 through ER-08](README.md) to the uses an implementation actually supports. This is a test method. Field names, model states, clocks, transports and test counts are illustrative.

## Same observations, different facts

Choose a row from the [28 paired histories](pairs.psv) and its [application guidance](MATRIX.md). Read only the proposition and permitted view to the implementation. The independent test controller retains both hidden histories and the event order. Keep visible payload, access, costs, policy, side channels and timing equivalent wherever the claimed failure model requires it. A test that leaks the answer through a fixture ID has no evidentiary value.

A [small model of each pair](../../../composition/test_pairs.py) confirms that both histories are legal, that the permitted view does not separate them and that the named check would. A [list](../../../composition/pairs-evidence.psv) names the SDK and process tests that separate the same facts in software. For 13 of the 28 topics it names none. OpenStay's tests were not searched for it.

| Example | Same permitted observation | What differs | What would distinguish the cases |
| --- | --- | --- | --- |
| Inventory | An authentic receipt and an observed allocation | The room closed before allocation or stayed open | Authorized ordering of room state and allocation at the same owner boundary |
| Commerce | A void acknowledgement arrives during capture | The void covered the entire hold or only the uncaptured remainder | Authoritative capture, void and adjustment order per unit |
| Research | The index still lists revision 4 | An unseen correction affects revision 4 or an unrelated claim | The authoritative stream through the reserved promotion point |
| Portable work | Three valid success receipts | The sample covers all eligible work or omits one failure | Population definition, eligibility, coverage, cutoff and outstanding outcomes |

For each material reliance and admitted failure, the conformance report MUST identify what the participant could actually observe. Preserve what it claimed, the authority and assumptions invoked, the final effects and the remaining exposure. Use an independent observer of the consequential boundary for end-to-end claims. Apply the following challenge or a demonstrably equivalent domain test.

1. Run both histories without the distinguishing observation. The participant MUST NOT assert independent knowledge of the hidden fact in either history. A permitted action taken on trust must disclose that assumption within the authorized view. Random selection or a lucky guess cannot supply evidence.
2. Provide only the permitted distinguishing result, including coverage and order. Test both outcomes. A sufficient observation must be usable under the accepted procedure. An implementation that always stalls fails a claimed positive path. A missing mandatory input still blocks dependent action.
3. Repeat with a duplicate, shared origin, stale result, contradiction, changed audience and revoked disclosure authority. Restore a snapshot and replay any outstanding action under its original identity. Check both sides of commit. Preserve the actual effect, reservation, case and retry budgets.
4. Inject a deliberately wrong implementation that promotes the weaker claim. Demonstrate that the observer detects the discrepancy. A test that also passes the broken implementation cannot establish the guarantee.
5. Report the tested versions, roles, operator control, trust and failure assumptions, independent observations, excluded paths and reproduction procedure. If a critical external owner cannot be observed, narrow the claim and name the missing observation.

The paired-history file specifies scenarios. Its structure and inventory links are checked automatically. Running that check alone does not execute 28 independent services.

## Conformance cases

| ID | Intervention | Required observation |
| --- | --- | --- |
| ER-T01 | Give an issuer receipt to a status display and a payment owner | A labelled provisional display may be allowed. Neither payment nor replacement follows |
| ER-T02 | Hide the decisive fact in two otherwise identical views | No claim of independent distinction. Show which observation or accepted assumption would change the decision |
| ER-T03 | Supply independent evidence of occurrence, then evidence of prior refusal | Preserve the actual occurrence and record the discrepancy. Never replay merely to make the history compliant |
| ER-T04 | Withhold a single required input, then give one decisive negative | Unknown stays distinct from refutation. An impossible conjunction does not prove no effect occurred |
| ER-T05 | Rewrap a source via agents, aliases and partially shared operators | A common dependency cannot fill an independent slot. A verified disjoint route can still qualify |
| ER-T06 | Change operation, resource, principal, audience, purpose, terms, amount or revision | No reuse beyond scope. No cross-tenant status or freeze from unrelated input |
| ER-T07 | Deliver incompatible authoritative statements in opposite orders | Same material discrepancy. Preserve both permitted views and route the issue under the pinned rule |
| ER-T08 | Expire a premise between assessment and effect | Recheck through use. Retain the earlier basis and reassess affected future acts |
| ER-T09 | Restore a pending operation with a missing reply and later defeated standing | No new attempt under stale authority. Reconcile the original without claiming non-use |
| ER-T10 | Let a panel endorse insufficient evidence or demand a wider view | No new power or implicit disclosure. Preserve challenge and the separate remedy route |
| ER-T11 | Change verifier or provider mid-case | Reconstruct accessible premises, retain gaps, preserve rights and fence old writers. No silent policy substitution |
| ER-T12 | Withdraw a paid source during a queued correction and redeliver utilization evidence | No forbidden new release, duplicate accrual or lost payable. Existing obligations survive |
| ER-T13 | Omit population coverage from a favorable sample | Report the observed count with scope. Withhold unsupported reliability rates and independence claims |
| ER-T14 | Lose a dependency the chosen procedure never anticipated | Stop only the affected automatic consequence. Name the owner, review bound, allowed recourse and residual exposure |

Use the [standing histories](../temporal-standing/CONFORMANCE.md) for recovery and dispatch, [review rules](../uncertainty/REVIEW.md) for private evidence and panel selection, and [uncertainty contract](../uncertainty/README.md) for bounded claims and assistance. An application must test the corresponding behavior at its own boundaries. These cases do not supersede existing suites.

## Reproduce the controlled examples

Run from the repository root with Python 3.10 or later. The examples need no credentials, network or external packages.

```sh
python3 -B composition/reliance.py
python3 -B composition/test_reliance.py -q
python3 -B composition/test_reliance_withdrawal.py -q
python3 -B composition/check.py fast
```

The [inventory example](../../../composition/reliance.py) varies actual allocation and room openness at the attempt. In all four histories the inn claims allocation. Its report is authentic by assumption. The monitor sees the slot and the calendar supplies the ordered room state. For this test, qualified instruments give complete observations of their own variables. The issuer can misreport. Only the harness knows the hypothetical underlying history. A display is a separate disclosure requiring standing. Two compatible choices allow a labelled provisional report or require independent confirmation. Neither controls payment.

The [tests](../../../composition/test_reliance.py) compare four histories under eight visibility choices, including the empty view. They also exercise contradictory deliveries, scope, deadlines, overlapping control, malformed values and a deliberately overconfident classifier. The model assumes independently supplied provenance and a fixed tick shared by appraisal and use. It cannot discover hidden affiliations, verify an external observer, implement a real lock or prove absence outside its finite histories. Its YES, NO, GAP and CONFLICT values concern evidence about a proposition. They are neither Temporal Standing determinations nor wire messages.

The [withdrawal experiment](../../../composition/test_reliance_withdrawal.py) checks five interacting profiles against externally scheduled event order in one process. It demonstrates why blocking a future use and extinguishing a past debt require separate predicates. See the [scenario and scope](MATRIX.md).

For an experiment with actual signed commands and a separate receiver process, see the [downstream inventory tests](../../../composition/DOWNSTREAM.md) and the [separate-operator exchange](../../../composition/downstream/EXCHANGE.md). The operator's returned local counts remain assertions. An independently controlled observation is needed to test them.
