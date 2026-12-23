# CORE-102 / Temporal Standing

**Proposed shared requirement for integration review · 23 December 2026.** Apply to each enabled consequence under [CORE-101](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-37a). Insert the decision rule beside [the transition guard on folio 51a](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-51a). The conformance duty applies across profiles, including direct peers, delegated agents, manual overrides, retries and restored work.

**Contribution.** Tim Zlomke, author of [*Does It Still Stand?*](https://studio.moralclarity.ai/does-it-still-stand), contributed the Temporal Standing formulation, the separation of protocol outcomes from receiver enforcement, and the test in which material conditions change while the original grant remains unrevoked. WWAA extends that test to concurrent change, loss of an independent authority and recovery after a lost acknowledgement. The integration text, fixtures and product assessments are WWAA's responsibility.

A guest signs a booking while a room is open. The operator later closes the room without revoking the guest's grant. A receiver about to book it must refuse. A receiver that cannot establish whether the room is still open must hold. If the booking already committed before closure, a retry must preserve that fact and avoid booking again. These are three different recovery situations even though the signed request is identical.

## Proposed normative text

The [reading contract](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-37) and [compatibility rules](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-39a) apply. The three labels are semantic outcomes. They do not add fields to a signed record, change a receipt vocabulary, replace CORE-09 recovery or alter accepted agreements. Temporal Standing concerns a proposed action. Claimant standing to seek review remains governed by [DSP-005 and DSP-006](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-393).

### TS-01 / Identify the consequence

For each proposed consequence, the enforcing receiver MUST determine whether the authority relied upon still supports **this consequence at the point it can take effect**. Identify the principal and delegation, account or tenant, original operation and intent, action, resource and unit or amount, purpose, audience, receiving owner, applicable terms, versions and scope. Bind all material dimensions for the profile. Reject changed bindings under the same identity before using any earlier decision or returning its result.

Accepted terms and mandatory profile duties MUST identify the material predicates, authorized sources, alternative and joint paths, effective order, validity and uncertainty rules, and permitted responses to gaps. A condition is material if its change could alter permission for this consequence. The accepted terms and mandatory duties also say which conditions belong to standing and which to a separate gate. Where they do not say, treat available budget, funding and an exclusive choice as separate gates. Either way the effect is withheld when the condition fails. The reason names the condition that failed. Evaluate current facts under those rules. A later catalogue, unrelated accusation or preferred reviewer cannot silently replace them. A valid signature or an unrevoked grant alone cannot establish a mutable condition.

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

## Who each clause binds

TS-01 to TS-04 are proposed invariants for every implementation that claims CORE-101. TS-05 binds only somebody who claims conformance, and only for the supported paths. Which predicates are material, which sources count, how long evidence is valid and what an attempt may cost are decided by the negotiated profile or the agreement of the parties. The histories, the model and the SDK checks are reference. Equivalent evidence is acceptable.

## Implementation freedom

The protocol specifies the observable duty. It does not prescribe a transaction manager, database, journal, lock, lease, coordination service, signature suite, settlement engine, reviewer or SDK. A receiver can use any mechanism that meets its declared guarantees. If it cannot keep a condition valid through the effect, it can still support a narrower operation such as recording a draft for review.

See the [implementation review and reproduction instructions](../../../composition/STANDING.md) and [cross-profile impact matrix](../../../composition/UNCERTAINTY.md). The current proposal leaves earlier editions and negotiated encodings intact.
