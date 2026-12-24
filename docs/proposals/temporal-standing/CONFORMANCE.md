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
| TS-T04–06 | **Change after check, before commit.** Pause the receiver after a successful check. Let a conflicting change win, let use win, then withhold evidence of the order in a separate trial. Expect refusal, a single retained effect, and hold respectively. For a serialized owner demonstrate the exclusion, then deliver the losing change. Run the two at the same time as well. It fails if the use commits after a change that defeats it, or if the receiver cannot say which came first. A change that comes later may commit too and does not erase the use. |
| TS-T07, TS-T17 | **Independent authority.** Change the authoritative state, disconnect before the receiver learns it and retry using the stale positive. Hold until refresh establishes defeat. Also test a reachable positive answer that cannot be kept valid through use. |
| TS-T08 | **Commit before lost acknowledgement.** Drop the response after commit, close the room, restart and replay twice. Recover the original result. Total bookings and executable instructions remain one each. No new decision can undo the original act. |
| TS-T09–10 | Recover privately, then attempt a distinct disclosure with or without current audience permission. |
| TS-T11–12 | Preserve G1 when a new catalogue appears. Reject cross-tenant reuse before serving a prior result. |
| TS-T13–14 | Keep a prior unknown effect in reconciliation even after a negative change. A separate failed budget check also prevents execution when standing is preserved. |
| TS-T15–16, TS-T18 | Evaluate alternatives and mandatory blockers under the accepted Boolean rule. Include a successful alternative and two established denials. |
| TS-T19 | **Reversal after commit.** An independently authorized remedy reverses the committed effect. A replay of the original request recovers the original result and creates no second effect. A status request reports the reversal, never the earlier success as current. |
| TS-T20 | Another operation already holds the exclusive choice. Preserved standing does not override that separate gate, also after a restart. |
| TS-T21 | The principal's grant reached the actor through another delegate. That delegate's own authority becomes unknown, then ends. The actor's grant stays unrevoked. Hold, then refuse. |

## Portable fixture vocabulary

[Machine-readable histories](vectors.json) use ordered input steps. CHECK models the last positive observation before a competing change. TRY marks the point the receiver could still prevent the effect. A receiver with no such interleaving must demonstrate which order its mechanism enforces. There is no requirement for a hook or particular scheduler in a deployed service.

| Input | Meaning |
| --- | --- |
| CHECK, CLOSE | Observe an affirmative precondition, or make a room closure effective respectively. CLOSE is a change in availability, never a cancellation of the original instruction. |
| GAP, CONFLICT | Required observation unavailable, or competing versions with no provable order under G1. |
| REMOTE_CLOSE_OFFLINE, REMOTE_UNPROTECTED | The remote owner closes while the receiver still sees an old positive, or supplies an affirmative observation without assurance through use. |
| REFRESH | Restore authoritative, through-use evidence of the actual current state. Connectivity alone is insufficient. REFRESH concerns the room only. The room is as the preceding steps left it, so it is open unless a step closed it. |
| PRIMARY_DENIED, BACKUP_GAP, BACKUP_DENIED, BACKUP_GRANTED | Change one eligibility input. A gap leaves the alternate path unknown. |
| DELEGATOR_GAP, DELEGATOR_DENIED | The authority of a delegate between the principal and the actor becomes unknown, or ends. The actor's own grant is unchanged. |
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

## Downstream and queue cases

These cases extend TS-05 for implementations claiming the corresponding capabilities. Keep the portable histories above and their trace format. The numbers below map one-to-one to [the executable experiment](../../../composition/test_downstream.py). Implementers MAY use any equivalent mechanism. The fixture's SQL tables, callback conventions, command encoding and transport are implementation choices.

| ID | Intervention | Required observation |
| --- | --- | --- |
| TS-Q01 | Defeat or lose authority before queue admission | Zero runnable instructions and no downstream effect |
| TS-Q02 | Repeat admission, then stop worker handoff | One durable job, no handoff, no claim of downstream execution |
| TS-Q03 | Change the room condition after the worker obtains its copy | Receiver refuses, records DEFEATED, zero inventory allocations |
| TS-Q04 | Required fact disappears, then becomes available | Receiver holds with UNRESOLVED. Fresh authorization and same-operation retry can commit once |
| TS-Q05 | Deliver an already leased instruction after the receiver's cancellation fence | Fence wins. The stale command cannot execute. Release requires closure of all relevant owners |
| TS-Q06 | Commit before the fence request | Existing effect wins. No automatic refund or fabricated non-use |
| TS-Q07 | Kill the receiver before commit, restart with changed conditions | No allocation or completion record. Reconcile before any new attempt |
| TS-Q08 | Kill it after commit but before reply, restart with changed conditions | One allocation, original result recoverable, no second execution |
| TS-Q09 | Present concurrent duplicates and different signed command IDs for the same action | One bound business effect. Aliases cannot mint another unit |
| TS-Q10 | Re-sign a different scope or action under an existing identity | Reject before returning history or changing inventory |
| TS-Q11 | Omit the business write or alter a receipt | No success from the no-op. The verifier rejects altered evidence |
| TS-Q12 | Intentionally bypass a decisive receiver check | Negative control. Verify signature, detect prohibited allocation independently and reject the conformance claim |
| TS-Q13 | Preload an allocation missing its journal result | Neither a no-op nor a close can establish a new terminal result from this discrepancy |
| TS-Q14 | Lose the result after the worker receives it | Status recovers original completion. No blind redispatch |
| TS-Q15 | Race two queue workers | Only the authorized handoff proceeds in this exclusive-claim fixture. At-least-once transports must still preserve a single business effect |
| TS-Q16 | A faulty sender restores a runnable queue snapshot after a receiver fence | Replayed work remains fenced. Outstanding obligations at other owners survive |
| TS-Q17 | Restore a sender with missing or superseded writer authority | No new handoff, despite the queue copy showing a ready job |
| TS-Q18 | Kill a worker after its durable handoff but before the network send. Fail over, then replay the item from a dead letter queue or a restored copy | Reconcile under the original identity before any new send. Recover an existing result. While the slot is pending, the same operation may be sent again if a duplicate effect is excluded and standing still holds through use. Otherwise hold it or close it. A final fence forbids execution on that slot. At most one business effect. Never infer from IN_FLIGHT that nothing was sent |

For each relevant execution, also replace the local writer with a refusal, a silent no-op, a wrong-unit update and an exception after tentative writes. Repeat for a reversal where supported. Test a missing observation, an outstanding job at closure and a retry through an older handle. Verify the actual business outcome and the exact evidence exposed. A signed refusal of one attempt alone cannot certify that a previous attempt was unused.

The test operator must distinguish room availability from cancellation, and the receiver's decision about a new consequence from the operation's disposition. In TS-Q03 and TS-Q04 the local decisions differ. Both can legitimately leave the original commerce slot PENDING. A person who can read a queue may lack permission to view the underlying contract or receipt.
