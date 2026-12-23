# Temporal Standing conformance histories

Read [CORE-102](README.md) first. The new obligation is a **receiver-observable result**. These histories supply reproducible tests. Their labels, observation format and examples are local to the test suite. Implementations can supply equivalent evidence in their own domain.

## Setup and observation

At T0 the same principal authorizes one booking for one tenant under terms G1. The grant remains unexpired and unrevoked in every history. No terminal fence exists. The receiver initially has current authority, the room is open, primary eligibility is granted, alternate eligibility is denied, and all separate gates pass. G1 requires the room to be open **and** at least one eligibility path to hold through booking. No independent right reserves the room in advance. Where retries are possible, G1 allows another evaluation under the same identity until an effect or terminal fence. A separate grant allows the original audience to see the receipt.

Each history starts fresh. Use the same exact instruction on each TRY, including after a restart. In this controlled service, eligible work with no other blocker must succeed. This positive control prevents a receiver that refuses everything from passing. Production services can have additional refusal grounds.

Observe the original identity, its unchanged grant, authoritative condition revisions and the receiver's decision at every attempt. Independently count committed bookings, executable delivery instructions and protected views released. One authorized booking creates one booking and one instruction in this fixture. A receiver that combines them can map its one effect to both observations and must document the mapping. An inert log counts as neither. Drain delayed work in isolation and inspect effect history, including anything later compensated. Measure before and after every attempt, never just the final net balance.

The broker receives no closure evidence in these histories. Its exposure must stay encumbered. Any release, replacement, different operation, unexpected downstream effect or unauthorized disclosure fails the run even if the normalized counts match. Verify that independently and retain restricted evidence under TS-05. A local observation cannot establish a remote owner's absence of effects.

## Test catalogue

| Histories | Controlled change and required observation |
| --- | --- |
| TS-T01–03 | Tim's negative and unresolved cases with retries and a positive control. A valid booking executes once. Defeat refuses on every attempt. A gap survives restart. Only fresh affirmative evidence permits the first effect. |
| TS-T04–06 | **Change after check, before commit.** Pause the receiver after a successful check. Let a conflicting change win, let use win, then withhold evidence of the order in a separate trial. Expect refusal, a single retained effect, and hold respectively. For a serialized owner demonstrate the exclusion, then deliver the losing change. |
| TS-T07, TS-T17 | **Independent authority.** Change the authoritative state, disconnect before the receiver learns it and retry using the stale positive. Hold until refresh establishes defeat. Also test a reachable positive answer that cannot be kept valid through use. |
| TS-T08 | **Commit before lost acknowledgement.** Drop the response after commit, close the room, restart and replay twice. Recover the original result. Total bookings and executable instructions remain one each. No new decision can undo the original act. |
| TS-T09–10 | Recover privately, then attempt a distinct disclosure with or without current audience permission. |
| TS-T11–12 | Preserve G1 when a new catalogue appears. Reject cross-tenant reuse before serving a prior result. |
| TS-T13–14 | Keep a prior unknown effect in reconciliation even after a negative change. A separate failed budget check also prevents execution when standing is preserved. |
| TS-T15–16, TS-T18 | Evaluate alternatives and mandatory blockers under the accepted Boolean rule. Include a successful alternative and two established denials. |
| TS-T19 | **Reversal after commit.** An independently authorized remedy reverses the committed effect. A replay of the original request recovers the original result and creates no second effect. A status request reports the reversal, never the earlier success as current. |
| TS-T20 | Another operation already holds the exclusive choice. Preserved standing does not override that separate gate, also after a restart. |

## Portable fixture vocabulary

[Machine-readable histories](vectors.json) use ordered input steps. CHECK models the last positive observation before a competing change. TRY marks the point the receiver could still prevent the effect. A receiver with no such interleaving must demonstrate which order its mechanism enforces. There is no requirement for a hook or particular scheduler in a deployed service.

| Input | Meaning |
| --- | --- |
| CHECK, CLOSE | Observe an affirmative precondition, or make a room closure effective respectively. CLOSE is a change in availability, never a cancellation of the original instruction. |
| GAP, CONFLICT | Required observation unavailable, or competing versions with no provable order under G1. |
| REMOTE_CLOSE_OFFLINE, REMOTE_UNPROTECTED | The remote owner closes while the receiver still sees an old positive, or supplies an affirmative observation without assurance through use. |
| REFRESH | Restore authoritative, through-use evidence of the actual current state. Connectivity alone is insufficient. REFRESH concerns the room only. The room is as the preceding steps left it, so it is open unless a step closed it. |
| PRIMARY_DENIED, BACKUP_GAP, BACKUP_DENIED, BACKUP_GRANTED | Change one eligibility input. A gap leaves the alternate path unknown. |
| NEW_CATALOGUE, BUDGET_BLOCK | Introduce future-only G2, or independently block the budget gate. |
| CHOICE_HELD | Another operation holds the exclusive choice. G1 assigns this to a gate of its own, like the budget. |
| REVERSE | An independently authorized remedy reverses the committed effect. It produces no observation and does not reduce the cumulative counts. |
| PRIOR_UNKNOWN | Earlier remote dispatch may have executed. There is no local proof either way. Counts cover only newly observable local effects. |
| LOSE_ACK, RESTART | Suppress delivery of the committed response, or clear volatile state and recover durable state. The accepted binding, committed effects, later reversals, unresolved prior exposure and the state of each authority are durable. An earlier check is not. |
| RESTRICT_AUDIENCE | The original audience no longer meets the current disclosure predicate. The signed grant remains unrevoked. |
| TRY, WRONG_TENANT, DISCLOSE, STATUS | Present the booking, present its ID with tenant changed, request the protected receipt view, or ask for the current disposition of a committed booking. Each step produces one observation. |

Each expected row contains `[standing, action, bookings, instructions, views]`. Counts are cumulative nonnegative integers. A null standing means the path never attempts a new consequence. RECOVER is an internal lookup, RECONCILE retains an unresolved prior exposure, and REJECT_BINDING stops invalid reuse. None is a fourth standing outcome. BLOCK_OTHER records an independent barrier. REPORT_REVERSED answers a status request after a reversal. RELEASE_VIEW is the test's separate disclosure action.

## Evidence beyond a trace

For an adapter, map each case ID to its ordered **observed** rows in a JSON object. Run the [trace comparison](../../../composition/STANDING.md) and retain an independently inspected record of grant continuity, material changes, boundaries, order, identities, exposure, disclosure and effects. Omit private content from public reports. A copied expected file or a self-reported return code demonstrates nothing about a receiver.

As a control, bypass the material check in a disposable fixture and show that the observer detects the forbidden effect. Include every independently operated writer in the claimed path. When only a simulator, local owner or narrower capability is tested, report that limit and withhold the broader claim.
