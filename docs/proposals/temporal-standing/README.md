# CORE-102 / Temporal Standing

**Proposed shared requirement for integration review · 23 December 2026.** Apply to each enabled consequence under [CORE-101](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-37a). Insert the decision rule beside [the transition guard on folio 51a](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-51a). The conformance duty applies across profiles, including direct peers, delegated agents, manual overrides, retries and restored work.

**Contribution.** Tim Zlomke, author of [*Does It Still Stand?*](https://studio.moralclarity.ai/does-it-still-stand), contributed the Temporal Standing formulation, the separation of protocol outcomes from receiver enforcement, and the test in which material conditions change while the original grant remains unrevoked. WWAA extends that test to concurrent change, loss of an independent authority and recovery after a lost acknowledgement. The integration text, fixtures and product assessments are WWAA's responsibility.

A guest signs a booking while a room is open. The operator later closes the room without revoking the guest's grant. A receiver about to book it must refuse. A receiver that cannot establish whether the room is still open must hold. If the booking already committed before closure, a retry must preserve that fact and avoid booking again. These are three different recovery situations even though the signed request is identical.

## Proposed normative text

The [reading contract](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-37) and [compatibility rules](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-39a) apply. The three labels are semantic outcomes. They do not add fields to a signed record, change a receipt vocabulary, replace CORE-09 recovery or alter accepted agreements. Temporal Standing concerns a proposed action. Claimant standing to seek review remains governed by [DSP-005 and DSP-006](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-393).

### TS-01 / Identify the consequence

For each proposed consequence, the enforcing receiver MUST determine whether the authority relied upon still supports **this consequence at the point it can take effect**. Identify the principal and every delegation from the principal to the actor, account or tenant, original operation and intent, action, resource and unit or amount, purpose, audience, receiving owner, applicable terms, versions and scope. Bind all material dimensions for the profile. Reject changed bindings under the same identity before using any earlier decision or returning its result.

Accepted terms and mandatory profile duties MUST identify the material predicates, authorized sources, alternative and joint paths, effective order, validity and uncertainty rules, and permitted responses to gaps. A condition is material if its change could alter permission for this consequence. The accepted terms and mandatory duties also say which conditions belong to standing and which to a separate gate. Where they do not say, treat available budget, funding and an exclusive choice as separate gates. Either way the effect is withheld when the condition fails. The reason names the condition that failed. Authority passed on in steps depends on every step. Each delegation in the chain MUST still support the consequence. The owner of a limit that several delegates share MUST count all their open and completed operations against it. [RGT-005 and RGT-006](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-124) already ask this of rights grants, and [HLD-013](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-504) of child agents under one mandate. A part set aside for one delegate alone needs no further count. Evaluate current facts under those rules. A later catalogue, unrelated accusation or preferred reviewer cannot silently replace them. A valid signature or an unrevoked grant alone cannot establish a mutable condition.

### TS-02 / Determine standing

Before any new effect the receiver MUST determine exactly one outcome for the bound consequence. A malformed or unauthenticated request is rejected at intake and cannot invoke this procedure to obtain status or freeze a third party.

| Outcome | Required determination | Required behavior |
| --- | --- | --- |
| **PRESERVED** | Current, authoritative evidence establishes the required permission through use. | The standing prerequisite is met. Execution MAY proceed only if every other applicable gate also passes. |
| **DEFEATED** | The accepted rule conclusively excludes this consequence on established facts. | Refuse the attempt. No new dependent effect. Preserve the reason and applicable remedy. |
| **UNRESOLVED** | Neither permission nor its defeat can be established through use. | Hold the dependent action. No new dependent effect. Identify the missing determination, recovery owner and next permitted step. |

Evaluate the whole rule. A decisive failure of a mandatory condition can defeat an action even if another input is missing. Failure of one alternative with another path still uncertain does not prove defeat. Unordered, conflicting evidence about a required fact, an uncertain expiry boundary or a missing authority yields UNRESOLVED when the uncertainty affects the outcome. Apply the agreed conflict rule first. Never select the most permissive report by arrival order. Keep material reasons available within authorized views.

### TS-03 / Enforce at every consequential boundary

The receiver controlling the last point at which the consequence can be prevented MUST enforce the determination through that point. This includes irreversible disclosure, consumption of a right, release of value, an executable instruction or queue entry, and downstream dispatch. A genuinely inert draft or restricted audit entry can survive a refusal. A record that can independently cause the effect is consequential even if nobody has processed it yet.

If a material change takes effect first, the receiver MUST account for it. If the authorized effect takes place first, retain the historical result and assess further consequences separately. If ordering or continuing authority cannot be assured, the receiver MUST withhold the new dependent effect. If it may already have occurred, preserve the uncertainty and reconcile it. A later compensating action cannot turn a prohibited effect into a passing result.

An upstream decision covers only the boundary its owner controls. Each independent owner MUST enforce its own predicates for a claimed end-to-end path. A party relying on a remote condition MUST establish how it remains sufficient through use, including during disconnection. A cached positive, recent timestamp or local transaction alone supplies no such assurance. A previously assigned right can suffice only within its demonstrated scope, exclusivity, validity and failure bounds. Otherwise hold the dependent action and narrow the conformance claim.

### TS-04 / Retry and recovery

1. Recover the original operation and its evidenced disposition before risking another effect. A timeout, restart, new transport identifier or change of agent MUST NOT create a second opportunity to spend or execute.
2. If no effect occurred and another attempt is permitted, the receiver MUST re-evaluate current standing through use. An earlier positive, an elapsed hold or restored connectivity cannot substitute. A prior terminal fence remains binding. Reopening requires the independently authorized procedure, if any.
3. If an effect already occurred, preserve its original identity and result. Recovery MUST NOT execute it again or retroactively invalidate it. Releasing even an old receipt to an audience is a distinct disclosure with its own current authority. Account for later corrections and reversals when reporting current status.
4. If prior execution remains uncertain, reconcile under the original identity. Neither DEFEATED nor UNRESOLVED certifies non-use, cancellation, release, replacement, default or forfeiture. Keep outstanding exposure until the applicable owners provide sufficient evidence. A preserved standing decision cannot bypass this restriction.
5. Changes MUST NOT erase earned rights, restart review budgets or block independently authorized care, appeals and other disjoint work. Give authorized parties a bounded recovery route under the [uncertainty rules](../uncertainty/README.md). Reviewers can determine facts within their authority. A vote cannot manufacture missing execution authority or downstream finality.

### TS-05 / Demonstrate the claim

A conforming claim MUST demonstrate receiver enforcement under each supported failure and retry path. Show the permitted scope, applicable rule and evidence versions, relevant ordering or gap, decision and reason, and independently observable effects before and after each attempt. Include the authority responsible for recovery and the retained exposure. Use scoped references and the [agreed disclosure process](../uncertainty/REVIEW.md). Public raw evidence, a public identity and a global clock are unnecessary.

Exercise the [conformance histories](CONFORMANCE.md) or equivalent domain fixtures, including a successful control and a deliberately ineffective guard. Verify **zero new unauthorized consequences** at each boundary, including queued work, after crashes and on delayed delivery. A refusal log or final net balance alone is insufficient. Identify unobserved boundaries, untested assumptions and unsupported capabilities. Such gaps MUST preclude claims that depend on them.

### TS-06 / Separate authority to enqueue, deliver and perform

**Follow-up from Tim Zlomke.** His second review identified executable queues, downstream owners and callback misuse as the next places to falsify the rule. TS-06 through TS-08 are WWAA's proposed response. The implementation experiments remain review evidence.

Each participant MUST identify the last point at which it can prevent each consequence. Admission to an executable queue, surrender of control to a worker, disclosure to another audience and execution at an independent owner can be distinct consequences. Check each under its applicable conditions. A draft that cannot cause work may be retained. Making it executable requires a new determination. A lease that hands over a usable instruction is consequential even before a network send.

Before handing off authority, register the recipient, operation, unit and delegated scope under the accepted plan. A consumer that controls a consequential boundary MUST establish standing for that boundary through use, including delayed delivery, worker failover, dead-letter replay and restored copies. Correlate aliases with the original operation. Reject substitutions. A publisher confirmation, worker acknowledgement, local cancellation or elapsed lease MUST NOT substitute for another owner's result or terminal refusal. Apply [CLS-008–012](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-733) and the [composition rules for independently effective paths](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-734a).

Once delivery is possible, preserve exposure until the relevant owners establish what happened. Local suppression prevents only the work it still controls. A cancellation that wins at a receiver MUST exclude stale deliveries there. An execution that wins MUST survive a later cancellation request as a historical effect subject to any separately authorized remedy. A queue acknowledgement alone MUST NOT release downstream exposure, authorize a replacement or establish completion beyond the acknowledged queue operation.

### TS-07 / Match evidence to the claimed result

The signer MUST limit a result to what the issuing owner can establish. An acknowledgement of accepted work can be final for that specific acceptance. It MUST NOT be represented as completion of a downstream obligation.

For a new execution or reversal, establish the required business outcome for the bound operation, owner and unit. Show the relevant prior state, the resulting state and that both belong to the same change. How this is shown is negotiated for each consequence. An owner that keeps its records private can use any agreed method of [RV-01 to RV-03](../uncertainty/REVIEW.md), or offer an outcome that the relying party or an agreed observer sees for itself. Otherwise it MUST say that its signed word is the only evidence. An internal success message, an affirmative flag or a count alone is insufficient. The owner MUST prevent a success claim for an absent, rejected, mismatched or rolled-back outcome, including a downstream action that is still queued. Establish non-use affirmatively before certifying an unused fence. Account for conflicting business records, outstanding executable work and previously delegated paths. Missing evidence cannot prove absence.

When the outcome cannot be established, withhold unsupported finality, retain evidence and reconcile under the original identity. Never require an external effect to be rolled back merely because evidence delivery failed. Preserve the evidence level of legacy records. A new implementation cannot retroactively certify their creation. A signature attributes a claim to its issuer. Any stronger assurance requires the evidence and trust assumptions negotiated for that consequence.

### TS-08 / State and falsify the enforcement boundary

A claim MUST distinguish model results, same-owner tests, separate processes and stores, and independently operated deployments. Identify the actual operators, failure domains, shared control assumptions and verification method in the permitted review record. A stable pseudonym is enough where the terms allow it. If common control behind two pseudonyms cannot be excluded, record that and make no claim of independence ([RV-01](../uncertainty/REVIEW.md)). Public disclosure of operator identities is unnecessary. Demonstrating the stronger claim requires independently observable evidence from each relevant owner, including escaped work. Independent administration alone does not prove honest execution.

Test an interruption before and after each commit or other point of effect, competing deliveries, stale copies after cancellation, absent or contradictory business effects and a component that ignores the decision. Include a negative control where a validly signed outcome conflicts with an independent observation. A verifier MUST keep five questions apart: who made the statement, whether the consequence was permitted when it took effect, whether it happened, whether it was the right one, and whether the evidence is sufficient for this reliance. A valid signature answers only the first. If a required observation is unavailable, report that limit and withhold the dependent assurance. Do not invent a fourth standing state.

See the [follow-up cases](CONFORMANCE.md#downstream-and-queue-cases), [research and experiments](../../../composition/DOWNSTREAM.md) and [two-operator exercise](../../../composition/downstream/EXCHANGE.md).

## Who each clause binds

The classes are those of the [uncertainty contract](../uncertainty/README.md).

| Clause | Class | Part with a different class |
| --- | --- | --- |
| CORE-102 | Invariant, for every implementation that claims CORE-101 | Which predicates are material and which sources count: agreement |
| TS-01 | Invariant, for every implementation that claims CORE-101 | How long evidence is valid: agreement |
| TS-02 | Invariant, for every implementation that claims CORE-101 | Who recovers, the next step and any deadline: agreement. The hold stays |
| TS-03 | Invariant, for every implementation that claims CORE-101 | The mechanism is free |
| TS-04 | Invariant, for every implementation that claims CORE-101 | What an attempt may cost: agreement |
| TS-05 | Only for a claim of conformance, on the supported paths | None |
| TS-06 | Invariant, for whoever hands work to a queue, a worker or another owner, and for whoever takes it up at an effect | The transport is free |
| TS-07 | Invariant, for the signer of a result | How the outcome is shown: agreement |
| TS-08 | Only for a claim of conformance, on the supported paths | None |

The histories, the model and the SDK checks are reference. Equivalent evidence is acceptable.

## Reliance by the next owner

Apply [proposed CORE-103](../evidence-reliance/README.md) when consuming these results. Even when a receipt supports reporting a past action, its use for a new consequence requires a separate assessment. An authentic statement can describe unauthorized conduct. The [paired histories](../evidence-reliance/CONFORMANCE.md) test that distinction.

## Implementation freedom

The protocol specifies the observable duty. It does not prescribe a transaction manager, database, journal, lock, lease, coordination service, signature suite, settlement engine, reviewer or SDK. A receiver can use any mechanism that meets its declared guarantees. If it cannot keep a condition valid through the effect, it can still support a narrower operation such as recording a draft for review.

See the [implementation review and reproduction instructions](../../../composition/STANDING.md) and [cross-profile impact matrix](../../../composition/UNCERTAINTY.md). The current proposal leaves earlier editions and negotiated encodings intact.
