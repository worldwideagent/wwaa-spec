---

# Master v5.6 shared contracts

[← Opening and orientation](00-opening-and-orientation.md#page-1) · [Contents](README.md#contents) · [Chapter 1 — Concept and architecture →](01-concept-and-architecture.md#page-95)

<a id="page-37"></a>

## Master v5.6 / purpose and reading contract

<sub>[PDF page 37](../wwaa-master-specification-v5.6.3.pdf#page=41) · section key `master_charter`</sub>

**Proposed v5.6.1 application** · [0a / World Wide Agent Architecture](00-opening-and-orientation.md#page-0a) · [37a / CORE-COMPOSITION](#page-37a) · [39a / Qualify the enabled combination](#page-39a)

One consolidated source for the concept, proposed contracts, technical sketches, economic examples and implementation audit.

WWAA connects knowledge, computation, work, care, trade and stewardship through explicit rights and obligations. Economic profile 1.1 separates provider merit from beneficiary policy. Enclave profiles also separate empirical evidence from internal compensation; external duties survive local policy. Scoped community attestations add no inherited merit or universal credential gate. Every effect still needs actual authority, evidence, funding and recovery.

| Material class | How to use the material |
| --- | --- |
| Proposed requirement | CORE and the CLR/TRU/COM/LOG/RGT/SCA/FEV/LAB/ECO/SYS/MIG/CARE/ELG/HCE/ENCL/BDR/EXP/PER/NET/CLI/RES/DSP/ATT/PRV/BND/FRK/IBC/RLK/FLW/CRY/MOD/RCH/SIG/CHN/IDX/HLD/CMS/CLS families are proposed auditable requirements. Preserve scopes, owners and dependencies. |
| Reference contract / sketch | Field groups, SQL fragments, algorithms and configurations explain intended behavior. Complete and validate migrations, encodings and adapters before describing them as executable. |
| Illustrative parameter / example | Tariffs, model inputs, holdback windows, schedules, thresholds and prices are conditional examples. Do not convert them into universal defaults. |
| Research profile / external precedent | Keep source version, assumptions and reported workload. A paper, commercial protocol or existing repository does not certify the combined design. |
| Open decision | Record owner, options, affected requirements and blocking gate. Do not silently choose a stronger guarantee or a new economic entitlement. |

WWAA v5.6 names the publication. Each wire profile retains its own version. Chapter 40 specifies how an adopting buyer can establish closure before replacing a purchase. Draft protocol labels do not imply standards-body approval. \[[167](references.md#ref-167)\]

Capitalized MUST, MUST NOT, SHOULD and MAY have the BCP 14 interpretation within identified proposed requirements. The rest of the document remains explanatory unless a requirement expressly incorporates it. Examples cannot weaken a requirement. Conflicts must be reported against the reconciliation register and resolved visibly. \[[169](references.md#ref-169)\]

> **HOW TO SPLIT THIS MASTER**
>
> Use the stable Section key printed in each page footer, the ownership registry and Appendix P. Split by responsibility, not by equal page counts. Keep one authoritative definition of every shared field, asset, transition and invariant; other modules reference it.

---

<a id="page-37a"></a>
<a id="core-composition"></a>
<a id="core-101"></a>

## CORE-COMPOSITION

<sub>Proposed v5.6.1 · Shared contracts · [Folio 37a](../wwaa-master-specification-v5.6.3.pdf#page=42) · section key `v561_37a`</sub>

### CORE-101 / Preservation of guarantees across interacting systems

A conforming implementation MUST identify the state machines, authorities, shared resources and external dependencies involved in every supported operation. For every supported composition, it MUST preserve the applicable local invariants and the end-to-end invariants of the composed operation under the failures, concurrency and recovery conditions admitted by its declared profile.

A component relying on another component’s guarantee MUST identify the enforcing authority, scope, evidence, validity interval and recovery conditions. It MUST establish that the supplied guarantee satisfies the relying component’s assumptions at the point of use. Evidence of one effect MUST NOT authorize a different effect.

If a required guarantee cannot be established, the implementation MUST withhold the dependent automatic action, retain outstanding obligations and expose an actionable recovery state. It MUST preserve independent safe operations and previously accepted protected claims.

A conformance claim MUST identify the tested versions, capability combination, failure model, assumptions, exclusions and reproducible evidence. Passing component tests alone MUST NOT qualify their composition. A change to an assumption, dependency, state transition or recovery boundary MUST trigger reassessment of affected compositions.

### Reading contract

CORE-COMPOSITION is the stable alias of proposed CORE-101. Both identify this single rule under the charter. CORE-09 continues to own recoverable cross-authority work. Each effect stays with its established authority. The reconciliation decisions on 42a explain the scope.

BCP 14 as specified in RFC 2119 and RFC 8174 governs capitalized requirement words within these identified proposed requirements and their labelled applications. Examples, diagrams, choices of technology and the test parameters illustrate or exercise the duties. They grant no authority.

> Applicability begins with a claim under this proposed edition. Earlier signed terms and already accepted claims continue under their original versions. An adoption cannot silently redefine a command, receipt, resource or right.

Related folios · [37](#page-37) · [38](#page-38) · [39](#page-39) · [42](#page-42) · [51](#page-51) · [93](#page-93) · [553a](appendix-p-implementation-audit.md#page-553a) · [693](references.md#page-693)

[Release notes](https://github.com/worldwideagent/wwaa-spec/blob/883172921d555d7c9c12002237cd92ab3a8e4e06/docs/v5.6.1/RELEASE.md) · [Rebuild and check](https://github.com/worldwideagent/wwaa-spec/blob/883172921d555d7c9c12002237cd92ab3a8e4e06/docs/v5.6.1/BUILD.md) · [Public input audit](https://github.com/worldwideagent/wwaa-spec/blob/883172921d555d7c9c12002237cd92ab3a8e4e06/docs/v5.6.1/BASELINE.md) · [Interaction register](https://github.com/worldwideagent/wwaa-spec/blob/883172921d555d7c9c12002237cd92ab3a8e4e06/composition/README.md)

<a id="page-37b"></a>

## What a liquidity observer can do

**Shared contracts  /  CORE-101** · [Folio 37b](../wwaa-master-specification-v5.6.3.pdf#page=43) · v5.6.2 review

**LIQ-001   Scope. A conforming observer MAY estimate liquidity needs. Its output MUST have no power to create, retire, freeze, unlock, reroute, reprice or encumber an asset.**

### Bind the perimeter before measuring it

Pin a ledger, branch and asset series, accounting convention, immutable policy digest, valuation epoch, observed owners, cohort definition and event cut. An observer cannot merge assets by ticker. Internal compensation, a fiat receivable and a KNC claim are three distinct balances. Chapter 9 reserve admission still governs any external backing.

| Role | Can establish | Cannot establish alone |
| --- | --- | --- |
| Broker and owner | Same operation, hold, remaining exposure and mandate | Payment finality at an external rail |
| Settlement and rights owners | Final paid quantity, reversals, allocations and restrictions | Independence of recipients or unmet demand |
| Compute and verifier owners | Work receipt, qualification, load and actual slot provenance | A price index or right to an award |
| Program and reserve owners | Authorized budget, priorities, coverage and term | A market price or a mint decision |
| Observer | Reproducible findings with coverage and uncertainty | Any ledger transition |

### Composition rule

LIQ-002   Every dependent decision MUST revalidate the same scoped evidence and ownership assumptions at its own commit. CORE-101 applies across stores, caches, bridges and offline branches. Failure to observe must leave existing rights and ordinary settlement intact.

> P0/P1 remain usable without KNC. Selecting a Commons or compute profile does not enable the observer, an exchange rate, a mandatory levy or issuance.

[Economic review index](README.md#liquidity) · [Next insert 42b](#page-42b)

---


---


<a id="page-37c"></a>

[Folio 37c](../wwaa-master-specification-v5.6.3.pdf#page=44) · [Insert index](README.md#review-index)

# Three shared rules for decisions that depend on others

**Proposed overview for the shared charter.** WWAA lets independent systems work together without a central coordinator, a compulsory payment rail or a universal registry. Whenever one participant relies on another, three rules say what has to survive.

| Rule | Question | Who answers | Text |
| --- | --- | --- | --- |
| CORE-101, composition | Do the guarantees of each part still hold when the parts act together? | Every implementation that claims the combination | [Page 37a](#page-37a) |
| CORE-102, Temporal Standing | Does the earlier permission still support exactly this act, now? | The receiver that can still stop the act | [TS-01 to TS-08](#page-37d) |
| CORE-103, evidence and reliance | What do I know, what do I accept on trust, and what is still open? | The participant that makes the next decision | [ER-01 to ER-08](#page-37i) |

<a id="37c-how-they-work-together"></a>

## How they work together

1. **CORE-101 draws the boundary.** Name every owner, shared resource and kind of failure, and what must stay true in all of them. Tests of the single parts do not qualify the whole.
2. **CORE-102 guards the act.** Before each effect, also after a queue, a retry or a restore, the receiver finds one of three outcomes. PRESERVED permits the act if all other gates pass. DEFEATED refuses it. UNRESOLVED holds it and keeps recovery open. That nobody revoked the grant is not enough.
3. **CORE-103 limits the conclusion.** The next participant keeps apart what it observed, what follows from it, what it accepts on trust and what stays open. If two possible histories look the same to it, it does not claim to know which one happened.

<a id="37c-one-example"></a>

## One example

A guest books a room while it is open, and the reply is lost. Under CORE-101 the booking, the room, the payment and the guest's choice keep separate owners, so nobody books again because of a timeout. Before a queued copy of the request arrives, the inn closes the room and does not revoke the guest's permission. Under CORE-102 the room's owner refuses, or holds if it cannot read the state of the room. Later the guest and the payment owner receive a signed receipt from the inn. Under CORE-103 both can check who signed it. Neither concludes from it that the room was open, or that the payment is free again. The guest may see a provisional notice. The payment waits for its own owner.

<a id="37c-what-the-rules-do-not-promise"></a>

## What the rules do not promise

They cannot stop an owner that controls both its records and its signature from stating something false. They make visible who is trusted for what, so that a participant can ask for an independent observation, limit the amount at risk or decline.

**Contributions.** Tim Zlomke contributed Temporal Standing, the separation of outcomes from the receiver's enforcement, and the test in which conditions change while the grant stays unrevoked. Scott Benson raised the question of the lost booking reply. Naming them implies no endorsement of this text. WWAA is responsible for the text and the tests.

---


---


<a id="page-37d"></a>

[Folio 37d](../wwaa-master-specification-v5.6.3.pdf#page=45) · [Insert index](README.md#review-index)

# CORE-102 / Temporal Standing

**Proposed shared requirement for integration review · 23 December 2026.** Apply to each enabled consequence under [CORE-101](#page-37a). Insert the decision rule beside [the transition guard on folio 51a](#page-51a). The conformance duty applies across profiles, including direct peers, delegated agents, manual overrides, retries and restored work.

**Contribution.** Tim Zlomke, author of [*Does It Still Stand?*](https://studio.moralclarity.ai/does-it-still-stand), contributed the Temporal Standing formulation, the separation of protocol outcomes from receiver enforcement, and the test in which material conditions change while the original grant remains unrevoked. WWAA extends that test to concurrent change, loss of an independent authority and recovery after a lost acknowledgement. The integration text, fixtures and product assessments are WWAA's responsibility.

A guest signs a booking while a room is open. The operator later closes the room without revoking the guest's grant. A receiver about to book it must refuse. A receiver that cannot establish whether the room is still open must hold. If the booking already committed before closure, a retry must preserve that fact and avoid booking again. These are three different recovery situations even though the signed request is identical.

<a id="37d-proposed-normative-text"></a>

## Proposed normative text

The [reading contract](#page-37) and [compatibility rules](#page-39a) apply. The three labels are semantic outcomes. They do not add fields to a signed record, change a receipt vocabulary, replace CORE-09 recovery or alter accepted agreements. Temporal Standing concerns a proposed action. Claimant standing to seek review remains governed by [DSP-005 and DSP-006](32-continuous-mesh-and-streets.md#page-393).

<a id="37d-ts-01-identify-the-consequence"></a>

### TS-01 / Identify the consequence

For each proposed consequence, the enforcing receiver MUST determine whether the authority relied upon still supports **this consequence at the point it can take effect**. Identify the principal and every delegation from the principal to the actor, account or tenant, original operation and intent, action, resource and unit or amount, purpose, audience, receiving owner, applicable terms, versions and scope. Bind all material dimensions for the profile. Reject changed bindings under the same identity before using any earlier decision or returning its result.

Accepted terms and mandatory profile duties MUST identify the material predicates, authorized sources, alternative and joint paths, effective order, validity and uncertainty rules, and permitted responses to gaps. A condition is material if its change could alter permission for this consequence. The accepted terms and mandatory duties also say which conditions belong to standing and which to a separate gate. Where they do not say, treat available budget, funding and an exclusive choice as separate gates. Either way the effect is withheld when the condition fails. The reason names the condition that failed. Authority passed on in steps depends on every step. Each delegation in the chain MUST still support the consequence. The owner of a limit that several delegates share MUST count all their open and completed operations against it. [RGT-005 and RGT-006](05-publisher-rights-and-use.md#page-124) already ask this of rights grants, and [HLD-013](39-conserved-decay-and-protected-commitments.md#page-504) of child agents under one mandate. A part set aside for one delegate alone needs no further count. Evaluate current facts under those rules. A later catalogue, unrelated accusation or preferred reviewer cannot silently replace them. A valid signature or an unrevoked grant alone cannot establish a mutable condition.


<a id="page-37e"></a>

[Folio 37e](../wwaa-master-specification-v5.6.3.pdf#page=46) · [Insert index](README.md#review-index)

<a id="37d-ts-02-determine-standing"></a>

### TS-02 / Determine standing

Before any new effect the receiver MUST determine exactly one outcome for the bound consequence. A malformed or unauthenticated request is rejected at intake and cannot invoke this procedure to obtain status or freeze a third party.

| Outcome | Required determination | Required behavior |
| --- | --- | --- |
| **PRESERVED** | Current, authoritative evidence establishes the required permission through use. | The standing prerequisite is met. Execution MAY proceed only if every other applicable gate also passes. |
| **DEFEATED** | The accepted rule conclusively excludes this consequence on established facts. | Refuse the attempt. No new dependent effect. Preserve the reason and applicable remedy. |
| **UNRESOLVED** | Neither permission nor its defeat can be established through use. | Hold the dependent action. No new dependent effect. Identify the missing determination, recovery owner and next permitted step. |

Evaluate the whole rule. A decisive failure of a mandatory condition can defeat an action even if another input is missing. Failure of one alternative with another path still uncertain does not prove defeat. Unordered, conflicting evidence about a required fact, an uncertain expiry boundary or a missing authority yields UNRESOLVED when the uncertainty affects the outcome. Apply the agreed conflict rule first. Never select the most permissive report by arrival order. Keep material reasons available within authorized views.

<a id="37d-ts-03-enforce-at-every-consequential-boundary"></a>

### TS-03 / Enforce at every consequential boundary

The receiver controlling the last point at which the consequence can be prevented MUST enforce the determination through that point. This includes irreversible disclosure, consumption of a right, release of value, an executable instruction or queue entry, and downstream dispatch. A genuinely inert draft or restricted audit entry can survive a refusal. A record that can independently cause the effect is consequential even if nobody has processed it yet.

If a material change takes effect first, the receiver MUST account for it. If the authorized effect takes place first, retain the historical result and assess further consequences separately. If ordering or continuing authority cannot be assured, the receiver MUST withhold the new dependent effect. If it may already have occurred, preserve the uncertainty and reconcile it. A later compensating action cannot turn a prohibited effect into a passing result.

An upstream decision covers only the boundary its owner controls. Each independent owner MUST enforce its own predicates for a claimed end-to-end path. A party relying on a remote condition MUST establish how it remains sufficient through use, including during disconnection. A cached positive, recent timestamp or local transaction alone supplies no such assurance. A previously assigned right can suffice only within its demonstrated scope, exclusivity, validity and failure bounds. Otherwise hold the dependent action and narrow the conformance claim.

<a id="37d-ts-04-retry-and-recovery"></a>

### TS-04 / Retry and recovery

1. Recover the original operation and its evidenced disposition before risking another effect. A timeout, restart, new transport identifier or change of agent MUST NOT create a second opportunity to spend or execute.
2. If no effect occurred and another attempt is permitted, the receiver MUST re-evaluate current standing through use. An earlier positive, an elapsed hold or restored connectivity cannot substitute. A prior terminal fence remains binding. Reopening requires the independently authorized procedure, if any.

<a id="page-37f"></a>

[Folio 37f](../wwaa-master-specification-v5.6.3.pdf#page=47) · [Insert index](README.md#review-index)

3. If an effect already occurred, preserve its original identity and result. Recovery MUST NOT execute it again or retroactively invalidate it. Releasing even an old receipt to an audience is a distinct disclosure with its own current authority. Account for later corrections and reversals when reporting current status.
4. If prior execution remains uncertain, reconcile under the original identity. Neither DEFEATED nor UNRESOLVED certifies non-use, cancellation, release, replacement, default or forfeiture. Keep outstanding exposure until the applicable owners provide sufficient evidence. A preserved standing decision cannot bypass this restriction.
5. Changes MUST NOT erase earned rights, restart review budgets or block independently authorized care, appeals and other disjoint work. Give authorized parties a bounded recovery route under the [uncertainty rules](#page-39b). Reviewers can determine facts within their authority. A vote cannot manufacture missing execution authority or downstream finality.

<a id="37d-ts-05-demonstrate-the-claim"></a>

### TS-05 / Demonstrate the claim

A conforming claim MUST demonstrate receiver enforcement under each supported failure and retry path. Show the permitted scope, applicable rule and evidence versions, relevant ordering or gap, decision and reason, and independently observable effects before and after each attempt. Include the authority responsible for recovery and the retained exposure. Use scoped references and the [agreed disclosure process](32-continuous-mesh-and-streets.md#page-395a). Public raw evidence, a public identity and a global clock are unnecessary.

Exercise the [conformance histories](appendix-p-implementation-audit.md#page-558b) or equivalent domain fixtures, including a successful control and a deliberately ineffective guard. Verify **zero new unauthorized consequences** at each boundary, including queued work, after crashes and on delayed delivery. A refusal log or final net balance alone is insufficient. Identify unobserved boundaries, untested assumptions and unsupported capabilities. Such gaps MUST preclude claims that depend on them.

<a id="37d-ts-06-separate-authority-to-enqueue-deliver-and-perform"></a>

### TS-06 / Separate authority to enqueue, deliver and perform

**Follow-up from Tim Zlomke.** His second review identified executable queues, downstream owners and callback misuse as the next places to falsify the rule. TS-06 through TS-08 are WWAA's proposed response. The implementation experiments remain review evidence.

Each participant MUST identify the last point at which it can prevent each consequence. Admission to an executable queue, surrender of control to a worker, disclosure to another audience and execution at an independent owner can be distinct consequences. Check each under its applicable conditions. A draft that cannot cause work may be retained. Making it executable requires a new determination. A lease that hands over a usable instruction is consequential even before a network send.

Before handing off authority, register the recipient, operation, unit and delegated scope under the accepted plan. A consumer that controls a consequential boundary MUST establish standing for that boundary through use, including delayed delivery, worker failover, dead-letter replay and restored copies. Correlate aliases with the original operation. Reject substitutions. A publisher confirmation, worker acknowledgement, local cancellation or elapsed lease MUST NOT substitute for another owner's result or terminal refusal. Apply [CLS-008–012](40-commerce-closure-and-replacement.md#page-733) and the [composition rules for independently effective paths](40-commerce-closure-and-replacement.md#page-734a).

Once delivery is possible, preserve exposure until the relevant owners establish what happened. Local suppression prevents only the work it still controls. A cancellation that wins at a receiver MUST exclude stale deliveries there. An execution that wins MUST survive a later cancellation request as a historical effect subject to any separately authorized remedy. A queue acknowledgement alone MUST NOT release downstream exposure, authorize a replacement or establish completion beyond the acknowledged queue operation.


<a id="page-37g"></a>

[Folio 37g](../wwaa-master-specification-v5.6.3.pdf#page=48) · [Insert index](README.md#review-index)

<a id="37d-ts-07-match-evidence-to-the-claimed-result"></a>

### TS-07 / Match evidence to the claimed result

The signer MUST limit a result to what the issuing owner can establish. An acknowledgement of accepted work can be final for that specific acceptance. It MUST NOT be represented as completion of a downstream obligation.

For a new execution or reversal, establish the required business outcome for the bound operation, owner and unit. Show the relevant prior state, the resulting state and that both belong to the same change. How this is shown is negotiated for each consequence. An owner that keeps its records private can use any agreed method of [RV-01 to RV-03](32-continuous-mesh-and-streets.md#page-395a), or offer an outcome that the relying party or an agreed observer sees for itself. Otherwise it MUST say that its signed word is the only evidence. An internal success message, an affirmative flag or a count alone is insufficient. The owner MUST prevent a success claim for an absent, rejected, mismatched or rolled-back outcome, including a downstream action that is still queued. Establish non-use affirmatively before certifying an unused fence. Account for conflicting business records, outstanding executable work and previously delegated paths. Missing evidence cannot prove absence.

When the outcome cannot be established, withhold unsupported finality, retain evidence and reconcile under the original identity. Never require an external effect to be rolled back merely because evidence delivery failed. Preserve the evidence level of legacy records. A new implementation cannot retroactively certify their creation. A signature attributes a claim to its issuer. Any stronger assurance requires the evidence and trust assumptions negotiated for that consequence.

<a id="37d-ts-08-state-and-falsify-the-enforcement-boundary"></a>

### TS-08 / State and falsify the enforcement boundary

A claim MUST distinguish model results, same-owner tests, separate processes and stores, and independently operated deployments. Identify the actual operators, failure domains, shared control assumptions and verification method in the permitted review record. A stable pseudonym is enough where the terms allow it. If common control behind two pseudonyms cannot be excluded, record that and make no claim of independence ([RV-01](32-continuous-mesh-and-streets.md#page-395a)). Public disclosure of operator identities is unnecessary. Demonstrating the stronger claim requires independently observable evidence from each relevant owner, including escaped work. Independent administration alone does not prove honest execution.

Test an interruption before and after each commit or other point of effect, competing deliveries, stale copies after cancellation, absent or contradictory business effects and a component that ignores the decision. Include a negative control where a validly signed outcome conflicts with an independent observation. A verifier MUST keep five questions apart: who made the statement, whether the consequence was permitted when it took effect, whether it happened, whether it was the right one, and whether the evidence is sufficient for this reliance. A valid signature answers only the first. If a required observation is unavailable, report that limit and withhold the dependent assurance. Do not invent a fourth standing state.

See the [follow-up cases](appendix-p-implementation-audit.md#558b-downstream-and-queue-cases), [research and experiments](../../../composition/DOWNSTREAM.md) and [two-operator exercise](../../../composition/downstream/EXCHANGE.md).

<a id="37d-who-each-clause-binds"></a>

## Who each clause binds

The classes are those of the [uncertainty contract](#page-39b).

| Clause | Class | Part with a different class |
| --- | --- | --- |
| CORE-102 | Invariant, for every implementation that claims CORE-101 | Which predicates are material and which sources count: agreement |
| TS-01 | Invariant, for every implementation that claims CORE-101 | How long evidence is valid: agreement |
| TS-02 | Invariant, for every implementation that claims CORE-101 | Who recovers, the next step and any deadline: agreement. The hold stays |

<a id="page-37h"></a>

[Folio 37h](../wwaa-master-specification-v5.6.3.pdf#page=49) · [Insert index](README.md#review-index)

| Clause | Class | Part with a different class |
| --- | --- | --- |
| TS-03 | Invariant, for every implementation that claims CORE-101 | The mechanism is free |
| TS-04 | Invariant, for every implementation that claims CORE-101 | What an attempt may cost: agreement |
| TS-05 | Only for a claim of conformance, on the supported paths | None |
| TS-06 | Invariant, for whoever hands work to a queue, a worker or another owner, and for whoever takes it up at an effect | The transport is free |
| TS-07 | Invariant, for the signer of a result | How the outcome is shown: agreement |
| TS-08 | Only for a claim of conformance, on the supported paths | None |

The histories, the model and the SDK checks are reference. Equivalent evidence is acceptable.

<a id="37d-reliance-by-the-next-owner"></a>

## Reliance by the next owner

Apply [proposed CORE-103](#page-37i) when consuming these results. Even when a receipt supports reporting a past action, its use for a new consequence requires a separate assessment. An authentic statement can describe unauthorized conduct. The [paired histories](appendix-p-implementation-audit.md#page-558f) test that distinction.

<a id="37d-implementation-freedom"></a>

## Implementation freedom

The protocol specifies the observable duty. It does not prescribe a transaction manager, database, journal, lock, lease, coordination service, signature suite, settlement engine, reviewer or SDK. A receiver can use any mechanism that meets its declared guarantees. If it cannot keep a condition valid through the effect, it can still support a narrower operation such as recording a draft for review.

See the [implementation review and reproduction instructions](../../../composition/STANDING.md) and [cross-profile impact matrix](../../../composition/UNCERTAINTY.md). The current proposal leaves earlier editions and negotiated encodings intact.

---


---


<a id="page-37i"></a>

[Folio 37i](../wwaa-master-specification-v5.6.3.pdf#page=50) · [Insert index](README.md#review-index)

# CORE-103 / Evidence and reliance

**Proposed shared requirement · 23 December 2026 · Integration review**

[Complete review Markdown](README.md#review-index) · [Application across WWAA](appendix-p-implementation-audit.md#page-553c) · [Conformance](appendix-p-implementation-audit.md#page-558f) · [Research](40-commerce-closure-and-replacement.md#page-748e) · [Integration and compatibility](#page-42c)

A guest and a payment processor see the same signed message from an inn. The guest can establish *the inn reported a cancellation*. The processor needs to know *whether a charge can still land*. Both can agree on the entire message and reasonably make different decisions. If the guest needs a place to sleep, separately funded help can proceed while the processor reconciles the charge.

**Every participant must be able to distinguish what it observed, what follows from those observations, what it accepts on trust and what remains undecided. Before a decision affects someone else, the parties need an agreed response to each material gap.**

Tim Zlomke's [Temporal Standing](#page-37d) asks whether an earlier grant still supports this act. The [downstream experiment](../../../composition/DOWNSTREAM.md) showed why a relying party also needs to understand a valid receipt's limits. WWAA proposes the following rule for every enabled profile, including a solo node. It applies to statements made to people as well as decisions made by agents.

<a id="37i-shared-requirement"></a>

## Shared requirement

Apply the [BCP 14 reading contract](#page-37a). The following requirement and ER-01 through ER-08 are normative within this proposal. Examples and model labels are illustrative. Existing signed records and edition identifiers retain their meanings.

**CORE-103.** Before relying on a claim for a consequential decision, the consuming owner MUST identify the exact proposition and proposed use, account for the available evidence and its limits, and show how the agreed rule permits that reliance. It MUST distinguish direct observations, derived conclusions, accepted trust assumptions, unresolved alternatives and the owner's authority to act. It MUST preserve that distinction across every transformation, handoff, retry and correction. An unresolved alternative is an answer that the evidence leaves open. It is neither the standing outcome UNRESOLVED of CORE-102 nor the review result INCONCLUSIVE.

**No stronger conclusion without a basis.** If two histories allowed by the stated failure assumptions give the relying party the same permitted observations but different answers to the material question, the party MUST NOT claim to have independently established that answer. It MAY obtain distinguishing evidence, narrow the claim, or rely on a specifically accepted assumption where the profile permits. Otherwise it MUST withhold the dependent action, account for outstanding effects and invoke the agreed recovery procedure. No agreement between participants can waive a protection owed to another party.

<a id="37i-what-must-survive-each-handoff"></a>

## What must survive each handoff

<a id="37i-er-01-bind-the-question-and-the-use"></a>

### ER-01 / Bind the question and the use

The consumer MUST bind every material item of this list: relying role, affected party or scoped handle, operation, original intent, tenant or compartment, terms, authority, unit, version, time or causal cut, purpose, proposed consequence and permitted audience. An item is material when a change in it could change this decision to rely. An item that is not material is recorded as inapplicable or covered by a profile default (ER-02). State the proposition precisely enough to identify a counterexample. Distinguish an event, its current effect, and whether it complied with the rules. Establishing one MUST NOT silently establish another.


<a id="page-37j"></a>

[Folio 37j](../wwaa-master-specification-v5.6.3.pdf#page=51) · [Insert index](README.md#review-index)

One observation can answer multiple authorized questions. Each reliance needs its own applicable decision. Changing the purpose, quantity, audience, authority, scope or consequence requires a fresh assessment. Preserve the original operation identity for recovery. A new assessment cannot mint a second entitlement.

<a id="37i-er-02-agree-on-evidence-and-failure-handling-before-commitment"></a>

### ER-02 / Agree on evidence and failure handling before commitment

For each decision, parties MUST be able to select or refuse a compatible policy. One disclosed policy is enough if it can be refused (UNC-01). A local policy is sufficient for a local effect. For shared obligations bind the accepted version, required and alternative predicates, applicable priority or conflict rules, authority per predicate, permitted assumption and its risk bearer, maximum exposure, challenge rights and fallback. Bind material clock uncertainty, source coverage, independence requirements, retention, permitted disclosures, deadlines, appeal, remedy, exit and amendment rules under [UNC-01 through UNC-03](#page-39b). Record inapplicability explicitly or by an unambiguous profile default.

A public, private, human or automated decision procedure MAY be chosen. A provider MUST reveal the powers, evidence limits and material dependencies the parties need to evaluate the bargain. It can keep implementation details private. If an opaque service cannot meet an obligatory check, refuse that use. No marketplace, client default, reputation score, majority or capital position confers an automatic exception. After acceptance, a party MUST NOT change shared criteria unilaterally or apply a new assumption retroactively.

<a id="37i-er-03-preserve-the-basis-of-the-conclusion"></a>

### ER-03 / Preserve the basis of the conclusion

For each material premise retain, within permission, the source of authority, what was observed, by whom or by what method, scope, provenance, effective and observation order, inputs actually used, coverage, corrections and material limitations. Identify the rule and version that derive the conclusion. Identify separately any premise accepted on trust, who accepts the risk and what would invalidate that acceptance. A supported independent observation still depends on its stated measurement and failure assumptions.

A signature can establish authorship of a scoped statement. A proof can establish the relation it checks over the bound inputs. A successful callback can establish a return value. Each stronger claim, including input completeness, real execution, compliance, finality, or absence of another effect, requires its own basis. For absence across a set or a universal conclusion the verifier MUST establish the relevant population, time range, completeness and authority over all executable paths, or an equivalent enforceable exclusion. A single authoritative counterexample can refute a conjunction. A closed room defeats the claim that it was allocated while open, even when actual allocation remains unknown. A missing row, silent witness or single view of a log cannot alone establish non-use.

<a id="37i-er-04-compose-evidence-without-counting-it-twice"></a>

### ER-04 / Compose evidence without counting it twice

A verifier MUST evaluate admissibility, provenance, authority and independence for the exact question. Exclude unrelated or unauthenticated inputs from decisions. Preserve authorized reports of material contradictions for review. A bare allegation cannot block an unrelated action. Distinguish a supported negative from missing, stale, inaccessible, out-of-scope, contradictory and unobservable evidence. A failed assurance test does not show that the underlying claim is false (CORE-05).

Derived facts MUST carry forward all material assumptions and limits of the premises they actually use. Every required premise needs support. Each alternative must be complete on its own under the agreed rule. Combining sources can yield a stronger conclusion only through an identified inference with sufficient joint coverage. Do not combine incompatible branches, revisions, units or times. Reports with overlapping dependencies MUST NOT count as independent for the shared failure. Unknown independence cannot fill a required seat. Circular reports need an external evidentiary basis. A relay, translation, summary, model vote, score or repeated signature cannot create one.


<a id="page-37k"></a>

[Folio 37k](../wwaa-master-specification-v5.6.3.pdf#page=52) · [Insert index](README.md#review-index)

<a id="37i-er-05-separate-reliance-permission-and-result"></a>

### ER-05 / Separate reliance, permission and result

Before a dependent effect, its owner MUST decide whether the evidence suffices under the applicable policy and record the reason. Establish current standing and every other required gate at the last controllable point under [CORE-102](#page-37d). Verify that assumptions remain valid through use. A positive appraisal alone grants no authority. A trusted assertion MAY support a bounded action specifically negotiated on that basis. It MUST remain labelled as an assumption wherever material and MUST NOT replace a mandatory observation, independently controlled reservation, final disposition by the owner of the effect or current authority.

Record the act actually attempted, its disposition and the residual exposure separately. If it may already have occurred, reconcile under the original identity before another attempt. Refusal of a new attempt cannot certify an earlier attempt unused. An adjudicator may issue a binding award under the contract even if the original fact remains disputed. Report the basis as an award. The adjudicator does not thereby acquire any other owner's power to execute it.

<a id="37i-er-06-handle-disagreement-silence-and-surprise"></a>

### ER-06 / Handle disagreement, silence and surprise

When a necessary premise fails, conflicts, becomes unverifiable or falls outside the accepted failure model, the owner MUST withhold the dependent irreversible step unless another authorized path is complete under the agreed rule without that premise (TS-02). Apply the agreed conflict procedure and [bounded recovery rules](#page-39b). Preserve unresolved exposure, reasons, available remedies and disjoint safe work. State which fact would change the outcome, who can obtain it and when the next permitted response is due. A party MAY decline a new risk. It MUST NOT use that choice to erase an existing duty (TS-04).

A deadline can end a provisional restriction or trigger a separately agreed remedy. It cannot prove an unobserved event. Do not renew delay, evidence, disclosure or payout budgets by changing keys, providers or forums. Where recovery is impossible under current terms, report the specific unresolved obligation and permitted escalation. No finite completion promise follows from indefinite loss of an authority.

<a id="37i-er-07-restrict-disclosure-and-allow-challenge"></a>

### ER-07 / Restrict disclosure and allow challenge

The relying owner MUST expose to authorized affected parties an intelligible basis for a material decision, its limits, the operative rule, remaining exposure and a meaningful challenge route, within the agreed visibility ceiling. Use scoped references, coarsened facts or authorized predicates where sufficient. A checkable process does not require a public identity, a public transaction graph or public raw evidence. Where the privacy profile sets a disclosure budget, the owner MUST count the overlapping disclosures that it knows of against it (RV-03). A general defense against combined questions remains research. Access to a conclusion MUST NOT imply access to its inputs.

If a recipient cannot inspect a premise, identify the remaining trust dependency or provide a permitted substitute. Redaction that hides an essential qualification MUST narrow the claim or prevent its use. If adequate challenge is impossible, the owner MUST withhold the affected automatic adverse decision. Apply [RV-01 onward](32-continuous-mesh-and-streets.md#page-395a) to private review and appeal. Never widen access or require human inspection solely because a private check failed.

<a id="37i-er-08-correct-forward-and-demonstrate-the-limit"></a>

### ER-08 / Correct forward and demonstrate the limit


<a id="page-37l"></a>

[Folio 37l](../wwaa-master-specification-v5.6.3.pdf#page=53) · [Insert index](README.md#review-index)

Preserve the permitted basis at decision time and append linked corrections. Distinguish what existed, what was visible, what was read and what was later learned. Each owner that relied on the corrected record MUST reassess its own dependent uses, including local caches and imported exports, at its next consequential boundary. The accepted terms can require a notice and an earlier check. CORE-101 already demands a sufficient guarantee at the point of use. Preserve earned rights, actual past effects and explicitly disputed liabilities for the applicable remedy procedure. Rejoining histories does not compel agreement. A successor MUST be able to determine which predicates it can recheck, which require trust, and which are now unavailable. Follow lawful retention, erasure, and evidence limits. Expired evidence cannot certify a new claim.

Where somebody claims conformance for an enabled composition, the review record MUST identify the operators, or the stable pseudonyms that the terms allow, and the relevant control dependencies to the authorized reader of that record (TS-08). Where common control behind pseudonyms cannot be excluded, the record says so and claims no independence. A dispute reviewer does not learn a real-world identity from it by default (RV-01). Include decision rules, covered failures, observation method, limits and recovery behavior. Demonstrate the [paired histories and negative controls](appendix-p-implementation-audit.md#page-558f) or equivalent domain cases. Distinguish model tests, implementation tests, independently observed deployments and untested premises. An example or model does not qualify a service.


<a id="page-37m"></a>

[Folio 37m](../wwaa-master-specification-v5.6.3.pdf#page=54) · [Insert index](README.md#review-index)

<a id="37i-who-each-clause-binds"></a>

## Who each clause binds

The classes are those of the [uncertainty contract](#page-39b). A local record is enough for a decision that affects nobody else, so a node run by one person can meet every invariant. Whoever is affected by a decision keeps their rights under ER-07. Words in lower case explain a duty and add none.

| Clause | Class | Part with a different class |
| --- | --- | --- |
| CORE-103 | Invariant, for a reliance that a consequential decision uses | Which failures the parties admit: agreement |
| ER-01 | Invariant, for that relying party | Which items are material, and the default for the others: agreement |
| ER-02 | Invariant: a policy can be refused, a provider reveals the limits of its offer, accepted criteria do not change unilaterally | The chosen predicates, sources, clocks, retention, remedy and exit: agreement |
| ER-03 | Invariant, for a claim that something is absent or that a statement holds for all cases | What to keep for an ordinary premise follows from CORE-103 |
| ER-04 | Invariant, for anybody who uses evidence in a decision | How many independent sources are needed: agreement |
| ER-05 | Invariant, for the owner of the dependent effect | Which evidence is enough for which use: agreement |
| ER-06 | Invariant, for that owner | The procedure for a conflict and its deadlines: agreement |
| ER-07 | Invariant, where a material decision affects another party | How much is visible and the route of a challenge: agreement. A disclosure budget: profile |
| ER-08 | Invariant for corrections and for telling a successor what it can still check | The review record with its operators: only for a claim of conformance |

<a id="37i-minimal-implementation"></a>

## Minimal implementation

A solo node might keep one local record saying which revision it read, which rule it applied, which authority it assumed, why it refused promotion and what would allow another attempt. A multi-party decision can reuse linked records held by separate owners. The duty concerns the recoverable meaning. It does not require another network request, a universal evidence store, a score, a new wire field or a permanent copy of private inputs.

The [application matrix](appendix-p-implementation-audit.md#page-553c) shows how the same rule changes across profiles. The [integration notes](#page-42c) specify placement, compatibility and how to build the combined master.

---

<a id="page-38"></a>

## One owner for each architectural contract

<sub>[PDF page 38](../wwaa-master-specification-v5.6.3.pdf#page=55) · section key `master_ownership`</sub>

**Proposed v5.6.1 application** · [37a / CORE-COMPOSITION](#page-37a) · [38a / Who can make a fact hold?](#page-38a)

The proposed suite includes commerce and logistics explicitly; its modules share a charter and interface registry.

| Canonical module | Owned contract | Dependencies / boundary |
| --- | --- | --- |
| CHARTER-5.5 | Scope, economic constitution, shared contracts, profile negotiation and audit. | Preserves prior accepted terms and actual institutional authority; executes no other owner's privileges. |
| SPINE-2.0 | Memory, revisions, provenance and governed source/physical observations. | Owns local admission; distinguishes provenance DAG from active material/risk graphs. |
| WWAP-2.0 | Exchange, rights/grants, price/scarcity, PER exports and error semantics. | Uses SPINE evidence, ROUTE discovery and VOUCH money; issuer and verifier authority stay separate. |
| WWAP-ROUTE-1.0 | Advertisements, eligible discovery, AAS/PCT/EFIB and referrals. | Cannot authorize spending, publication, physical delivery or promotion. |
| WWAP-COMPUTE-1.0 | Jobs, models, leases, metering, streams and execution evidence. | Uses WWAP contracts and VOUCH; evidence is not answer truth. |
| EIGENVOUCH-2.0 | Evidence admission, scoped propagation, outcomes and evaluation profiles. | Includes FINANCE-EVAL; no unilateral trading, posting or memory authority. |
| VOUCH-2.0 | Assets, holds, use, carrying, bonds, CLEAR, Commons, HCE and border reserves. | Posts accepted money effects; internal allocation does not alter protected external obligations. |
| WWAP-COMMERCE-1.0 | Orders, work, care/eligibility, resources, migration and enclave policy. | Owns service/case state; separate reviewers, SPINE, RIGHTS, LOGISTICS and VOUCH retain authority. |
| WWAP-LOGISTICS-1.0 | Capacity, itinerary, custody, handoff evidence and carrier obligations. | Physical condition and liability require their own evidence and review. |
| WWAAA-1.0 | Daemon/UI, capture, Ask, claims and delegated actions; STREETS client. | Composes services through bounded brokers; no universal signing key or fictional ledger. |

PRICE, RIGHTS, SCARCITY, ORIGIN, FINANCE-EVAL, LABOR, ECOLOGY, SYSTEMIC, MIGRATION, CARE, CARE-ELIGIBILITY, CONTINUITY, ENCLAVE, BORDER, EXECUTION-ATTESTATION, PER, CLIENT, ARCHIVE, PARTITION, DISPUTE and SPINE-ATTEST retain their owners. Chapters 34–40 add continuity, workflows, assurance, indexed holds and commerce closure. Each object retains one authority.

> **SHARED AUTHORITY RULE**
>
> SPINE decides what becomes approved memory. The owner decides disclosure and purchasing authority. Each service decides admitted work. VOUCH records authorized economic effects. Review authorities decide remedies. A score, match, signature or routing advertisement cannot substitute for these decisions.

---

<a id="page-38a"></a>

## Who can make a fact hold?

<sub>Proposed v5.6.1 · Shared contracts · [Folio 38a](../wwaa-master-specification-v5.6.3.pdf#page=56) · section key `v561_38a`</sub>

### Dependency graph / one private booking choice

![Three owner decisions feed one admission](https://github.com/worldwideagent/wwaa-spec/raw/883172921d555d7c9c12002237cd92ab3a8e4e06/docs/v5.6.1/figures/dependency.svg)

**Three owner decisions feed one admission**

- Order authority → Service obligation → Need remains?
- Inventory writer → Capacity released → No overlap?
- Payment authority → Enforced disposition → Budget survives?
- Choice authority → All facts plus mandate → Admit once or wait

A line indicates reliance. Each owner answers a different question. Which service was accepted? Is capacity still assigned? Can the instruction still charge? Can another worker spend the same right? A gateway may report several answers only to the extent it controls or verifies each path.

### CORE-101 application / authority

The provider of each relied-on fact MUST identify the final writer, the exact effect and resource, the covered epoch, the time or causal bound, surviving obligations and recovery procedure. The relying owner MUST check the supplied evidence against its own transition conditions. Record the version of both sides, any delegated path and the failure of either side.

For a dependency cycle, identify the initial funded rights and the point where each claim becomes enforceable. A set of mutually conditional promises MUST NOT authorize an effect without a valid ordering, reservation or other mechanism that establishes its prerequisite.

> CHARTER owns the test of composition. The order, inventory, payment, SPINE admission and private choice owners each keep their own invariant. An audit record identifies the enforcing party. Recording the fact cannot confer that party's power.

Related folios · [38](#page-38) · [51](#page-51) · [93](#page-93) · [97](01-concept-and-architecture.md#page-97) · [102a](02-memory-and-provenance.md#page-102a) · [735a](40-commerce-closure-and-replacement.md#page-735a) · [553a](appendix-p-implementation-audit.md#page-553a)

<a id="page-39"></a>

## Five deployment bundles / explicit capabilities

<sub>[PDF page 39](../wwaa-master-specification-v5.6.3.pdf#page=57) · section key `master_profiles`</sub>

**Proposed v5.6.1 application** · [37a / CORE-COMPOSITION](#page-37a) · [39a / Qualify the enabled combination](#page-39a)

Retain a simple entry point while allowing independently useful roles and payment rails.

| Bundle | Required baseline | Optional roles; qualification boundary |
| --- | --- | --- |
| P0 / Solo | Owner-controlled capture, SPINE revisions, local Ask and policy. | SQLite or PostgreSQL under its tested profile. ORIGIN extraction and model execution are optional capabilities. |
| P1 / Core | P0 contracts plus HTTPS exchange, scoped quotes, local ledger and recoverable operations. | Three-tenant pilot. Selected external rails can be added here without compute sharing or a native asset. |
| P2 / Mesh | P1 plus signed route advertisements, bounded forwarding and federated identity/policy. | Compartment branches, semantic routing and specialized proofs are separately negotiated capabilities. |
| P3 / Cooperative services | P1/P2 contracts plus explicitly selected compute and/or obligation-clearing roles. | Whole-model workers and CLEAR are separable. No mandatory MinionS, TOPLOC, speculative pipeline or particular legal form. |
| P4 / Commons stewardship | Core contracts plus funded program, instrument, reserve and governance roles where adopted. | KNC, grant policy and redemption require independent qualification. Public commerce, logistics and external payments do not require P4. |

Bundles guide deployment. Chapter 39 separately qualifies VOUCH-COMMONS-DECAY/1.0 and VOUCH-HOLD/1.1. Care, enclave, PER, STREETS, attestation, fork and workflow profiles qualify separately. Chapters 36/38 govern PQ claims, successor suites and legacy migration. P1 needs no KNC, biometrics, factory keys, public gateway or custom ZK. Signed receipts remain available. An optional PER readiness gate applies to new admissions under accepted terms, never existing protected payments.

**PROPOSED NEGOTIATION SHAPE / VERSIONS MUST BE RESOLVED**

```
capabilities = {
  "bundle": "P1-core", "suite_revision": "5.5-draft-0.1",
  "wire_profiles": ["wwap:exchange:<pinned-version>"],
  "roles": ["consumer", "knowledge-publisher"],
  "optional_profiles": [],
  "asset_registry_digest": "<registry-digest>",
  "unsupported_required_profile": "reject-before-acceptance"
}
```

No provider may advertise an assurance merely because it can parse its fields. Compatibility requires a tested encoder/decoder, exact semantics, authority checks and recovery behavior. A client requests required and optional features separately; a fallback needs renewed consent if it changes rights, cost, recipients or proof obligations.

WWAP-COMMERCE-CLOSE/1.0 is an optional evidence profile for Chapter 22. Automatic replacement of uncertain purchases is subject to the shared requirements on p. [728](40-commerce-closure-and-replacement.md#page-728).

---

<a id="page-39a"></a>

## Qualify the enabled combination

<sub>Proposed v5.6.1 · Shared contracts · [Folio 39a](../wwaa-master-specification-v5.6.3.pdf#page=58) · section key `v561_39a`</sub>

### CORE-101 application / scope at negotiation

The claim MUST name the operations, versions, capabilities, failure assumptions and dependencies that can actually run together. The following examples identify review points. P0 through P4 retain their existing definitions and dependency choices on folio 39.

### P0 / Solo

Check policy, capture, revision, withdrawal and promotion together even with one user on one machine. If a local model or origin extractor runs, include its outputs and privileges. A deployment with neither incurs no duty to install them.

### P1 / Core and P2 / Mesh

P1 binds quote, terms, local ledger, external effects and recoverable status where enabled. P2 includes the selected route, forwarding and identity policies. A routable endpoint supplies no separate authority to disclose or spend.

### P3 / Cooperative services and P4 / Commons

For P3 test the enabled worker, clearing or combined path. For P4 include the instrument, funded programme, reserve and governance owners actually relied upon. Independently selected care, border, evidence, continuity, assurance and indexed funding profiles retain their own gates.

### Publication and wire versions

v5.6.1 identifies a proposed publication. WWAP-COMMERCE-CLOSE/1.0 retains its wire identifier and existing meaning. A party MUST establish support for the added duties separately before relying on them. Where that requires new critical semantics, negotiate a supported extension or new profile explicitly. Preserve the earlier version and decline the dependent action if agreement is absent.

> No universal coordinator, lock, rail, key, asset, identity, online registry, proof system or new mandatory service follows from CORE-101. A composition with an unqualified dependency stays outside the claim.

Related folios · [37](#page-37) · [39](#page-39) · [95](01-concept-and-architecture.md#page-95) · [365](31-lean-core-and-hyperscale-work.md#page-365) · [366](31-lean-core-and-hyperscale-work.md#page-366) · [475a](37-mathematical-models-and-verification.md#page-475a) · [558a](appendix-p-implementation-audit.md#page-558a)


---


<a id="page-39b"></a>

[Folio 39b](../wwaa-master-specification-v5.6.3.pdf#page=59) · [Insert index](README.md#review-index)

# Participant choice and bounded uncertainty

**Proposed application of CORE-101 for the next WWAA review, 23 December 2026.** This text is for incorporation across the charter, contract formation, recovery, clearing, disputes and conformance. The UNC labels are local review identifiers. Existing editions, signed agreements and wire formats keep their original meaning.

Read the companion [private evidence and independent review clauses](32-continuous-mesh-and-streets.md#page-395a). They specify how parties can choose a procedure without choosing the eventual panel, what reviewers may learn, and when even unanimous agreement is insufficient.

At the point of use apply [proposed CORE-102 on Temporal Standing](#page-37d) alongside UNC-02, UNC-04 and UNC-05. A refusal or hold for a new effect leaves any earlier uncertain execution under recovery. Every substituted provider and every new disclosure needs its own assessment.

Apply [proposed CORE-103](#page-37i) to the decision to rely on an observation. Parties may select different evidence procedures. A recipient must preserve any material limitation and its own reason for acting.

<a id="39b-why-this-belongs-in-the-protocol"></a>

## Why this belongs in the protocol

Connectivity, cooperation and agreement can all end. Two communities can exchange the same history after years apart and reach different decisions about a scientific withdrawal, a service or a debt. Neither community should have to adopt the other's software or tribunal to preserve what happened.

Participants choose who can decide, how to settle, how to contest a decision and what happens if that decision maker disappears. WWAA defines what must survive those choices. A participant should be able to say no before committing, see the limits of the promises being made, and take an unresolved case elsewhere when the accepted rules allow it.

Consider a guest who signs a booking and loses contact with the host. A payment provider could still capture the charge. The parties can arrange a second provider, a funded accommodation guarantee or independent review ahead of time. None of those choices makes a missing bank response evidence that the charge is dead. The guest can still obtain help while the original exposure stays visible.

<a id="39b-proposed-text"></a>

## Proposed text

Capitalized requirements below apply to implementations claiming this proposed contract under CORE-101. All supported effects require an explicit failure posture. Simple operations can meet it with a local rule. An independent settlement engine, remote adjudicator or particular data structure is optional.

The [class of each clause](#39b-who-each-clause-binds) says whom it binds. A clause of a negotiated profile binds only parties that agreed to this profile for the effect. A clause of the agreement lists what the parties decide for themselves.

<a id="39b-at-negotiation-and-acceptance"></a>

### At negotiation and acceptance

**UNC-01. Participant choice.** An implementation MUST let a participant refuse an offered settlement procedure, decision authority, evidence policy, dispute forum or exit method. Where it supports more than one, it MUST let the participants choose among them. Supporting only one is allowed when this is disclosed. Candidates MAY be open source, proprietary, cooperative, manual, multi-party or entirely local. No client, directory, default provider, founder, SDK, ranking or economic observer gains authority by its position. Disclose fees, dependencies, operator conflicts, data access, review costs, supported alternatives and material exit restrictions before acceptance. A party MAY decline a candidate. If no acceptable method exists, stop before binding new work. A participant cannot force a counterparty to support every method.


<a id="page-39c"></a>

[Folio 39c](../wwaa-master-specification-v5.6.3.pdf#page=60) · [Insert index](README.md#review-index)

**UNC-02. Portable terms.** For each effect, the accepting parties MUST bind the procedure and version, material configuration, decision scope, authoritative writer, testable result or adjudication rule, finality assumptions, evidence format, remedies and amendment process to the accepted terms. Identify mandatory protections inherited from other profiles, including third-party claims. Use the negotiated canonical representation and retain the permitted bytes. A mutable URL, brand name or hash without obtainable terms is insufficient. Reject unsupported critical behavior. Incompatible private procedures require a separately identified profile and explicit consent. They MUST NOT claim conformance with a profile whose requirements they omit.

The provider MAY keep its internals private. It MUST expose sufficient evidence and observable behavior for the agreed assurance level, including portable status and recovery. If a result depends on an opaque decision maker, say who must be trusted and what a successor can independently verify. A party can choose that trust assumption, subject to profile requirements. A provider cannot describe an unverifiable result as independently reproducible.

**UNC-03. Per-effect fallback.** Before accepting the effect, record the following fields or their profile equivalents. A field is compulsory when an enabled profile, a mandatory duty or the accepted terms use it. A missing compulsory field MUST withhold the dependent commitment. Explicitly mark the other fields as inapplicable. A simple purchase can name one profile that settles most of them.

| Contract decision | Minimum content |
| --- | --- |
| Scope and authority | Original operation, domain, unit, revision, affected rights, parties and delegates, final writer per effect, generation and downstream coverage |
| Evidence | Sources, authority, freshness and clock uncertainty, independence assumptions, acceptable alternatives, contradictions and correction rules |
| Exposure | Asset, precision, quantity, peak loss or capacity, existing reserves, independently controlled limits, funding owner and shortfall treatment |
| Deadlines | Acceptance, service, review, notice, outage, funded horizon, response and escalation clocks with separate consequences |
| Dispute | Standing, adjudicable predicate, scope of interim relief, review authority and cost, confidentiality, conflicts, challenge, appeal and accessible human route |
| Continuity | Allowed independent work, protection of earned rights, separately funded assistance, export scope and custody, refusal and provider exit |
| Surprise | Which automatic actions stop, who may investigate, next status time, maximum provisional restraint and amendment authority when no listed contingency applies |

<a id="39b-when-facts-are-incomplete-or-contested"></a>

### When facts are incomplete or contested

**UNC-04. Separate facts from powers.** For each relied-on fact distinguish at least satisfied, established negative, missing, stale or uncertain time, conflicting, and outside the authority's scope. Preserve the material reasons together. Reject malformed inputs at the trust boundary. An authenticated observation proves only the statement within its scope. Group corroboration by independently supported origin. Cloned reports, affiliated validators and aliases MUST NOT multiply evidence weight. Where independence is required but unproven, withhold that inference. A raw accusation has no unilateral power to freeze money or silence unrelated activity.


<a id="page-39d"></a>

[Folio 39d](../wwaa-master-specification-v5.6.3.pdf#page=61) · [Insert index](README.md#review-index)

**UNC-05. Unanticipated conditions.** If an event fits no accepted rule, a required fact is unresolved or the declared fault model fails, the responsible owner MUST withhold the dependent irreversible action at its last controllable point. Record in-flight effects, including those already beyond that point. Preserve existing exposures, remedies, scoped status, authorized export and unrelated safe work. Supply a recovery record with original identifiers, affected units, known facts, gaps, remaining exposure, current owner, next review and permitted actions. A new event type cannot appoint a fallback, infer permission or silently turn a recommendation into a commit.

A review deadline triggers the agreed status, assistance or escalation step. A temporary restriction MUST end at its own bound unless independently renewed under valid, funded terms. A deadline MUST NOT establish a separate effect's non-use. An optimistic completion rule may decide only the predicate explicitly assigned to it, under the accepted notice and outage conditions. If the final owner never answers, the effect may remain unresolved indefinitely. Report that risk at acceptance. An operator unable to tolerate it must obtain an enforceable alternative or decline.

**UNC-06. Bound the cost of dissent.** Within one order, or within the scope of one agreed dispute profile, the authorized owner MUST aggregate provisional amount, elapsed restraint, review spend and retry limits over the same underlying exposure. Count review spend for each party. Keep the agreed appeal allowance of each party in a budget of its own. Use a canonical loss group grounded in the obligation, beneficiary, unit, protected interest and cause. Refiling, new keys, parallel forums, assignment, filing an appeal, migration and restore MUST NOT by themselves renew those budgets or extend a restraint. Only the independent authority named in the terms can extend a restraint under UNC-05. Each extension has its own end and funding and counts toward the maximum total restraint in the accepted terms. Reserve a funded route for good-faith challenges and protected reporting. Exhaustion triggers independent escalation and ends unsupported restraint. A party cannot spend another party's appeal allowance by flooding intake. Keep distinct harms and separately funded urgent help available. Provide correction and appeal of false grouping. Suspected affiliation alone is insufficient to impose sanctions.

**UNC-07. No gain from ambiguity.** Parties MUST NOT infer new authority, release, forfeiture, credit, standing, payout or trust from the absence of required evidence. An outcome that the parties signed in advance for this case is a term of their agreement and is not inferred. It can say, for example, what happens to the payment of one order when a named event or decision has not arrived by a stated time. It applies only to the amounts and rights that the agreement names. It MUST NOT be read as evidence that an independent effect did not occur. Record obstruction separately under the agreed proof and review rules. A party controlling missing evidence cannot appoint itself the sole judge or earn a delay premium for withholding it. Penalties require attributable conduct, a covered duty, notice, decision and bounded recourse. A reversed decision or honest disagreement alone is insufficient. Preserve confidential reporting and independent assistance even if an economic claim is denied.

<a id="39b-money-rejoining-and-exit"></a>

### Money, rejoining and exit

**UNC-08. One loss and one recoverable amount.** Before an automatic compensating draw, an authoritative owner MUST reserve against the same loss across every source that it controls, can observe or has been told of. Consider refunds, chargebacks, insurance, warranties, awards, subrogation and pending external instructions. State before acceptance which of these sources the owner cannot observe. The accepted terms MUST say who reports a recovery from such a source and who returns an excess. Use an exclusive writer or enforceably disjoint sublimits. Link aliases and correlated receipts to the original fact. A copied journal or unsigned forecast cannot enforce exclusivity. Disclose any unenforceable cross-rail overlap. If the observable sources cannot be shown to be disjoint, withhold the draw or obtain independently funded, separately authorized assistance. A source that nobody disclosed and the owner could not observe does not by itself block a draw.


<a id="page-39e"></a>

[Folio 39e](../wwaa-master-specification-v5.6.3.pdf#page=62) · [Insert index](README.md#review-index)

For one asset and one compensatory loss, let L be the adjudicated eligible loss, R verified net prior recoveries from all observed or reported sources, U pending draws from those sources that can still succeed and F independent available backing after settling prior payments and reserving U. The next additional automatic draw MUST obey

```text
0 <= additional_draw <= min(F, max(0, L - R - U))
```

Serialize this comparison with reservation and event identity. Count each payment once. A late independent credit MUST remain visible even when it creates excess. Report actual excess and potential overlap separately, stop further duplicative awards and open authorized reconciliation. Do not silently claw back, discard an external fact or finance the difference from protected reserves. Distinct contractual damages need a distinct basis and funding.

**UNC-09. Preserve allocation semantics.** Pin the asset, exponent, eligible pool, graph, beneficiary identities and ordering, weights, zero-weight policy, rounding boundary, tie rule, residual recipient and algorithm version at use. Verify accepted test vectors before claiming equivalent deterministic engines. Before an engine divides an amount automatically, it MUST check that it implements the complete rule that the accepted terms bind. If the rule is missing, unknown or different, the engine MUST NOT post any part of the division. The whole amount stays reserved, and the parties see why. Equal weights, or equal results for a round amount, do not show equal rules. A method permitting multiple valid outcomes MUST specify the admissible set and the binding selection event. Once selected, replay that event. If engines disagree, retain original earned claims and quarantine the disputed delta where safely separable. Prevent selection after observing the more favorable answer.

**UNC-10. Rejoin without compulsory agreement.** Exchange only permitted evidence. Preserve concurrent histories, exact view and write frontier, causal gaps, authority at decision time and later corrections. Record receipt, visibility, actual use, notice and local recognition separately. A converged document does not confer admission, retrospective consent, a collectible debt or authority to reverse an earlier payment. A recognized common finding still needs member-specific effect authority. See [REC-01 through REC-10](34-fork-conservation-and-inter-branch-continuity.md#page-438b). Automerge is one possible implementation.

**UNC-11. Exit and substitution.** Participants MUST be able to export permitted canonical state, pinned terms, operation and evidence references, outstanding rights, obligations, review budgets, accepted rulings and unresolved effects. Retain recoverable bytes or disclose availability dependencies before acceptance. A proprietary extension MUST NOT be the sole means of exercising a promised portable right. Test recovery with an independent reader. Protect privacy and third-party rights throughout.

A replacement requires the pre-authorized choice or a valid amendment by all required parties. Check scope, status, equivalent semantics, destination acceptance, unsettled effects, any required external approvals and exclusive writer cutover. Serialize the generation change with the owner and recheck before dispatch. If the incumbent is unavailable, a successor MAY reconstruct permitted history. It MUST NOT spend from a copied balance or reissue a live authorization. An unfenced writer leaves the affected operation read-only. New work can use a different contract and disjoint resources. No party acquires a unilateral right to abandon debt or rewrite settled terms.


<a id="page-39f"></a>

[Folio 39f](../wwaa-master-specification-v5.6.3.pdf#page=63) · [Insert index](README.md#review-index)

**UNC-12. Evidence for a claim.** For each enabled composition, owners MUST demonstrate at least a permitted trace, denial, missing and conflicting evidence, unexpected input, and reordered and duplicated delivery. Where the composition has these functions, they MUST also demonstrate withdrawal before use, recovery across a writer change and an exit attempt. Otherwise the claim names the function that is absent. Include a refusal or counterexample when a necessary premise is removed. Name every remaining trusted party and excluded failure. A test of a helper, an observed signature or a model replay alone cannot qualify a deployment.

<a id="39b-a-worked-contract-and-the-limits-of-the-promise"></a>

## A worked contract and the limits of the promise

In the [booking fixture](../../proposals/uncertainty/booking.json), the parties choose engine A, pre-approve B and name separate review and appeal procedures. A different provider requires an amendment. Choosing no backup is also valid. These are symbolic inputs to a narrow model, not executable permissions. The clock starts at tick 100, review ends at 110, and the terms give each party three review units, two units that only its own appeal can use, and a four-unit interim hold in total. An appeal is possible until 120. Refiling at 109 buys no extra time. These terms allow no extension, so the additional restraint ends at 110. An unresolved rail instruction remains reserved.

For a ten-unit recognized loss, six units of separately funded relief are in flight. A seven-unit bank refund arrives independently. Three units are now at risk of duplicate recovery. If the relief owner fences the six, at most three can be reserved again. If all six settle, the book shows thirteen received, three excess and zero new capacity. The protocol can prevent a second authorized draw under one writer. It cannot make two independent rails share a transaction by naming them in a contract.

For a second example see the [allocation comparison](../../../composition/INTEGRATION.md). At three units, two implementations of a nominal 70/28/2 split conserve the same total but disagree about one beneficiary. A provider change must preserve the accepted allocation rule even when the new provider would choose differently for new business.

<a id="39b-who-each-clause-binds"></a>

## Who each clause binds

**Invariant** binds every implementation that claims this contract. **Profile** binds parties that negotiated the named capability. **Agreement** is decided by the parties in their terms. **Reference** describes the programs in this repository, which bind nobody. **Research** is not yet proposed as a requirement.

| Clause | Class | Part with a different class |
| --- | --- | --- |
| UNC-01 | Invariant | Which methods are offered, their fees and disclosures: agreement |
| UNC-02 | Profile, for terms that another party must be able to carry on | Rejecting unsupported critical behavior and claiming only what was met: invariant |
| UNC-03 | Agreement | Withholding when a compulsory field is missing: invariant |
| UNC-04 | Invariant | The list of reasons is a minimum for profiles with a diagnosis. Others need only satisfied, established negative and unresolved |
| UNC-05 | Invariant | Fields of the recovery record: profile. Deadlines and optimistic completion: agreement |
| UNC-06 | Profile, for provisional restraint and paid review | Amounts, times and routes: agreement |
| UNC-07 | Invariant | Assistance and the outcome of silence: agreement |
| UNC-08 | Profile, for automatic compensating draws | One exclusive writer for each reserve and never discarding a late credit: invariant |

<a id="page-39g"></a>

[Folio 39g](../wwaa-master-specification-v5.6.3.pdf#page=64) · [Insert index](README.md#review-index)

| Clause | Class | Part with a different class |
| --- | --- | --- |
| UNC-09 | Profile, for allocations to several beneficiaries | Keeping the accepted settlement rule after the result is known: invariant |
| UNC-10 | Profile, for histories that rejoin after a partition | A shared document creates no authority: invariant. REC-01 to REC-10 have their own classes |
| UNC-11 | Profile, for a portable service | No spending from a copied balance and no second writer: invariant |
| UNC-12 | Profile, only for the capabilities that a bundle enables | Naming trusted parties and excluded failures: invariant |

`uncertainty.py`, `review_policy.py` and the booking fixture are reference. The [review clauses](32-continuous-mesh-and-streets.md#395a-who-each-review-clause-binds) have their own table.

<a id="39b-insertion-map-for-the-publisher"></a>

## Insertion map for the publisher

| Existing text | Proposed application |
| --- | --- |
| [CORE-101, 37a–39a](#page-37a), [CORE-47, 65](#page-65) | UNC-01–03 at negotiation and UNC-12 at conformance |
| [BDR-011, 192](13-border-duties-and-recovery.md#page-192), [DSP-001–018, 392–395](32-continuous-mesh-and-streets.md#page-392) | UNC-04–07 for unknown events, process abuse and independent clocks |
| [CLR-018, 546](appendix-m-clearing-contracts.md#page-546), [payment race, 735a](40-commerce-closure-and-replacement.md#page-735a) | UNC-08–09 for competing recoveries and portable attribution |
| [Client exit, 385](32-continuous-mesh-and-streets.md#page-385), [portability tests, 611](appendix-ai-client-authority-and-portable-state.md#page-611) | UNC-10–11 for partitioned views, portability and substitution |
| [Audit and release, 553a and 558a](appendix-p-implementation-audit.md#page-553a) | [28 interaction reviews](../../../composition/UNCERTAINTY.md) and [executable examples](../../../composition/test_uncertainty.py) |

No new consensus mechanism, central tribunal, compulsory engine, wire-version upgrade or change to fixed Epoch-0 supply is proposed.

---

<a id="page-40"></a>

## Shared identifiers, money and signed meaning

<sub>[PDF page 40](../wwaa-master-specification-v5.6.3.pdf#page=65) · section key `master_identifiers`</sub>

Use one registry for common fields while preserving the identifiers and states specific to each service.

| Field family | Proposed common definition |
| --- | --- |
| Authority and scope | tenant_id, mesh_id, principal_id, issuer_id and audience identify authenticated authority domains. Never infer authorization from a globally unique object ID. |
| Immutable identity | object/revision, model manifest, quote, order, job, obligation and policy IDs bind immutable versions or explicit mutable resources. A source revision and a physical-item identity are different objects. |
| Logical operation | A scoped idempotency key binds one canonical request digest before cache lookup or effect. Transport attempts, worker leases and external provider operations have linked distinct IDs. |
| Evidence and causality | event_id, parent/dependency IDs, stream/sequence, observation_time, valid_time and record_time preserve their meaning. They do not imply a globally synchronized total order. |
| Money | {asset_id, exponent, amount}; bounded decimal integer strings and typed signed deltas. The registry fixes issuer, network and instrument. Indexed profiles separately bind shares, policy/generation and exact numerator; shares are not face units. |
| Canonical signed material | Pin schema/profile/version, canonicalization, hash and signature suite, issuer, audience, expiry and domain separator. Reject unknown critical semantics; bind the actual body and required attachments. |
| Evidence states | Authentic, observed, verified-under-profile, disputed, mature, paid, cleared, delivered and promoted identify different predicates. Avoid a universal verified=true flag. |

Grant, scarcity, capacity and evaluation fields retain meaning. usage_policy_digest qualifies use; royalty_policy_digest royalties; allocation_policy_digest finite care allocations. eligibility_decision.policy_digest governs support. service_plan_digest, funding_binding_digest and funding_reservation_digest bind distinct immutable objects. Units stay typed. Appendix maps: AA–AG enterprise/PER; AH–AL STREETS; AM–AP attestations; AQ–AT forks; AU–AX crypto/workflows/models; AY–BB resilience; BC–BF indexed holds.

Use RFC 8785/JWS only through compatible implementations and cross-language vectors. DPoP constrains possession of a token; it does not sign an arbitrary commerce or custody body. JSON Schema 2020-12 can express structure, but application predicates, transaction invariants and required format assertions need explicit validators. \[[12](references.md#ref-12)-[14](references.md#ref-14)\] \[[170](references.md#ref-170)\]

> **PROFILE VERSION IS PART OF THE MEANING**
>
> A renamed envelope, different extractor, changed tariff or different proof predicate is a versioned change. Preserve old accepted contracts and verification material. A master-document revision cannot silently reinterpret existing receipts.

> Crypto scope: legacy remains legacy; Chapters 36/38 govern selected assurance and migration.

<a id="page-41"></a>

## Core requirements / authority and evidence

<sub>[PDF page 41](../wwaa-master-specification-v5.6.3.pdf#page=66) · section key `master_invariants`</sub>

These shared requirements apply to every enabled service profile within its declared operating scope.

| ID | Proposed requirement | Decisive evidence |
| --- | --- | --- |
| CORE-01 | A service MUST authenticate the principal and enforce tenant, audience, role and object authorization before disclosing data or admitting an effect. | Cross-tenant and wrong-audience requests fail before lookup results or effects leak. |
| CORE-02 | External content MUST enter SPINE as evidence; only a separately authorized local transition may promote a revision using current fences and dependencies. | Remote result, merchant proof and compute completion cannot advance State directly. |
| CORE-03 | Corrections MUST append linked history; projections MUST respect version/stream fences. Payload retention MUST follow declared access/expiry policy while preserving required audit references, replay fences and unresolved liabilities. | Expiry is explicit; prior decisions remain explainable without requiring unlimited raw-data retention. |
| CORE-04 | Every effectful request MUST bind a scoped operation key and canonical digest before cache or mutation; changed-body replay MUST fail. | Concurrent identical retries cause one effect; a changed digest cannot reuse the key. |
| CORE-05 | A verifier MUST record the predicate, profile, freshness, result and limits. Missing evidence MUST remain missing, pending or unobservable; rejecting an unmet assurance requirement MUST NOT imply the underlying claim failed. | Authenticity, execution, similarity and telemetry do not establish unsupported truth or condition. |
| CORE-06 | Data release MUST have recipient, purpose, payload, retention and authority boundaries, including derived features, audits, logs and statistics. | No-egress jobs refuse remote fallback; a public root does not authorize private openings. |

These requirements refine the six first-implementation invariants in the concept chapter. They do not create remote access to private data, universal public transaction histories or a requirement that every deployment run a public index.

A conformance report names deployment, profile, implementation version, requirement IDs, fixture results and known limitations. Passing one fixture or loading a schema is not conformance to the entire suite.

<a id="page-42"></a>

## Core requirements / obligations and recovery

<sub>[PDF page 42](../wwaa-master-specification-v5.6.3.pdf#page=67) · section key `master_economic_invariants`</sub>

**Proposed v5.6.1 application** · [37a / CORE-COMPOSITION](#page-37a) · [42a / Four decisions on interacting effects](#page-42a) · [51a / What must still hold at commit?](#page-51a)

Balances, liabilities and uncertainty remain conserved while services make independent progress.

| ID | Proposed requirement | Decisive evidence |
| --- | --- | --- |
| CORE-07 | Postings MUST balance per asset. Each owner MUST atomically enforce its local allocation, spending, hold, grant or supply limits; independently obtained authorities MUST be bound under CORE-09. | Rounding conserves each funded pool; concurrent work cannot reuse locally held value or supply. |
| CORE-08 | A tariff MUST name all beneficiaries and fee destinations. Their entitlements MUST NOT be spent, netted or reassigned without the applicable authority and terms. | Knowledge, compute, goods, carrier fees, audit funds and Commons programs cannot reuse a 2% pool. |
| CORE-09 | Cross-authority work MUST use durable intent, operation identity, evidence, inbox/outbox and reconciliation. Unknown external effects or prepared clearing decisions MUST NOT be released on a local timeout alone. Signed absence alone cannot close an executable request. See CORE-95–100. | Crash after capture, certificate signature or offline handoff preserves recoverable obligations. |
| CORE-10 | Service outcomes, remedies and financial consequences MUST have separate state and authorized transition rules. A score or allegation MUST NOT directly forfeit funds. | Review and appeal determine scoped effects; a withdrawal need not be fraud and a cure need not erase a breach. |
| CORE-11 | Reputation and adoption metrics MUST define eligible populations, deduplication, independence assumptions and denominators. Gross activity MUST NOT silently become external demand. | Child jobs, closed cycles, repeated receipts and self-funded grants cannot manufacture a new independent payer. |
| CORE-12 | Changes MUST preserve accepted rights, identifiers and pending liabilities. Migrations MUST fence old writers, reconcile projections and prove declared durability and recovery. | Upgrade during a held order, uncertain payout or prepared clearing batch does not duplicate or drop an effect. |

> **LOCAL TRANSACTION, DISTRIBUTED WORKFLOW**
>
> A shared-authority prototype may atomically update its own records. Across organizations, a signed certificate or coordinator protocol establishes only the explicitly specified decision and recovery semantics. Physical delivery, external payments and separate ledgers can still be pending.

New profile records supplement the ledger and memory core. No four-table sketch can represent inventory, custody, compute leases, clearing preparation and dispute adjudication without additional typed operational state.

Chapter 40 separates the buyer’s budget reservation, the service commitment, capacity and financial finality. Only the authority for each effect can close it.

---

<a id="page-42a"></a>

## Four decisions on interacting effects

<sub>Proposed v5.6.1 · Reconciliation register · [Folio 42a](../wwaa-master-specification-v5.6.3.pdf#page=68) · section key `v561_42a`</sub>

<a id="dec-227"></a>

### DEC-227 / One rule for supported compositions

Adopt CORE-COMPOSITION as CORE-101 for claims under this proposal. The shared rule belongs to the charter. Local transition owners supply enforceable facts. The relying owner decides whether they suffice now. The implementation audit owns evidence of that check. Keep CORE-07, CORE-09, CORE-10, CORE-12 and CORE-47 in their existing scopes.

<a id="dec-228"></a>

### DEC-228 / Finality belongs to the payment path

Apply CORE-95 to CORE-99 and CLS-013 to CLS-015 at the last authority capable of capture, rejection, void or reversal. A service cancellation, local timeout, authorization release or pending refund cannot settle another writer's obligation. Retain independent charges, fees, refunds and funded duties.

<a id="dec-229"></a>

### DEC-229 / Close each effect independently

Retain DEC-215 through DEC-222. The power to sign a request is separate from the power to refuse, execute or compensate it. Reconcile the actual service, capacity, delegation, access and payment consequences through every covered writer. A final statement from one issuer proves only its enforced scope.

<a id="dec-230"></a>

### DEC-230 / One exclusive successor

Retain DEC-223 through DEC-226. Apply CORE-100 and CLS-016 to CLS-024 at the private choice owner. Serialize the predecessor and generation check with the reservation and dispatch intent even if funds cover both candidates or the replacement costs nothing. Preserve conflict history and all new exposure on recovery.

> These decisions specify how the existing owners meet. They neither amend accepted transactions nor assign a terminal result to unavailable actors. The scope of an earlier signed statement does not expand on upgrade.

Related folios · [42](#page-42) · [51](#page-51) · [37a](#page-37a) · [728](40-commerce-closure-and-replacement.md#page-728) · [729](40-commerce-closure-and-replacement.md#page-729) · [730](40-commerce-closure-and-replacement.md#page-730) · [735a](40-commerce-closure-and-replacement.md#page-735a) · [736a](40-commerce-closure-and-replacement.md#page-736a)

<a id="page-42b"></a>

## Six proposed decisions

**Reconciliation register** · [Folio 42b](../wwaa-master-specification-v5.6.3.pdf#page=69) · v5.6.2 review

**These entries give reviewers a choice they can ratify separately. The Epoch-0 node calls its fixed profile Decision 183. The master already assigns DEC-183 and DEC-184. Preserve those namespaces. [R1–R4]**

| Proposed ID | Disposition and controlling folio |
| --- | --- |
| DEC-231 | Retain KNC-GENESIS with fixed supply, restricted continuity accrual and zero policy actuation. Index observations by series and rule version. 93b, 495a |
| DEC-232 | Define one reference verification service. Distinguish open-market executions from sponsored consults, synthetic checks and contract tariffs. 233b, 283a |
| DEC-233 | Estimate free funds, held funds and dedicated bonds on the same perimeter. Test distribution, timing and capacity before diagnosing a supply gap. 153a–154c |
| DEC-234 | Allow a prospective split of eligible new collector revenue in simulations. Preserve care, warranties, liens and protected face value in every path. 162a, 178b, 505b |
| DEC-235 | Separate recycled revenue, true retirement, replacement and fresh issuance. Prohibit issuance to transacting parties by formula. Cap the entire related cohort. 156a–156f, 496a–496b |
| DEC-236 | Require cross-profile acceptance and replay before claiming observation. Require a new activation instrument for any monetary power. 531a–531b, 553b, 745c, 747b |

### Compatibility

The existing clock/usage comparator on 156 remains a historical model. Do not add it to the new proposal. The controller cannot satisfy a VOUCH-HOLD, interpret a terminal disposition, recalculate an accepted quote or fund a care obligation.

> Register 0   /   Submit the evidence to DRAFT_RECONCILIATIONS for review. A drafted decision, a successful replay and an authorized asset change are distinct events.

[Economic review index](README.md#liquidity) · [Next insert 93b](#page-93b)

---


---


<a id="page-42c"></a>

[Folio 42c](../wwaa-master-specification-v5.6.3.pdf#page=70) · [Insert index](README.md#review-index)

# Applying CORE-103 across the master specification

**Change record for review · 23 December 2026.** [CORE-103](#page-37i) is proposed as a shared charter rule for every enabled profile. The local decision labels below reserve no published DEC numbers. [CORE-101](#page-37a), [CORE-102](#page-37d) and CORE-103 have distinct jobs.

| Review question | Existing duty | CORE-103 contribution |
| --- | --- | --- |
| What did the verifier check? | [CORE-05](#page-41) records predicate, profile, freshness, result and limits | Explain what the consumer can infer from that result and the assumptions it must accept |
| Can the operations work together? | CORE-101 preserves every applicable invariant across owners | Show how each premise reaches the next decision without losing a material qualification |
| Can the receiver act now? | CORE-102 evaluates current standing for that exact consequence | Keep the basis for reliance separate from standing, occurrence, compliance and disposition |
| Who chooses the procedure? | [UNC](#page-39b) binds terms, exposure, fallback and exit | Require disclosure of the decision basis and the remaining risk to each authorized relying party |
| What if the parties disagree? | [RV](32-continuous-mesh-and-streets.md#page-395a) constrains selection, evidence use, decision and appeal | Separate an agreed ruling from an observed event and from power to enforce a remedy |

<a id="42c-decisions-for-incorporation"></a>

## Decisions for incorporation

**Decision A · Use the evidence already owned by each profile.** Reuse the existing operation and intent, accepted terms, source records, owner receipts, cut and case references. A local decision can be reconstructed from pinned policy and permitted journal entries. A remote party may request an agreed scoped result. Unsupported critical requirements prevent the dependent commitment. No extra universal service, network round trip, user identifier or global confidence scale is introduced.

**Decision B · Carry the reason across a boundary.** The following table defines the information an authorized successor needs. Each row can be satisfied by existing records or agreed references. The example is synthetic. The guest has agreed to tolerate an incorrect provisional status at its own risk. The choice owner has not agreed to release budget on that basis.

| Required meaning under ER-01 through ER-08 | Example of a permitted private view |
| --- | --- |
| Consumer, purpose, action, scope and original binding | Guest status display for stay-17, tenant A, room 4, night 6, attempt 2, terms 1 |
| Concrete question, source and policy | Did inventory allocate while open? The status policy allows a provisional report from the inn |
| Actual observation and its basis | The guest verified the inn's statement about allocation at the recorded cut. The inn controls that record |
| What follows and what is assumed | The inn reported an allocation. The guest accepts that report for the provisional display only |
| Counterevidence, coverage and material gap | The guest cannot observe either the durable slot or an independently ordered closure. An omitted or unauthorized allocation remains possible |
| Choice, standing, action and separate exposure | Disclosure is permitted to this guest. Display the provisional report with its qualification. Eight units remain bound pending payment reconciliation |
| Review, retention and exit | Guest can challenge with the agreed reviewer. Inventory reconciles the original slot at the next status interval. Retain scoped references through the agreed contest period |

<a id="page-42d"></a>

[Folio 42d](../wwaa-master-specification-v5.6.3.pdf#page=71) · [Insert index](README.md#review-index)

| Required meaning under ER-01 through ER-08 | Example of a permitted private view |
| --- | --- |
| Change that requires reassessment | A subsequent inspector establishes the slot and a prior closure. Append the adverse finding. Preserve the historical display, report the breach and seek an authorized remedy. No automatic debit |

The same facts can justify different uses. A second service requiring independent evidence must withhold the affirmative label. If the status policy also authorized settlement, the payment owner would still have to establish every mandatory closure condition. A new provider may decline unobservable future work but cannot erase the earlier case.

**Decision C · Keep private information scoped.** In a public view disclose procedures, aggregate performance where safe and documented limits. In the authorized case view supply the proposition, reasons, preserved gaps and contest route. Permit direct observation, a scoped substitute, or disclosed reliance on another party where the contract allows it. If even the reason would expose a protected fact, use the accepted confidential challenge route or withhold the adverse automation. No blanket reviewer access follows.

**Decision D · Preserve meaning when rejoining.** The [partition proposal](34-fork-conservation-and-inter-branch-continuity.md#page-438b) can supply the decision cut and repair notice. Preserve the separate first observation, actual read, later correction and subsequent local decision. Authorized branches can legitimately have different views. Incompatible final statements for the same owner, scope, epoch and sequence require scoped conflict handling. A new branch cannot duplicate an established obligation or erase an earlier risk.

**Decision E · No new authority.** The protocol must preserve the distinction between an assurance decision and a protective action. An app may choose a proprietary reviewer, a co-op or a local procedure under the accepted terms. An automatic hold, provisional aid, award, cancellation, reversal or release still requires its own lawful, bounded authority and financing where applicable. If none exists, report the unresolved obligation and authorized next step. The terms cannot create an independently controlled fact.

<a id="42c-placement-and-impact"></a>

## Placement and impact

| Area of the inherited specification | Application of the proposed rule |
| --- | --- |
| [Shared contract, 37a](#page-37a), [bundles, 39a](#page-39a) | Incorporate CORE-103 after CORE-101. P0 applies it at local admission. P1 covers external commitments. P2 covers referral and branch evidence. P3 covers shared execution and settlement. P4 includes protected and Commons duties. Only enabled uses incur the relevant requirements |
| [Authority, 41](#page-41), [recovery, 42](#page-42), [guard, 51a](#page-51a) | Preserve scoped access and original identity. Appraise premises at the consuming boundary, check standing through use, then record the actual effect. No fourth standing label |
| [SPINE, 98](01-concept-and-architecture.md#page-98), [repair, 105a](02-memory-and-provenance.md#page-105a) | A source may be withdrawn after a valid reliance. Preserve why the earlier decision was made, stop invalid future uses and propagate corrections according to scope |
| [Trust, 199](14-portable-execution-evidence.md#page-199), [worked evaluation, 249](18-finance-evaluation-profile.md#page-249) | A sample of successes does not establish reliability without an eligible population and outcomes. A revised view cannot backdate information |
| [Bonded reliance, 617](appendix-am-scoped-attestation-contracts.md#page-617), [coverage, 621](appendix-ao-attestation-warranty-and-fees.md#page-621) | Keep the existing reliance_request, owner acknowledgements, coverage_reservation and subsequent use receipt distinct and acyclic. A claim of reliability cannot allocate a bond |
| [Commerce, 552](appendix-o-commerce-and-logistics-contracts.md#page-552), [charge races, 735a](40-commerce-closure-and-replacement.md#page-735a) | A checkout video cannot adjudicate liability. A single receipt cannot close a different owner's path. Reconcile each slice before replacement |
| [Observer, 37b](#page-37b), [observations, 531b](appendix-j-commons-and-interoperability-contracts.md#page-531b) | Economic observations remain read-only. Agreement among built-in workers cannot establish external demand. No change to Epoch-0 supply, issuance powers, rates, reserves or protected funds |

<a id="page-42e"></a>

[Folio 42e](../wwaa-master-specification-v5.6.3.pdf#page=72) · [Insert index](README.md#review-index)

| Area of the inherited specification | Application of the proposed rule |
| --- | --- |
| [Research, 480](38-cryptanalytic-resilience-and-v5-4-migration.md#page-480), [qualification, 558a](appendix-p-implementation-audit.md#page-558a) | Reproducible checks show the test result. Neither a passing artifact nor an advisory authorizes deployment, migration, certification or bypass of independent review |

<a id="42c-compatibility-and-review-scope"></a>

## Compatibility and review scope

Accepted contracts retain their original rules. No historical receipt gains stronger meaning, and no assertion is upgraded by translating it. A legacy peer can still participate under a compatible existing profile. When a new assurance is indispensable, negotiate its version and proof of support before reliance, use a permitted narrower service or decline. Deployed products and public SDK APIs require separate implementation review.

The [application matrix](appendix-p-implementation-audit.md#page-553c) maps every currently registered interaction and adds cross-profile examples. The [baseline trace](../../../composition/REQUIREMENTS.md) locates 1,013 candidate requirements from v5.6. Only 89 have direct challenge references there. The remaining 924 have review routing only. The proposed rule applies to all enabled uses, including the later economic proposals, irrespective of whether a dedicated challenge exists. Neither a route nor a passing model test certifies a production implementation.

<a id="42c-reading-copy"></a>

## Reading copy

From the repository root, use Python 3.10 or later. The [builder](../../../composition/build_reliance.py) checks the pinned v5.6.2 source and inserts the review texts in context. It preserves the order and identifiers of all 815 inherited folios. Its index gives the exact source and insertion point. The review copy keeps the original register anchors for DEC-228 through DEC-230 and adds an application suffix to the three repeated chapter 40 anchors. The decision text is unchanged. PDF links still open the inherited v5.6.2 edition. This is a review of the specification, with no new published version or assigned release date.

```sh
python3 -B composition/build_reliance.py
python3 -B composition/build_reliance.py --check
python3 -B composition/check.py fast
```

---

<a id="page-43"></a>

## Core requirements / publisher choice and exit

<sub>[PDF page 43](../wwaa-master-specification-v5.6.3.pdf#page=73) · section key `master_publisher_invariants`</sub>

Flexible offers remain bounded by existing rights, accepted promises and each participant's authority.

| ID | Proposed requirement | Decisive evidence |
| --- | --- | --- |
| CORE-13 | Publishers MUST bind accepted usage, audience, rights and policy versions. A profile MUST NOT silently create training, redistribution, exclusivity or monetary entitlement. | Unsupported uses fail before payment/release; open grants work without invented royalties. |
| CORE-14 | Scarce allocations MUST identify resource, authority, scope and epoch. Capacity and money reservations MUST retain independent state and uncertainty. | Duplicate listings cannot mint extra rights; unknown issuance cannot free a slot by timeout. |
| CORE-15 | Egress MUST enforce applicable grants and authorized release policy across answers, routing, logs and compute. Incomplete required rights evidence MUST block affected disclosure. | Restricted inputs cannot escape through synopses, caches, vouches or unapproved verifiers. |
| CORE-16 | Export/migration MUST preserve permitted evidence, accepted contracts and liabilities, with privacy, custody and nontransferability limits. | Another client verifies authorized history; scores and balances are not universally portable. |
| CORE-17 | Base discovery MUST support declared non-sponsored lookup. Optional placement/relay fees MUST be disclosed and MUST NOT count as quality evidence. | Unsponsored eligibility works; a paid listing differs from an observed outcome. |
| CORE-18 | Policy changes MUST preserve accepted terms and change authority. New catalogs, caps or prices MUST NOT rewrite a sold grant or erase an obligation. | Old receipts verify; a new pool or alias cannot silently evade an exclusivity covenant. |

RGT, SCA and FEV requirements refine the ten existing owners. These profiles do not create additional independent authority planes. Rights are accepted permissions; a catalog is an offer; a receipt records economic state.

<a id="page-44"></a>

## Core requirements / use, risk and stewardship

<sub>[PDF page 44](../wwaa-master-specification-v5.6.3.pdf#page=74) · section key `master_material_invariants`</sub>

CORE-19–26 apply to enabled economic profiles and retain the authority and conservation rules of the existing master.

| ID | Proposed requirement | Decisive evidence |
| --- | --- | --- |
| CORE-19 | Provider merit, pricing privilege and earned royalties MUST NOT arise from biology, brand or manufacturer identity. Authentication/operating rights remain distinct; beneficiary programs follow CORE-27. | A repaired/open device may meet the task predicate. Human support eligibility buys no provider merit or authority. |
| CORE-20 | New utilization royalties MUST bind accepted terms, one eligible service event, the applicable state/epoch and a finite funded allocation. Time alone MUST NOT create them. | Duplicate use, superseded components and idle entries cannot mint another royalty; earned payables survive. |
| CORE-21 | A charge MUST name its authority, asset, base, rate, effective interval, cap and destination. Protected liabilities MUST NOT be repurposed as spendable capital. | Preserve customer, warranty and circularity face claims. Chapter 39 funds carry on adopted private backing; public-purpose restrictions survive. |
| CORE-22 | Risk models MUST preserve coverage, uncertainty and related-party assumptions. Collateral MUST NOT substitute for truth or imply unlimited recoverable loss. | Shared exchange/insurer edges do not prove common control; unsupported conclusions remain unknown. |
| CORE-23 | Physical observations MUST remain evidence under a declared measurement and review profile. Automatic containment MUST be scoped separately from final liability. | Sensor compromise and causal ambiguity cannot trigger an unfunded global seizure. |
| CORE-24 | Custody or property effects MUST bind actual rights, required consents and a valid instrument in its named jurisdiction. | A token, deed hash or Layer-0 label cannot silently acquire an outsider's title. |
| CORE-25 | Implementations MUST distinguish revision provenance, active physical dependencies, allocation, risk association and material flow graphs. | Cyclic ecology/flows do not create circular provenance or an infinite royalty recursion. |
| CORE-26 | Migration MUST preserve prior liabilities, appeals and authorized records; promised compensation MUST have an identified funder and realizable capacity. | No buyer or guarantee funding means no invented improvement buyout. |

LAB, ECO, SYS and MIG requirements refine the existing ten owners. Proposed economic commitments do not weaken any accepted grant, settled wage, earmarked fund or required legal authorization.

<a id="page-45"></a>

## Shared contract / use before allocation

<sub>[PDF page 45](../wwaa-master-specification-v5.6.3.pdf#page=75) · section key `master_utilization_contract`</sub>

New utilization-based allocations share one event identity while each service supplies its actual eligibility evidence.

| Field / stage | Canonical meaning and owner |
| --- | --- |
| economic_profile | The accepted proposed charter profile, WWAA-ECONOMICS/1.1. Optional mechanisms require their own supported profiles and effective policies. |
| usage_policy_digest / offer | Immutable rule for eligible service units, state, population, evidence, correction and deduplication. It is known before the future service result. |
| utilization_event_id / event | Scoped admitted service use or contracted availability, stewardship or care unit. The recipient need not earn market income. Retry identity is stable; no second earning event. |
| utilization_event_digest | Canonical event payload digest; excludes signatures, itself and later work-binding/allocation/receipt digests. A preallocated allocation_operation_id permits correlation without a hash cycle. |
| work_use_binding_digest | Labor-specific installation epoch, state/quantity/rights and observation binding. Its event_digest refers to the same utilization payload when that event is used by VOUCH. |
| stewardship_binding_digest / utility decision | Ecology terms, baseline, measurement and funding are pinned before the decision; an admitted decision identifies the eligible utilization event and uncertainty. |
| royalty_policy_digest / allocation | The separately accepted finite distribution rule. Contribution ancestry and event eligibility cannot enlarge the funded pool or invent beneficiaries. |
| Receipt / VOUCH | Binds the accepted contract, service result, admitted utilization and authorized allocation where applicable. A current payment status is not proof of empirical truth. |

Hash order is policy and accepted contract, then staged service observations, then the utilization admission, then its work binding where required, allocation and receipt. Separate state decisions may reference prior records. Never make an event hash a later binding/allocation that already hashes the event.

Accepted consultation delivery, an observed installation milestone and contracted reserve readiness are different unit profiles. None alone proves a customer's eventual profit. Carrying charges, bond returns, payroll settlement and legal transfers retain their own operation types.

<a id="page-46"></a>

## Core requirements / care and continuing support

<sub>[PDF page 46](../wwaa-master-specification-v5.6.3.pdf#page=76) · section key `master_care_invariants`</sub>

CORE-27–32 extend the shared charter for enabled care and continuity profiles.

| ID | Proposed requirement | Decisive evidence |
| --- | --- | --- |
| CORE-27 | Beneficiary scope MUST be explicit program policy. Protected status alone MUST NOT confer provider merit or price privilege; prices MUST bind actual service scope, complexity and supported costs. | A human-beneficiary program grants no extra provider score or claim on the person's future income. |
| CORE-28 | Eligibility, service plan, financial authorization, delivery, credential validity and payout MUST retain separate states and authorities. | Key expiry or provider suspension does not erase the underlying support decision or an earned payable. |
| CORE-29 | HCE capital, budgets, secured funds, earned care payables and KNC backing MUST stay separate. Paid service commitments MUST obtain exclusive funding reservations or bounded fenced allocations first. | No circular reserve backing, reused deposit, uncollected forfeiture or duplicate care hold. |
| CORE-30 | Care access MUST provide suitable assisted/recovery paths and minimize private disclosure. An optional device, biometric or public recipient graph MUST NOT become a universal access prerequisite. | A documentless or nonverbal applicant has a bounded review path; publication and model training need separate authority. |
| CORE-31 | Protection, investigation, final liability and appeal MUST remain distinct. Remedies MUST use attributable duties and authorized finite recovery; continuity actions require actual funding. | One failed audit cannot trigger universal wallet seizure or automatically terminate every affected person's support. |
| CORE-32 | Outcome incentives MUST retain registered populations, full costs, adverse outcomes and recipient choice. Essential support MUST NOT taper solely for failing an earnings or graduation metric. | A difficult case, relapse or decision not to take a job cannot be hidden to manufacture a successful bonus cohort. |

CARE, ELG and HCE requirements refine COMMERCE/VOUCH and their existing dependencies. The charitable purpose authorizes no automatic SPINE promotion, public disclosure, clinical act, guardian power or external payment.

<a id="page-47"></a>

## Shared contract / support, service and settlement

<sub>[PDF page 47](../wwaa-master-specification-v5.6.3.pdf#page=77) · section key `master_care_contract`</sub>

Carry explicit immutable references between owners; a support entitlement is not a receipt for delivered care.

| Object / owner | Shared interpretation |
| --- | --- |
| Case / CARE eligibility authority | Program-local recipient reference, request, consent/preferences and permitted evidence. A case identifier is not a globally public human identity. |
| Eligibility decision / program authority | The authorized issuer binds eligibility policy, support scope and reasons, using scoped reviewer assertions. The decision precedes the future plan and does not digest that plan back into itself. |
| Service plan / CARE authority | Binds the eligibility decision and recipient preferences, service units, relevant revisions and continuation/review conditions. Clinical/guardian authority remains separately scoped. |
| Funding authorization / VOUCH | Binds program and budget revision, exact asset, permitted purpose, finite limit, term and protected reservations. An eligibility decision alone cannot spend it. |
| Order reservation / VOUCH | Acknowledge the exclusive all-in reservation before funded acceptance: face amount, permitted fees and any separate indexed carry. Children partition the parent once; unknown acknowledgements stay pending. Bind prior intent, terms and funding horizon. |
| Care order / service authority | Binds plan, provider/coordination terms, rights, evidence and acknowledged funding reservation. Replacement retains predecessor, remaining scope and outstanding obligations. |
| Delivery / admitted use | Evaluate observations and service eligibility under the accepted usage policy. Do not count one event as another charge; retries retain its original identity. A token tap alone is not delivery proof. |
| Care service binding / allocation | Pins accepted contract, authorized service, admitted use, allocation_policy_digest and funding_reservation_id/digest; allocation follows. No future receipt/allocation hash enters its predecessor. |
| Receipt / VOUCH | Records original economic operation, asset, amount, payees and actual settlement state. Payout uncertainty does not undo delivered service or recipient eligibility. |

The ordering is case/evidence, eligibility decision, plan/authorization, intent and exclusive funding reservation, accepted service, admitted use, service binding, allocation and receipt. Corrections append successors. Diagnosis, a capability grant, a wallet key and a medical authority assertion remain different predicates.

The exact shared field names and transaction boundaries are specified in Appendices X–Z. CARE may use another explicitly accepted funded procurement profile; enabling HCE does not require KNC or a new global identity registry.

<a id="page-48"></a>

## Core requirements / enclaves and portable evidence

<sub>[PDF page 48](../wwaa-master-specification-v5.6.3.pdf#page=78) · section key `master_enclave_invariants`</sub>

CORE-33–38 refine optional enterprise and export profiles while preserving accepted rights and the common evidence kernel.

| ID | Proposed requirement | Decisive evidence |
| --- | --- | --- |
| CORE-33 | Observed evidence, evaluation and compensation policy MUST remain separate, versioned records. Preserve originals through appended authorized corrections; administration MUST NOT rewrite recorded observations or accepted allocations. | A 10x R&amp;D multiplier changes the declared allocation calculation, not observed work or a public reputation input. |
| CORE-34 | Internal policy MUST preserve external grants and obligations, earned payables, protected program money and actual operating rights. Only eligible internal funds may enter its distribution base. | An 85% enterprise share applies to a named available pool; it cannot consume an upstream payable, wage or HCE reservation. |
| CORE-35 | Private credits, internal allocations and public assets MUST retain distinct issuer, scope, units, backing and conversion terms. An external anchor MUST NOT manufacture funded independent demand. | Minting departmental points cannot raise external paid-consumption weight or create redeemable KNC backing. |
| CORE-36 | A border admission MUST bind the accepted duties and acknowledged finite reservations/coverage that its service requires. Local atomicity MUST NOT imply simultaneous external settlement or physical delivery. | Concurrent gateways cannot reuse funding or exposure capacity; unknown effects retain original operations and encumbrances. |
| CORE-37 | An execution export MUST bind disclosure authority, issuer, predicate, population, evidence scope and status semantics. A signature or proof MUST NOT imply broader truth, authorship or public use. | A valid assertion about internal work is labeled as such. Compensation multipliers and employer prestige create no automatic quality weight. |
| CORE-38 | Export, offboarding, correction, credential validity and pending obligations MUST retain separate transitions. Authorized portable history MUST have an access/recovery path and scoped review. | Leaving an employer does not itself erase earned history; portability grants no right to take source code, secrets or licenses beyond their accepted scope. Earned wages remain independently protected. |

WWAA-ECONOMICS/1.1 remains the prospective charter. ENCL, BDR and EXP add optional contracts to existing owners; they do not change already accepted terms or make every private organization a public economic authority.

<a id="page-49"></a>

## Shared contract / evidence, policy and the border

<sub>[PDF page 49](../wwaa-master-specification-v5.6.3.pdf#page=79) · section key `master_enclave_contract`</sub>

Bind each decision to its actual owner; a corporate gateway is a coordinator with scoped authority.

| Object / responsibility | Shared interpretation |
| --- | --- |
| Organization and scope / COMMERCE | Name the internal administrative authority, actual external contracting parties and permitted delegates. A risk group and a legal obligor are related evidence, not interchangeable identities. |
| Work and outcome evidence / SPINE | Preserve observations, sources, revision/correction history, units, populations and appraisal procedures. Admission into governed memory does not make every observation objectively true. |
| Internal allocation policy / COMMERCE | Pin the effective policy and available pool, eligible units, multipliers, caps, salaries/subsidies and retained margin. VOUCH owns the authorized financial postings. |
| External dependencies / RIGHTS and VOUCH | Retain original grant conditions and admitted duties. A licensed internal use may trigger payment before an outbound service exists; the gateway checks rather than invents that liability. |
| Border intent and admission / service owner | Pin prior intent, external terms and required funding/exposure acknowledgements. The accepted service references those earlier records; no reservation depends on its own future admission hash. |
| Funding and coverage / VOUCH | Keep service funding, liability bonds and aggregate insurance limits distinct. A reservation consumes actual available capacity; no duplicate gateway promise or unpledged-asset seizure is implied. |
| Execution attestation / authorized issuer | WWAP carries the scoped export contract; SPINE supplies source evidence. The issuer attests the declared relation and population, under separate disclosure and verification authority. |
| Presentation and appraisal / holder and verifier | Bind the permitted disclosure, holder challenge and verifier context. The verifier evaluates the evidence under its own admission policy; a credential is not a transferable global trust score. |

Three sequences remain separate: observation to appraisal; eligible pool to internal allocation; prior external terms and intent to acknowledged reservations, admission, accepted service and payment. An execution export cites permitted historical records without becoming a fourth earning event or importing an employer's policy into another organization.

Appendices AA–AC define exact records and fixtures. Private computation, outsourced verification, model training and publication still require their own rights; zero-knowledge verification grants none of those permissions.

<a id="page-50"></a>

## Core requirements / evidence that survives departure

<sub>[PDF page 50](../wwaa-master-specification-v5.6.3.pdf#page=80) · section key `master_per_invariants`</sub>

CORE-39–43 bind receipt delivery, historical integrity, proof scope and funded reliance across the existing owners.

| ID | Proposed requirement | Decisive boundary |
| --- | --- | --- |
| CORE-39 | An enabled PER lifecycle MUST bind permitted claims, issue cadence, delivery/recovery, correction and surviving presentation terms before the work cycle. Supported presentation of already issued evidence MUST NOT require a new employer exit signature. | Missing data or current status is explicit; previously accepted payments and rights cannot become evidence-release hostages. |
| CORE-40 | An epoch commitment MUST bind its declared source/cohort policy and typed records. Signatures, inclusion, consistency and delivery acknowledgements MUST retain separate meanings. | A checkpoint does not prove every real event was captured, every contributor received a witness or every recorded claim was true. |
| CORE-41 | A proof MUST authenticate every field relevant to its claim, permitted issuer policy, holder relation and status mode. Hidden fields MUST NOT bypass a required check. | Employer hiding needs an accepted authority-set relation; a contributor package alone cannot establish arbitrary whole-enclave rankings. |
| CORE-42 | Durable historical evidence MUST retain appended corrections, uncertainty and review. Employment exit, key compromise, evidence revision and current acceptance MUST remain separate transitions. | A prior root remains historical evidence; it cannot force a verifier to accept a superseded positive as current. |
| CORE-43 | A portable claim MUST NOT create unbacked collateral, duplicated economic evidence or inherited consensus authority. Any lower worker-funded contribution MUST identify the accepted risk budget and actual funded cover. | A guarantor can reserve part of a finite obligation. A reputation score cannot reserve money or erase protected exposure. |

PER requirements supplement ENCL, BDR and EXP under their existing owners. The prospective WWAA-ECONOMICS/1.1 charter is unchanged. Negotiated profile activation never silently changes already accepted contracts.

<a id="page-51"></a>

## State machines that must stay separate

<sub>[PDF page 51](../wwaa-master-specification-v5.6.3.pdf#page=81) · section key `master_state_boundaries`</sub>

**Proposed v5.6.1 application** · [37a / CORE-COMPOSITION](#page-37a) · [38a / Who can make a fact hold?](#page-38a) · [42a / Four decisions on interacting effects](#page-42a) · [51a / What must still hold at commit?](#page-51a)

Link the same transaction history across services without treating one completion label as completion of every obligation.

| Authority / resource | State distinctions that matter | Recovery and prohibited shortcut |
| --- | --- | --- |
| SPINE revision | Captured evidence; evaluated; promoted; stale/retracted. | A paid result or reviewed complaint cannot auto-promote local memory. |
| Knowledge / compute service | Accepted; executing; partial/result-ready; verification state; stopped/completed. | Bill only the accepted unit and required evidence; job cancellation may still leave a payable. |
| Commerce order | Quoted; inventory reserved; accepted; partially fulfilled; delivered; returned; remedied. | Payment capture does not establish title, arrival, quality or customer acceptance. |
| Logistics custody | Assigned; pickup proposed; both-party attested; synchronized; exception; delivery observed. | Offline records can conflict; clean receipt does not settle latent damage or all liability. |
| VOUCH economic operation | Reserved; capture/settlement/payout pending; unknown; settled; adjusted. | No retry-as-new-charge; rail maturity and reversal remain profile-specific. |
| CLEAR epoch | Candidate; locked; prepared; decided; locally applied; residual funding/payout reconciled. | A prepared obligation cannot expire into another batch while its decision is unknown. |
| Dispute / evaluation | Reported; evidence validated; response; reviewed decision; appeal; remedy. | Authenticity, model agreement and anomaly scores do not replace a decision authority. |

Keep grant, issuance, service, installation epoch, ecology observation, liability, custody, review and money states separate. Supersession stops only affected prospective accrual. It cannot erase earned payables, surviving data rights, prior damage or an unresolved obligation. Passage of time has only its explicitly contracted effect. Care also separates support eligibility, plan, funding authorization, access credential, delivered use and payout; an expired key or provider dispute cannot collapse those states. Offboarding, epoch closure, witness delivery, proof validity, current reliance, funded coverage, archive readiness, conditional offline claims and dispute holds also remain distinct. Attestation, admission, warranty clocks and funded reliance cannot collapse into a badge. Branch allocation, packet receipt, credit, physical handover and care funding retain separate owners. Evaluator scores, proof validity, active-key policy and effect authorization remain distinct.

> **COMPENSATION IS A NEW EVENT**
>
> A reversal does not erase history. A refund, claim reassignment, trust correction, return shipment or obligation reinstatement needs its own authority, available funding, event identity and reconciliation. Some effects are irreversible; preserve the remaining claim rather than pretending a rollback occurred.

---

<a id="page-51a"></a>

## What must still hold at commit?

<sub>Proposed v5.6.1 · Shared contracts · [Folio 51a](../wwaa-master-specification-v5.6.3.pdf#page=82) · section key `v561_51a`</sub>

### CORE-101 application / transition guard

Before admission, bind the operation, actor, intent, asset and scope to permitted versions. Enumerate the state transitions it can cause, including retries, expiry, delayed jobs, restoration, human intervention and downstream effects. Identify resources shared with other operations and the inherited obligations that must survive each outcome.

### Check at the point of use

Acquire evidence outside a local transaction when obtaining it requires another authority. A local snapshot alone cannot stop concurrent change at a remote owner. The consumer MUST identify what keeps the fact true through its use. Examples include a durable refusal, an exclusive funded right, an owner-enforced conditional commit or a coordinated protocol with known failure semantics.

If a relied-on condition can change before the effect, recheck it at the last effective writer or withhold automation. A locally fresh timestamp cannot close an unbounded remote race. Separate clocks require declared uncertainty and expiry behavior.

### Commit, delivery and recovery

Record each local decision with the consumed right, evidence versions and durable work needed after commit. Discriminate a rejection before admission from an uncertain dispatch. Reconcile uncertain work by original identity. Check authority before any new effect, including a retry. Deduplicate the economic event even when transports or receipts differ.

At a gap, quarantine the dependent transition. Show the affected right, last verified decision, preserved exposure, responsible party, permitted next action and next check. If no safe automatic path remains, route to scoped review. Re-evaluate the dependency graph before resuming.

> Independent reads, protected payments and actions with disjoint rights continue on their own evidence. Logging a concern after dispatch cannot undo an irreversible disclosure or physical delivery.

Related folios · [42](#page-42) · [51](#page-51) · [97](01-concept-and-architecture.md#page-97) · [119](04-exchange-and-assurance.md#page-119) · [359](30-technical-execution.md#page-359) · [553a](appendix-p-implementation-audit.md#page-553a) · [742a](40-commerce-closure-and-replacement.md#page-742a)

<a id="page-52"></a>

## Reconciliation register / source claims and decisions

<sub>[PDF page 52](../wwaa-master-specification-v5.6.3.pdf#page=83) · section key `master_reconciliation`</sub>

Each decision links a design goal to a contract implementers can audit.

| ID / source statement | Master decision |
| --- | --- |
| DEC-01 / seven sub-specifications | Use the ten-module ownership registry, including Commerce and Logistics. CLEAR/COMMONS/ORIGIN remain named subprofiles with one owner. |
| DEC-02 / cumulative levels | Treat P0-P4 as deployment bundles with explicit capability dependencies. External rails, commerce and origin evidence need not wait for a KNC Commons. |
| DEC-03 / exponent 6 everywhere | Amounts use integer strings with the exponent fixed by each asset registry. Exponent 6 applies to selected examples only. |
| DEC-04 / one alias and fixed API version | GET /wwap/manifest is the reference endpoint; proposed well-known aliases resolve to the same issuer/profile document. A master version does not force every /v1 path to /v2. |
| DEC-05 / four exact SCT bands | Retain the authorized exact-Hamming baseline and profile compatibility. Approximate indexes require measured recall; band equality is not a complete threshold filter. |
| DEC-06 / &lt;1% execution proofs | Preserve the research profiles and full verification cost. TOPLOC, VeriLLM and TEEs establish different bounded predicates. |
| DEC-07 / 150 ms clearing guarantee | No cited deployment benchmark establishes the claimed graph-scale latency. Publish reproducible workload, objective, implementation and full commit/recovery latency. |
| DEC-08 / unique epsilon optimum | Use exact integer objectives and explicit tie-breaking. A feasible circulation does not prove optimality or uniqueness. |
| DEC-09 / 10-second expiry after signing | An offer may expire before preparation. A prepared or uncertain decision needs durable recovery and cannot free obligations solely on TTL. DEC-215–226 apply the same rule to late delivery and replacement. |

Appendices M–O define the corresponding profile contracts. Appendix P requires the implementation review to identify unresolved inconsistencies. \[[167](references.md#ref-167), [166](references.md#ref-166), [168](references.md#ref-168)\]

<a id="page-53"></a>

## Reconciliation register / evidence and money

<sub>[PDF page 53](../wwaa-master-specification-v5.6.3.pdf#page=84) · section key `master_reconciliation_cont`</sub>

Economic incentives and signed observations help govern a market; they do not eliminate its failure modes.

| ID / source statement | Master decision |
| --- | --- |
| DEC-10 / all 2% fees are hard sinks | A fee is tariff-specific. Cash audit budgets, Commons reserve/buyback, KNC burns and finite quotas have different backing and recipients. Count an attack cost only under its stated non-recovery assumptions. |
| DEC-11 / physical barter is atomic | Reserve inventory and obligations with explicit contracts; use fulfillment and remedy workflows. CLEAR handles eligible matured debt, not simultaneous physical exchange. |
| DEC-12 / custody proves fault location | Record authenticated observations and custody. Hidden damage, collusion, spoofed tags and inspection limits prevent automatic exclusive liability or immediate total collateral release. |
| DEC-13 / public true merchant rates | Publish authorized evidence and defined cohort statistics with uncertainty and selection limits. Authentic email/web content does not prove complete performance or adjudicated breach. |
| DEC-14 / reality cannot be manipulated | Tests, telemetry, recipients and outcomes can be compromised or censored. Calibrate the domain, independence, observation window and causal attribution. |
| DEC-15 / peer prediction guarantees truth | State the mechanism and signal/equilibrium assumptions. Flag tasks stay isolated from consequential action; a fixed audit budget cannot promise universal inspection. |
| DEC-16 / harmonic consensus bonus | The proposed equation is an arithmetic mean multiplied by an entropy factor. Use its corrected name and handle missing, zero and single-guild cases explicitly. |
| DEC-17 / house equity guarantees honesty | Separate recoverable pledged funds from projected future income. Bounded losses, detection probability, external motives and correlation determine the actual deterrence model. |
| DEC-18 / punish withdrawal or losing reports | Use reviewed, scoped decisions under accepted terms. Honest correction and an unproven complaint do not automatically imply deception or justify forfeiture. |

No clause in this draft establishes a particular marketplace margin, guarantees zero fraud, proves a worldwide breach denominator or promises that a cryptoeconomic mechanism makes malicious conduct irrational in every case. These remain measured or model-dependent questions.

<a id="page-54"></a>

## Reconciliation / rights, scarcity and evidence

<sub>[PDF page 54](../wwaa-master-specification-v5.6.3.pdf#page=85) · section key `master_publisher_decisions`</sub>

The publisher profiles are integrated through explicit corrections to the initial designs.

| ID / source claim | Master decision |
| --- | --- |
| DEC-19 / two universal knowledge regimes | Separate copyability, sensitivity, crowding, licensed exclusivity, timing and physical capacity. A domain label cannot select every policy axis. |
| DEC-20 / four commercial modes | Named modes are templates. Evaluation, training, citation, synthesis and delegated serving remain independent actions, with open/custom grants. |
| DEC-21 / one rights query suffices | Validate root and complete material inputs; reject unknown rules, cycles and exhausted traversal bounds. Attenuate each delegation, not a global hop counter. |
| DEC-22 / automatic 28% or 3% claims | Only accepted entitlements enter the allocation graph. Competing floors must fit funded terms; provenance or a training label creates no default royalty. |
| DEC-23 / canary identifies the guilty buyer | Similarity, chronology and markers support bounded evidence. Consider alternative causes and apply reviewed, scoped remedies. |
| DEC-24 / Merkle proof establishes global scarcity | Membership establishes one leaf under a root. Coverage, witnesses, issuer covenants and histories matter; hidden side sales may remain unobserved. |
| DEC-25 / row locks make every slot atomic | Constrain cardinality, authority, batches and funding. SKIP LOCKED can skip lower slots and does not establish federation-wide capacity. |
| DEC-26 / one equation defines a market | Pin finite arithmetic, clamps, time origin, marginal batch prices and snapshots. Auctions need exact allocation/payment, tie, funding and withdrawal rules. |

Retain the intended flexibility without silently restoring stronger claims in examples or diagrams. \[[202](references.md#ref-202), [203](references.md#ref-203)\]

<a id="page-55"></a>

## Reconciliation / forecasts and platform economics

<sub>[PDF page 55](../wwaa-master-specification-v5.6.3.pdf#page=86) · section key `master_market_decisions`</sub>

Economic ambition remains explicit while empirical and technical claims remain testable.

| ID / source claim | Master decision |
| --- | --- |
| DEC-27 / timestamps prove a full honest history | Bind source availability/vintage and declared forecast populations. Anchors have limited existence/integrity scope; selective submission/opening remains a risk. |
| DEC-28 / opposite forecasts prove equivocation | Distinct authorized branches and hypotheses can disagree. Same-coordinate conflicts and breached service covenants are different evidence cases. |
| DEC-29 / forecast loss or label settles liability | Separate underperformance from deception. Research-only labels do not determine regulatory scope; live trades and performance fees need qualified contracts. |
| DEC-30 / a universal platform tax | Use dated scoped fee schedules and equivalent service costs. Dependence/rent critique does not turn every fee or company valuation into measured rent. |
| DEC-31 / only electricity remains | Include hardware, discovery, compute, payments, support, losses, coverage and governance. Gross producer retention is not net margin. |
| DEC-32 / centralization cannot return | Test interoperability and authorized export. Scores are observer-relative; balances, credit and grants retain actual issuers and obligations. |
| DEC-33 / hashes prevent fabricated condition | Preserve bytes and bounded observations. Digests cannot establish an unstaged scene, genuine capture time or complete damage evidence. |
| DEC-34 / one 2% pool funds everything | Name coverage, capital, underwriting, limits and beneficiaries. Audits, operations, reserves and insurance cannot reuse one allocation. |

Apply DEC-01–34 during decomposition. Keep source claims traceable to the qualified contracts. \[[204](references.md#ref-204), [205](references.md#ref-205)\]

<a id="page-56"></a>

## Reconciliation / labor and empirical value

<sub>[PDF page 56](../wwaa-master-specification-v5.6.3.pdf#page=87) · section key `master_labor_reconciliation`</sub>

The new proposal removes credential-based advantage while retaining the records needed to distinguish service, rights and money.

| ID / design claim | Master decision |
| --- | --- |
| DEC-35 / zero identity privileges | No biometric or manufacturer privilege in provider rewards/quality. Authentication and operating permission still govern action. DEC-59 explicitly scopes beneficiary support under the prospective charter. |
| DEC-36 / every payout requires current use | New royalties need eligible utilization. Already earned wages, deferred settlement and collateral return are separate obligations, not fresh timer royalties. |
| DEC-37 / digital dependencies never degrade | Bytes may persist unchanged; evidence, compatibility, licenses and relevance can expire. Payment depends on accepted application, not timelessness. |
| DEC-38 / three-way physical proof | Telemetry, counterparty observations and audits can corroborate execution, but may share failure or collusion. Preserve predicate, coverage and uncertainty. |
| DEC-39 / failure ends all rights | Supersession changes prospective active-state accrual. Historical accepted work, earned money and valid data grants retain their own terms. |
| DEC-40 / each derivative motion pays its teacher | A training lineage is not a runtime causal oracle. Use a licensed model/service-unit pool or validated bounded estimator, with explicit recording/use rights. |
| DEC-41 / useless wrappers always disappear | Bypass depends on discoverability, rights, compatible interfaces and complete cost. Synthetic layers can persist; measure wash use and actual service outcomes. |
| DEC-42 / bond every SPINE node | Price declared public publication/resources where justified. Private Episodes, retained evidence and rare but useful public services need no universal global registry tax. |

The earlier master already distinguished signatures, permissions and empirical evidence. This revision makes the new economic commitments explicit rather than assuming that every rejected mechanism had been mandatory. \[[239](references.md#ref-239)\]

<a id="page-57"></a>

## Reconciliation / concentration and planetary value

<sub>[PDF page 57](../wwaa-master-specification-v5.6.3.pdf#page=88) · section key `master_systemic_reconciliation`</sub>

Concentration, scarcity and ecological loss require bounded measurements; graph shape cannot supply missing physical or financial facts.

| ID / design claim | Master decision |
| --- | --- |
| DEC-43 / treasury convergence cannot be hidden | Observe authorized rails and declared relations. Exchanges, pooled insurance and synchrony can create false links; fiat, internal rails and intermediaries can conceal control. |
| DEC-44 / dynamic demurrage forces openness | Activation is scoped and prospective. Test migration to other assets/rails, fabricated activity and demand effects; no universal anti-monopoly equilibrium follows. |
| DEC-45 / exponential penalty by network wealth | Use exposure-based admission and finite recoverable pledges. Victim wealth, claimed centrality and total corporate treasury do not create automatic seizure authority. |
| DEC-46 / small operators are always safer | A small contractor can impose catastrophic harm; a large provider can isolate risks. Price evidenced exposure and correlation, not size as moral status. |
| DEC-47 / Earth is owned by the Commons Trust | Layer-0 is an accounting/constitutional model. A trust administers only duly acquired rights with required consent and jurisdictional effect. |
| DEC-48 / builders are always made whole | A registered improvement value is not cash. Buyout requires an agreed valuation, incoming funds or a separately capitalized guarantee with limits. |
| DEC-49 / one regeneration half-life | Use resource-specific recovery paths, spatial/time scales and uncertainty. A symbolic infinite horizon cannot enter finite billing arithmetic. |
| DEC-50 / living rainforest always out-earns farming | Funded conservation contracts can change incentives; payment adequacy depends on budgets, opportunity costs, rights and measured outcomes. Biomass/entropy alone is insufficient. |

Decentralization and ecological benefit are goals to test under explicit funding, evidence and participation assumptions. They are not certified consequences of a token curve. \[[239](references.md#ref-239)\]

<a id="page-58"></a>

## Reconciliation / resources and voluntary transition

<sub>[PDF page 58](../wwaa-master-specification-v5.6.3.pdf#page=89) · section key `master_transition_reconciliation`</sub>

A shared protocol records commitments across institutions; it does not replace consent, causality, funding or physical control.

| ID / design claim | Master decision |
| --- | --- |
| DEC-51 / a bond travels with the atoms | Material lots, transformations and liability assignments are records. Conserve measured contained material, units and bond ownership; do not claim atomic tracking. |
| DEC-52 / global reserves approach a known zero | Pin inventory definitions, coverage, revisions and model bounds. Economic reserves differ from total resources; uncertainty and substitution constrain the curve. |
| DEC-53 / pollution triggers immediate liquidation | Use scoped containment and evidence preservation, then attributable breach review. Pay remedies from authorized recoverable assets; shortfalls remain explicit. |
| DEC-54 / all backers of an aggressor are slashed | Apply evidenced, scoped rights/provenance decisions. A supply-chain edge alone proves neither culpability nor consent to forfeiture. |
| DEC-55 / resource wars evaporate | Participating buyers may refuse ineligible off-take. Outside markets, coercion and missing evidence remain; the protocol cannot guarantee peace or universal exclusion. |
| DEC-56 / old monetary scenarios become policy | Retain prior clock-mint/vesting scenarios for audit and comparison. They do not authorize new timer-created royalties under the revised utilization profile. |
| DEC-57 / zero domain exceptions | Share authority, evidence, budgets and recovery. Labor, medical work, ecology, prediction and custody still need distinct service predicates and lawful operating boundaries. |
| DEC-58 / migration can self-finance from valuations | Purchase rights and compensate improvements only with actual funds/accepted claims. Ring-fence transition and stewardship budgets; do not treat pledged land or a future bounty as spendable KNC backing. |

DEC-01–226 are cumulative reconciliation decisions. Existing contracts remain verifiable. Changes to economic policy require explicit negotiation and versioning. \[[239](references.md#ref-239)\]

<a id="page-59"></a>

## Reconciliation / continuity and economic claims

<sub>[PDF page 59](../wwaa-master-specification-v5.6.3.pdf#page=90) · section key `master_care_reconciliation`</sub>

Preserve the social purpose while stating which consequences the proposed contracts can establish.

| ID / design claim | Master decision |
| --- | --- |
| DEC-59 / zero identity privilege and human-only support | Explicitly distinguish provider merit/earned royalties from a disclosed beneficiary allocation policy. The human scope is a constitutional choice; a literal all-purpose identity ban would conflict with it. |
| DEC-60 / support requires recipient utilization | Qualifying delivered care or contracted readiness is the provider's service unit. The recipient need not earn, produce data, generate profits or acquire upstream royalty assets. |
| DEC-61 / Ponzi and uniform charity overhead | Retain the critique as motivation. Use the HCE primary-source review for financing and costs; unsupported sector-wide percentages and inevitable-collapse claims are not protocol facts. |
| DEC-62 / zero bureaucratic middlemen | Automate repeated records and permit replaceable providers. Eligibility, safeguarding, accounting and review still have real work, costs and accountable owners; minimizing them is measurable. |
| DEC-63 / automation always strengthens funding | Only participating, legally available realized flows fund the program. Lower collections, asset exit, losses, care-cost inflation and correlated shocks can reduce coverage. |
| DEC-64 / never bankrupt or raidable | Use governed restrictions, segregated custody, liquidity and enforceable instruments. Software cannot guarantee lifetime solvency or immunity from institutional coercion and law. |
| DEC-65 / all demurrage, severance and slashing funds are available | Apply original restrictions and the liability waterfall first. Restitution, claims, recovery costs and secured rights cannot be counted again as endowment income. |
| DEC-66 / immediate hard-KNC payment | Use an accepted funded asset/rail with actual liquidity and recovery. KNC conversion and price risk remain explicit; unknown payout effects keep the original operation. |

The HCE charter creates no automatic claim on outside wages, sovereign funds, corporate assets or every protocol transaction. Its fee shares and beneficiary scope require actual adopted authority. \[[270](references.md#ref-270)\]

<a id="page-60"></a>

## Reconciliation / eligibility, incentives and abuse

<sub>[PDF page 60](../wwaa-master-specification-v5.6.3.pdf#page=91) · section key `master_care_review_decisions`</sub>

Fraud resistance should improve the reliability of care while retaining evidence, agency and continuity.

| ID / design claim | Master decision |
| --- | --- |
| DEC-67 / two permanent human classes | Bootstrap and continuity are overlapping support configurations. No productivity ranking, fixed human category or age/disability proxy replaces an individual service decision. |
| DEC-68 / permanent status from a medical multi-signature | A scoped reasoned decision may be indefinite for enduring needs. Signatures establish accountable assertions; neither a diagnosis nor a reviewer count proves universal incapacity or perfect eligibility. |
| DEC-69 / hardware tap plus telemetry is proof | Use appropriate independent evidence with accessible alternatives. Missing, coerced or spoofed signals trigger bounded review; no mandatory biometric, smartphone or location-tracking gate. |
| DEC-70 / guardian key controls the recipient | Supported decision making and scoped lawful delegation retain the person's will and preferences. Eligibility does not transfer financial, medical or disclosure authority to a caregiver. |
| DEC-71 / large graduation bonus ends dependency | Cap and pre-fund optional outcome incentives; verify sustained person-selected outcomes and the full cohort. No essential-care taper, wage garnishment or perpetual dispatcher royalty. |
| DEC-72 / one failed audit liquidates clustered wallets | Contain unsafe service, preserve evidence and arrange funded continuity. Attribute breach through independent review and appeal; control heuristics alone create neither culpability nor seizure authority. |
| DEC-73 / stake to report; pay lucrative slashing bounties | Allow confidential reports without a financial bond. Pay any bounded award only from authorized realized residual recoveries after priority claims; discourage manufactured cases and retaliatory disclosure. |
| DEC-74 / care never decays means infinite guaranteed cash | No productivity graduation or demurrage of protected care rights. Keep indefinite eligibility, specific funded service authorizations and continuing solvency plans distinct; disclose real coverage gaps. |

DEC-59–74 supplement DEC-01–58. Changes are prospective and preserve earned liabilities, accepted rights and evidence. Corruption resistance has declared failure modes and measurements; no verification system is represented as completely immune. \[[270](references.md#ref-270)\]

<a id="page-61"></a>

## Reconciliation / internal sovereignty and public duties

<sub>[PDF page 61](../wwaa-master-specification-v5.6.3.pdf#page=92) · section key `master_enclave_reconciliation`</sub>

DEC-75–82 turn the autonomous-system analogy into explicit authority and accounting boundaries.

| ID / design claim | Master decision |
| --- | --- |
| DEC-75 / immutable ground-truth telemetry | Use authenticated, tamper-evident observations with corrections, appraisal and uncertainty. Neither an append-only log nor a sensor proves complete ground truth or individual causal contribution. |
| DEC-76 / IGP freedom and one public law | Retain the administrative-domain analogy. Public interoperability follows negotiated, versioned profiles and accepted contracts; BGP itself supports local policy. There is no universal economic consensus implied by crossing a boundary. \[[292](references.md#ref-292)\] |
| DEC-77 / unrestricted internal jiggering | Allow prospective internal budget/compensation choices within actual authority. Preserve earned wages, accepted rights, protected funds and the shared evidence/security kernel. Private policy cannot rewrite an external grant. |
| DEC-78 / public duties begin at egress | Duties follow accepted use, license and service conditions. An external dependency used entirely inside an enclave may already be payable; a network packet alone does not establish a new charge. |
| DEC-79 / uncapped upstream public royalties | Honor the actual accepted external entitlements and finite royalty base. Do not introduce an unbounded compulsory charge per ancestor or replace publisher-specific terms with a universal tariff. |
| DEC-80 / atomic border liability | Persist locally atomic state and durable cross-authority intent/reservations. External money rails and physical events remain separately recoverable; a coordinator cannot guarantee a global rollback. |
| DEC-81 / one company, exponential slashing | Name accountable counterparties and supported common-failure exposure. Scope funded collateral, admitted breach, authority and appeal. Wallet similarity alone creates neither group liability nor access to unpledged assets. |
| DEC-82 / openly clearing all boundary data | Enable verification of necessary commitments and accepted duties under authorized disclosure. Public verification does not require a public internal DAG, worker roster, customer contract or financial ledger. |

The external-first waterfall concerns protection of accepted claims before discretionary internal surplus distribution. Payment timing, priority among creditors, refunds and insolvency remain governed by the actual accepted arrangements and applicable authority. \[[291](references.md#ref-291)\]

<a id="page-62"></a>

## Reconciliation / portability, privacy and adoption

<sub>[PDF page 62](../wwaa-master-specification-v5.6.3.pdf#page=93) · section key `master_execution_reconciliation`</sub>

DEC-83–90 define what a historical-execution proof can establish and what must remain an explicit assumption.

| ID / design claim | Master decision |
| --- | --- |
| DEC-83 / export a proof on departure | Support authorized portable evidence as a designed capability. Agree export predicates and periodic holder access before departure; preserve a correction/appeal path and actual confidentiality obligations. |
| DEC-84 / zero credentialism and credentials | An issuer/key authenticates a scoped assertion and authority. It buys no inherent quality, prestige or price privilege. A verifier independently admits the evidence, its coverage and conflicts. |
| DEC-85 / internal work proves public utility | Label internal observations, externally funded service and independent outcomes separately. A private workload or self-funded receipt cannot be relabeled as public demand by anchoring or proving it. |
| DEC-86 / ZK proves a high-utility career | A qualified proof verifies a pinned relation over its authenticated inputs. Source truth, missing records, team attribution, causal merit and future performance require separate evidence. No automatic zero-leakage or speed guarantee is adopted. |
| DEC-87 / internal multipliers travel with merit | Export relevant observations and appraisals with their populations and versions. Compensation multipliers may be disclosed as policy context; they MUST NOT multiply measured execution, external funded value or independent public evidence. |
| DEC-88 / issuer revocation erases history | Distinguish employment status, key compromise, credential expiry and a supported correction to a specific claim. Current reliance uses the defined status/freshness policy; historical assertions retain their as-of context. |
| DEC-89 / markets inevitably dissolve extraction | Treat onboarding, comparative transparency and talent movement as hypotheses to measure. Benefits, financing, risk, mobility restrictions and customer concentration affect feasible exit and organizational value. |
| DEC-90 / every enterprise needs a public token or ZK | Use ordinary assets and minimal signed exports in the initial profile. KNC, public gateways and advanced proofs activate only when their separate contracts, authority, funding and conformance gates are met. |

These decisions supplement DEC-01–74. The aim is usable enterprise adoption and meaningful voluntary exit while retaining the distinction between evidence, compensation, rights and an observer's assessment. \[[291](references.md#ref-291)\]

<a id="page-63"></a>

## Reconciliation / what a portable proof establishes

<sub>[PDF page 63](../wwaa-master-specification-v5.6.3.pdf#page=94) · section key `master_per_claim_decisions`</sub>

DEC-91–97 preserve the ZK-PER proposal while qualifying its data, arithmetic and privacy claims.

| ID / design claim | Master decision |
| --- | --- |
| DEC-91 / every node is already border-rooted | A common hash/signature vocabulary does not imply universal capture, publication or complete private-state commitments. A selected PER profile explicitly defines its scoped epoch records and permitted anchors. |
| DEC-92 / zero IP leakage | Specify the hidden witness, disclosed statement, metadata, side channels and authority. Employer identity requires a separately qualified hiding mode; no signature, hash or proof label provides an unconditional zero-leakage guarantee. |
| DEC-93 / $14M of authored utility | Bind unique economic operations, asset/exponent, settlement state, refunds, period, roles and attribution policy. Funded throughput is not automatically causal value produced by one contributor. |
| DEC-94 / 99.994% of 40,000 calls | For equal binary calls the percentage implies 2.4 failures and is not exact. Use integer pass/fail counts or a separately specified weighted/time-based metric. Rounding and exclusions remain explicit. |
| DEC-95 / zero slashes means reliable | State the observed bond/case coverage, maturity, period and missing sources. No observed forfeiture is distinct from no faults, no pending claims and a prediction of future safety. |
| DEC-96 / depth proves load-bearing merit | A defined percentile can describe a committed graph. Padding, cohort selection and irrelevant edges can inflate depth; test actual outcomes separately. Proving a private rank needs authenticated aggregate evidence or the required graph witness. |
| DEC-97 / encrypted blinded witness shards | Define contributor-specific encrypted witness packages, key binding, contents, confidentiality and acknowledged recovery. Encryption, secret sharing, blinding and proof witnesses are different mechanisms. |

The stated throughput and topology figures remain worked scenarios with stated assumptions. The SLA arithmetic correction is exact. These decisions do not recast private work as public demand. \[[302](references.md#ref-302)\]

<a id="page-64"></a>

## Reconciliation / delivery, history and economic reliance

<sub>[PDF page 64](../wwaa-master-specification-v5.6.3.pdf#page=95) · section key `master_per_reliance_decisions`</sub>

DEC-98–104 define the enforceable portability commitment and its limits across the whole ecosystem.

| ID / design claim | Master decision |
| --- | --- |
| DEC-98 / stream roots to clear all B2B revenue | An opted-in profile may gate new admissions on prior due delivery/recovery readiness and funded obligations. It cannot delay existing external royalties, earned wages, refunds or protected care commitments, or require public source disclosure. |
| DEC-99 / history is non-revocable | Preserve signed history and previously granted presentation rights under their terms; append scoped corrections and review. Current validity remains sensitive to compromise, status and the requested as-of mode. |
| DEC-100 / employer identity is optional | Hiding requires proof of membership in an accepted issuer/authority policy, relevant historical key/checkpoint binding and a supported conflict/correlation treatment. If those checks cannot be satisfied privately, report unsupported rather than silently waiving them. |
| DEC-101 / automatic collateral discount | Relevant history may inform an accountable underwriting decision. Lower holder-funded collateral requires explicitly accepted exposure and committed worker/guarantor cover; borrowing capacity is not created by proof verification. |
| DEC-102 / instant validator and credit weight | Admit finite, non-reused evidence under the receiving observer and task policy. Use current scope, conflicts, calibration and actual collateral where required. Provide an empirical route for newcomers; employer identity confers no privilege. |
| DEC-103 / zero switching cost disciplines every employer | Periodic self-custody can remove a fresh exit-signature dependency. Customer access, financing, legal terms, family constraints, proof costs and market structure remain. Test adoption, mobility and distributional outcomes. |
| DEC-104 / one thermodynamic law guarantees every outcome | Use shared authority, evidence, obligation and recovery contracts across domains. Royalties, care budgets, resource governance and systemic-risk models retain their finite, qualified profiles. No proof guarantees monopoly removal, perpetual solvency or an end to conflict. |

A new proof presentation is an evidence event, not a new service-use event, wage, royalty, title transfer or liability reservation. Preserve the previous economic, labor, ecological and care decisions. \[[302](references.md#ref-302)\]

<a id="page-65"></a>

## Core requirements / a recoverable continuous mesh

<sub>[PDF page 65](../wwaa-master-specification-v5.6.3.pdf#page=96) · section key `master_streets_invariants`</sub>

CORE-44–51 bind the new interfaces to the existing owners and preserve prior obligations.

| ID | Proposed requirement | Boundary |
| --- | --- | --- |
| CORE-44 | Attack-cost, collateral and empirical-quality evidence MUST remain distinct. Fee-origin and recapture uncertainty MUST survive admission and display. | Spending money or arranging circular volume is not proof of useful work. |
| CORE-45 | A client MUST derive effects from actual scoped authority and reserve all-in exposure. Retrieved content and promoted memory MUST NOT grant themselves signing, disclosure or tool rights. | SPINE classes are not a process-security boundary; trust is not permission. |
| CORE-46 | An availability-dependent contract MUST identify recoverable bytes, keys, retention, responsible custodians and funded service gates. Custody and retrieval claims MUST name their tested scope. | A digest or custody signature alone proves neither availability nor decryptability. |
| CORE-47 | Acceptance MUST bind exact terms and supported critical semantics. Existing terms change only by an authorized amendment; unsupported critical meaning MUST fail before acceptance. | Never strip signed economic fields to manufacture compatibility. |
| CORE-48 | Offline effects MUST declare authority, disjoint resources, fencing and finality assumptions. Import/merge MUST preserve unresolved conflicts and original financial operations. | A signed limit can be copied; a bond may not cover all real losses. |
| CORE-49 | Dispute holds, evidence access, panel assignment, appeal and remedies MUST follow the accepted scoped process and actual authority. | Reversal, outage or a missing reveal alone is not proof of fraud. |
| CORE-50 | Discovery MUST distinguish sponsorship from empirical evidence and disclose source/coverage limits. Infrastructure debits MUST remain accepted, finite and attributable. | Signed omissions remain possible; a relay hop creates no automatic rent. |
| CORE-51 | A qualified client MUST support authorized active-state recovery and expose evidence, cover, freshness and uncertainty separately. Recovery MUST retain existing rights and duties. | A portable identity or reputation display cannot reset an obligation. |

NET, CLI, RES and DSP requirements qualify the corresponding network/client/archive/partition/dispute profiles. The prospective WWAA-ECONOMICS/1.1 charter, asset registry and protected payables remain unchanged.

<a id="page-66"></a>

## Reconciliation / identity, costs and client authority

<sub>[PDF page 66](../wwaa-master-specification-v5.6.3.pdf#page=97) · section key `master_streets_cost_decisions`</sub>

DEC-105–112 distinguish the intended outcome from the guarantees each mechanism can support.

| ID / design claim | Adopted interpretation |
| --- | --- |
| DEC-105 / one continuous anonymous reality | Use one contractual/evidentiary system without a fictional ledger. Federation remains asynchronous. Pseudonymous keys and substrate-neutral access do not hide endpoint, payment or timing metadata or establish independent actors. |
| DEC-106 / every loop burns KNC | Measure non-rebated, non-recaptured cost under the selected fee policy. A Commons/upstream transfer is not literal burn; subsidies or coalition receipts may offset it. Positive cost raises an attack price but does not prove it uneconomic. No universal per-hop tax is introduced. |
| DEC-107 / max-flow makes Sybils weight zero | Offer a local capacity-cut diagnostic under pinned roots, units, windows and shared budgets. A disconnected island has no support from those roots, not proven dishonesty. Bought bridges and poisoned roots remain; collateral is not quality or free cover. |
| DEC-108 / a subsidy flag reveals organic demand | Bind authenticated amount allocations and funding sources. Mixed and unknown origins remain distinct; a missing flag is not organic. Fungible transfers and hidden common control limit reconstruction. |
| DEC-109 / memory-class split is a hardware boundary | Isolate untrusted processors, the privileged broker, credentials and IPC explicitly. State and Procedures can also contain harmful content; only an applicable mandate and owner validation authorize effects. |
| DEC-110 / threshold trust makes injection toothless | A score never grants scope. Bind exact recipient, data, procedure, terms, asset, aggregate budget and replay policy. Out-of-scope proposals need new authority through a trusted path; harmful in-scope actions remain possible. |
| DEC-111 / strip proprietary fields at the border | Reject unsupported critical semantics before acceptance. Preserve signed material and distinguish validated projections from display annotations. Never remove an obligation or change its interpreter silently. |
| DEC-112 / one-click relay change guarantees exit | Provide complete authorized active-state bundles and independent restore drills. Connectivity, keys, runtime/proof support and source authority still matter; an uncertain payment stays uncertain after import. |

This review covers the proposed STREETS interfaces and protocol requirements. Its scope excludes deployed code and prior audit reports. \[[305](references.md#ref-305)\]

<a id="page-67"></a>

## Reconciliation / custody, partitions and adjudication

<sub>[PDF page 67](../wwaa-master-specification-v5.6.3.pdf#page=98) · section key `master_streets_recovery_decisions`</sub>

DEC-113–120 constrain failure handling and governance so the hardening layer does not recreate a central platform.

| ID / design claim | Adopted interpretation |
| --- | --- |
| DEC-113 / k-of-n signatures prove safe archives | Separate erasure reconstruction threshold, custody quorum and failure domains. Verify reconstruction/key recovery and fund setup before service activation. PoR is a qualified scheme, not a signature synonym or perpetual availability guarantee. |
| DEC-114 / dropped bytes trigger immediate slashing | Distinguish outage, expiry, inaccessible keys and evidence of a contracted breach. Use bounded notice, repair, scoped adjudication and authorized replication. Storage service is ongoing utilization; payment does not require invented ancestry royalties. |
| DEC-115 / pre-funded certificates prevent insolvency | Reserve disjoint value and fence each issuer and delegated spender with durable anti-rollback state. A copied certificate otherwise supports conflicting claims. Offline assurance depends on the fault model; collateral and total loss are different quantities. |
| DEC-116 / timestamps select one true history | Preserve authenticated observations and conflicts as branches; promotion remains governed. Exclusive resources need an authoritative reservation/sequence rule. Unrelated wall clocks cannot establish a universal winner, and finite damages may leave a shortfall. |
| DEC-117 / commit–reveal eliminates bribery | Commit to case, policy, ballot and salt before the reveal phase. It reduces early vote visibility; later disclosure, selective abort, collusion and verifiable post-reveal bribery remain. Encrypted evidence can be leaked by an authorized recipient. |
| DEC-118 / 2x appeal proves cartel corruption | Pin a finite accessible appeal policy and selection/conflict rules. Known disjointness does not prove independent control. An overturn is not misconduct; slash only an established violation under the accepted remedy authority. |
| DEC-119 / canaries govern routing and demurrage | Run consented, funded, bounded exit drills; publish scoped observations and allow review. Each observer decides reliance. A canary cannot levy a new charge, seize funds or cancel another participant's rights. |
| DEC-120 / founders and every hop earn native rent | Founders have no exceptional protocol keys. List real administrative scopes and fund actual accepted relay/index/client/archive services from capped fees or finite earmarks. Preserve HCE restrictions and prevent synthetic path insertion. |

Existing CORE-10, care protections, finite recoveries and separate economic/dispute states continue to apply. These decisions do not replace prior lifecycle, publisher-rights or institutional qualifications. \[[305](references.md#ref-305)\]

<a id="page-68"></a>

## Core requirements / community policy without inherited privilege

<sub>[PDF page 68](../wwaa-master-specification-v5.6.3.pdf#page=99) · section key `master_attest_invariants`</sub>

CORE-52–58 add scoped attestation support while retaining the existing evidence, authority and funding boundaries.

| ID | Proposed requirement | Decisive limit |
| --- | --- | --- |
| CORE-52 | The core MUST authenticate actual authority without granting routing, price, ledger, demurrage or collateral privilege solely from personhood or an application credential. | Real funded cover can change who supplies a reserve; the badge itself cannot. |
| CORE-53 | An attestation MUST bind its exact predicate, issuer scope, holder relation, observation, policy, validity/status and disclosure terms. Consumers MUST distinguish signature validity from substantive acceptance. | Presence, skill, membership, uniqueness and future indemnity are different claims. |
| CORE-54 | Bonded reliance MUST identify the covered breach, responsible signers, finite liability terms and actual owner-acknowledged resources. No dependency path or later subject fault may expand signer liability automatically. | An authentic statement can be wrong; a true past statement can coexist with later bad conduct. |
| CORE-55 | Warranty duration and prospective decay MUST be agreed before reliance. Expiry or reduced new cover MUST NOT erase accepted exposure, timely claims, unknown effects or surviving rights. | Separate observation, credential validity, coverage, notice and reserve-release clocks. |
| CORE-56 | A nullifier profile MUST declare its secret binding, namespace, purpose, reuse period and atomic admission/recovery rule. It MUST NOT claim person-level uniqueness from a credential-use predicate alone. | Reissuance, multiple issuers, secret sharing and partitioned admission need explicit treatment. |
| CORE-57 | Privacy claims MUST bind the exact proof relation and disclose status, issuer, funding, timing and recovery limitations. Private holder material MUST remain outside untrusted model/terminal access. | Unlinkable proof bytes do not make every surrounding transaction unlinkable. |
| CORE-58 | Attestation fees and application admission MUST be explicit, bounded and scoped. Providers MUST preserve authorized portability and applicable protected care/appeal paths. | No universal issuer toll, unsupported credential gate or automatic care-status cancellation. |

SPINE-ATTEST is an optional profile under the existing owners. ATT, PRV and BND requirements qualify statements, presentations and bonded reliance. WWAA-ECONOMICS/1.1 and all previous CORE requirements continue to apply.

<a id="page-69"></a>

## Reconciliation / what an attestation can establish

<sub>[PDF page 69](../wwaa-master-specification-v5.6.3.pdf#page=100) · section key `master_attest_primitive_decisions`</sub>

DEC-121–128 preserve the community-building intent while limiting claims to their actual evidence and authority.

| ID / design claim | Master decision |
| --- | --- |
| DEC-121 / identity-blind Layer-0 | The protocol is neutral to personhood and community badges, while still authenticating keys, tenants and permissions. Protocol layers are not the ecological Commons Layer-0, and application layers are not settlement-chain rollups. |
| DEC-122 / PGP failed because signatures are free | Free key creation and cross-signing are Sybil concerns, not a complete historical explanation. OpenPGP certification semantics, observer trust roots and actual issuance practice remain distinct; bond attachment does not prove real-world checks. |
| DEC-123 / bonds make identity self-policing | Bonding supplies accepted financial exposure. Collusion, false observations, paid bridge edges, correlated failure and profitable fraud remain possible. Economic capacity does not become empirical merit or a uniqueness oracle. |
| DEC-124 / subject fraud liquidates upstream signers | Adjudicate the signed duty: false signing, an agreed process breach, or a separately accepted conduct guarantee. A truthful presence check does not insure all future behavior. Preserve finite signer scope and actual pledged resources. |
| DEC-125 / 5,000 KNC in active bonds proves cover | A pool snapshot is different from beneficiary-specific reserved coverage. Bind the asset, authority, status, sharing/priority policy and actual reservation. Multiple presentations cannot pledge the same available amount repeatedly. |
| DEC-126 / every prerequisite earns a micro-royalty | Accepted predicate-use fees can fund real verification services, with event deduplication and conserved allocation. Merely appearing in a dependency graph grants no right to charge every later presentation or public transaction. |
| DEC-127 / no trust path means a fake identity | An isolated credential has no support under that observer's admitted roots. It is unknown under that view. It is not automatically false, barred globally or entitled to stake-based quality. |
| DEC-128 / identity apps can never become tollbooths | Core neutrality is enforceable within its scope. Application popularity, issuer coordination and coercive market defaults can still concentrate power. Require export, visible policies, alternative accepted evidence where the use permits it, and measured access/cost outcomes. |

These design decisions imply no finding of fraud by any guild or credential issuer. Historical claims use the limited primary-source scope stated in the attestation chapter. \[[317](references.md#ref-317)\]

<a id="page-70"></a>

## Reconciliation / unlinkability, uniqueness and time

<sub>[PDF page 70](../wwaa-master-specification-v5.6.3.pdf#page=101) · section key `master_attest_privacy_decisions`</sub>

DEC-129–136 preserve privacy and configurable warranties without silently strengthening their guarantees.

| ID / design claim | Master decision |
| --- | --- |
| DEC-129 / VC2 and BBS standardize the whole proof | VC2 is a data model; the selected BBS draft supplies defined disclosure, holder-binding and pseudonym features. Arbitrary predicates, hidden status and bonded-cover claims need their own qualified relations and authority bindings. |
| DEC-130 / Hash(secret_key, guild_id) proves one human | Use a dedicated credential-bound secret and authenticated domain-separated scope under a specified construction. A reused credential can be detected; one natural person across issuers, credentials or replacement secrets requires an enrollment policy with explicit limits. |
| DEC-131 / every presentation is unlinkable | Within-scope nullifier reuse is deliberately linkable. Names, timing, rare claims, status indices, bond references, shared verifier scopes and recovery can link presentations. State the actual leakage model and supported anonymity set. |
| DEC-132 / bitmaps eliminate issuer dependence | Signed bulk lists, mirrors and caching can reduce per-use issuer contact. Freshness, rollback, list correlation and publisher availability remain. A hidden status index needs an appropriate proof; a stale list is not current proof of non-revocation. |
| DEC-133 / self-custody prevents every hostage | Deliver authorized credential/proof inputs and recovery material under surviving terms. Local bytes do not ensure decryption, supported proofs or future status availability. Keys and holder secrets belong in protected custody, not model-readable Notes. |
| DEC-134 / the user may freely shorten warranty | Participants may propose configurable terms and choose among offers. Bound signers and relying parties must accept the original cover or its authorized amendment. A subject, issuer or client cannot reduce another party's existing protection unilaterally. |
| DEC-135 / decay releases all liability over time | Prospective limits may decline for new reliance. Preserve accepted allocations, claims and unknown effects until their actual release rules hold. Return unused collateral after defined notice/reconciliation gates; expiry does not erase every external duty. |
| DEC-136 / badges ration support by default | A voluntary app may use a scoped admission or provider predicate. It cannot silently replace existing care eligibility, assisted access, crisis handling or appeal with a humanity badge. Observed adoption percentages are not asserted. |

The twelve-month illustration is configurable, not a universal protocol constant. No claim of perfect anonymity, automatic one-person uniqueness or permanent solvency is adopted. \[[317](references.md#ref-317)\]

> Crypto scope: legacy remains legacy; Chapters 36/38 govern selected assurance and migration.

<a id="page-71"></a>

## Core requirements / conservation across execution domains

<sub>[PDF page 71](../wwaa-master-specification-v5.6.3.pdf#page=102) · section key `master_fork_invariants`</sub>

CORE-59–66 qualify optional branch profiles without imposing a new blockchain, asset, constitutional procedure or proof system on P1.

| ID | Proposed requirement | Controlling distinction |
| --- | --- | --- |
| CORE-59 | Branch-sensitive signatures MUST bind authenticated expected context, actual payload, exact encoding, profile/purpose and original operation. A historical source signature MUST NOT become a destination execution mandate. | Evidence portability and action replay are different operations. |
| CORE-60 | Accepted ancestor principal MUST have one authoritative allocation history or provably disjoint preallocation, with per-asset integer conservation across all descendants. Delayed nullifier exchange MUST NOT authorize concurrent claims. | A nullifier is an identifier/check under an authority; it is not the serialization mechanism. |
| CORE-61 | A branch transition MUST inventory available assets, encumbered resources, accepted obligations and unresolved effects separately. It MUST preserve their owning authority and prevent duplicate use or unconsented liability erasure. | Free principal, an escrow balance and a beneficiary's claim are not interchangeable. |
| CORE-62 | Inter-branch acceptance MUST identify the verified source state, destination/channel scope, finality and freshness assumptions, proof relation and replay/recovery contract. | Valid computation, canonical finality, availability and real-world truth need separate evidence. |
| CORE-63 | Cross-branch use and royalties MUST retain rights and exact obligation/asset identity. Netting MUST have discharge authority and reservation/finality fences; residual payment, credit or conversion MUST have qualified resources. | An outbox proof is not native destination money or permission to use foreign content. |
| CORE-64 | Exclusive physical claims MUST use an actual accepted asset/right authority and fenced handover. Geospatial indices, heartbeats or copied receipts MUST NOT create exclusive custody. | Conflict controls stay scoped; an outage is not proof of loss of title or all-service termination. |
| CORE-65 | Continuity migration MUST preserve support decisions, consent/representation, protected funds and actual liabilities. Modeled future inflows MUST remain distinct from funded cover and liquid resources. | A headcount ratio or an immutable software rule is not a solvency certificate. |
| CORE-66 | Clients MUST use an authorized anchor policy and expose material changes in assets, cost, rights or counterparties. Claim/activation/spend recovery MUST preserve UNKNOWN effects and late valid claims. | A dispatcher recommendation, sunset date or background proof cannot grant spending authority. |

FRK, IBC and RLK specify these proposed requirements under the existing ten owners. All earlier CORE, CARE, PER, CLIENT, SPINE-ATTEST, rights and resource-conservation rules remain controlling.

<a id="page-72"></a>

## Reconciliation / replay, ancestor money and ordinary users

<sub>[PDF page 72](../wwaa-master-specification-v5.6.3.pdf#page=103) · section key `master_fork_allocation_decisions`</sub>

DEC-137–143 preserve the intended conservation and usability while removing unsupported cross-branch atomicity.

| ID / proposed mechanism | Integrated protocol decision |
| --- | --- |
| DEC-137 / lawful forks preserve one currency | Define which asset authority and peer policy recognize the allocation. An arbitrary operator can copy records or issue a new instrument outside that agreement; the protocol cannot prevent every copy or guarantee equal market value. |
| DEC-138 / hash concatenation creates replay immunity | Pin typed canonical bytes, domain/version/purpose, expected authenticated branch and transaction scope. Distinct branch identities require an accepted descriptor/activation rule. Historical evidence is verified in its original domain. |
| DEC-139 / synchronized nullifier roots prevent two claims | Two disconnected branches can each accept an unseen claim. Use one accepted ancestor allocation authority or precommitted disjoint rights; uncoordinated claims remain pending. Eventual root exchange detects conflicts but does not serialize them. |
| DEC-140 / arbitrary slice indices permit any ratio | Bind each allocation to the exact ancestor entitlement, remaining budget, allocation plan and original operation. A new index, child branch or account alias cannot create another allowance. Conservation includes every descendant. |
| DEC-141 / freeze all balances and activate them freely | Inventory protected encumbrances, reserves, payables, resource rights and unresolved operations. Allocate only eligible free principal; separately assign or service surviving obligations under accepted authority. No double-counted collateral. |
| DEC-142 / ClaimAndSpend is always atomic and free | A single owner may transact locally; separate authorities need a recoverable saga or separately qualified commit protocol. Sponsor any client-absorbed execution fee from an actual budget. Preserve unknown effects and report incomplete activation. |
| DEC-143 / 180 epochs and dispatcher-selected default | Use a prospectively accepted migration policy with explicit epoch/time meaning, retention and late-claim handling. A holder or authorized representative chooses the anchor; a dispatcher can recommend, not seize branch-selection authority. |

The proposed BLAKE3/Poseidon formulas are not mandatory primitives for a Lean Core deployment. Preserve supported existing hashing/signature profiles and qualify additional algorithms explicitly. \[[319](references.md#ref-319)\]

> Crypto scope: legacy remains legacy; Chapters 36/38 govern selected assurance and migration.

<a id="page-73"></a>

## Reconciliation / what an inter-branch proof actually proves

<sub>[PDF page 73](../wwaa-master-specification-v5.6.3.pdf#page=104) · section key `master_fork_bridge_decisions`</sub>

DEC-144–150 separate verification, rights, obligations and settlement rather than treating a bridge proof as universal authority.

| ID / proposed mechanism | Integrated protocol decision |
| --- | --- |
| DEC-144 / proof of an epoch establishes the accepted chain | A transition proof binds a particular program and committed inputs. The client still needs its declared canonical-finality, checkpoint, freshness and upgrade model; valid competing histories and data unavailability need explicit handling. |
| DEC-145 / constitutional validity and instant quarantine | Use protocol transition-validity semantics under a pinned verifier. The proof does not establish lawfulness, physical observations or future solvency. Local scoped rejection/pause preserves existing claims and review; it is not a universal automatic ban. |
| DEC-146 / an active ForeignBOMStub permits execution | Registration/inclusion does not supply a license, complete rights closure, current non-retraction, bytes or attribution truth. Bind source domain/revision and the actual accepted grant, royalty terms and availability/status evidence. |
| DEC-147 / source outbox credits native destination KNC | Create the source obligation and authorized reserve durably. The receiving side first records verified evidence/receivable state; spendable credit requires qualified transfer, redemption or accepted funded underwriting. Preserve original operations and UNKNOWN. |
| DEC-148 / automatic netting and AMM settlement | Net compatible matured obligations only under consent and exact asset identity. KNC on different branches may be different instruments. Conversion requires a quote, fees/slippage limits and actual liquidity; an AMM is optional and can fail or run short. |
| DEC-149 / PER verifies natively as portable reputation | Retain original issuer, branch, proof/profile, evidence basis, status and permitted disclosure. A receiving party can evaluate supported historical evidence; it grants no automatic validator weight, credit or current insurance. |
| DEC-150 / one hardcoded origin root broadcasts everywhere | Use the actual authorized issuer and scoped signed correction. Preserve authenticated cursors, status freshness, replay and compartment permissions. A shared constant grants no revocation authority and cannot deliver instantaneous global propagation. |

WWAA-IBC is a proposed profile name. Using established inter-chain specifications as precedents does not advertise wire compatibility, deployed interoperability, proof completeness or risk-free conversion. \[[319](references.md#ref-319)\]

<a id="page-74"></a>

## Reconciliation / physical assets and funded continuity

<sub>[PDF page 74](../wwaa-master-specification-v5.6.3.pdf#page=105) · section key `master_fork_continuity_decisions`</sub>

DEC-151–156 preserve singular accepted rights and continuing obligations with explicit physical, financial and decision authorities.

| ID / proposed mechanism | Integrated protocol decision |
| --- | --- |
| DEC-151 / H3 coordinates identify one ownable object | An index helps discover claims. Define the actual asset, right, depth/volume, period and authority; overlapping legitimate rights and mixed-resolution geometry need explicit treatment. A coordinate or device key is not title. |
| DEC-152 / three liveness sources establish exclusivity | Custodian, telemetry and auditor evidence can be stale, correlated or false. Exclusive issuance requires an accepted registry/asset authority and fencing. An unavailable witness can block new risk; it does not create a competing owner. |
| DEC-153 / contested freeze stops the entire physical node | Freeze only disputed new dispositions or transfers within actual authority. Preserve safe existing services, protected care, earned payables and review. A software lock cannot physically stop an uncooperative operator. |
| DEC-154 / (alpha - beta) L is an actuarial deficit | Treat it as an illustrative negotiated sharing rule under stated assumptions. Headcount, capital attribution and need-weighted liability differ. Map actual assets, program obligations and stresses without counting a beneficiary or reserve twice. |
| DEC-155 / future demurrage is equivalent to prefunding | A contingent revenue share may support a defined obligation but is not cash or an automatically adequate reserve. Specify funded security, valuation, liquidity/runway, shortfall action and finite exposure. Software cannot guarantee future revenue or perpetual participation. |
| DEC-156 / fork immutability means no remedies or changes | Preserve accepted claims, holds and history, including authorized corrections, appeals and compensating events under their actual policies. A protocol-profile decision cannot rewrite external obligations, authorize every penalty or cancel continuity care. |

The protocol can make accepted commitments and their execution more inspectable. It still relies on the authorities that control the relevant asset, service or funds. Entry, exit, care decisions and disputed remedies retain the scoped governance already required by the master.

Allocation, execution and continuity decisions are scoped to the accepting participants. Amendments to governance documents are outside this profile.

<a id="page-75"></a>

## Cryptographic precedence / preserve history across profiles

<sub>[PDF page 75](../wwaa-master-specification-v5.6.3.pdf#page=106) · section key `master_v53_assurance`</sub>

A master revision does not silently change earlier signatures, content identifiers, grants or payment instruments.

| Context | Controlling interpretation |
| --- | --- |
| Fresh current PQ deployment | Select WWAA-CRYPTO-PQ/0.2 under Chapter 38 and pin actual algorithms, parameters, encodings and dependencies. Earlier /0.1 admissions retain their accepted rules until an authorized transition. No silent fallback. |
| Earlier concrete examples | Ed25519, SHA-256 tags, curve-based credential examples and older signed envelopes remain legacy references where explicitly shown. They do not satisfy a new end-to-end PQ claim merely because this master has a new cover. |
| Imported history and existing claims | Retain original bytes, suites, authority, timestamps, protected reserves and recovery state. A new digest or countersignature can bind an admitted migration record but cannot recreate an uncompromised original signature. |
| External rails or incomplete transport | Report the limited assurance of the actual dependency. A PQ application signature does not repair a curve-dependent certificate, key exchange, settlement authority, bridge wrapper or validator committee. |
| Lean Core and optional proofs | P0/P1 architecture still needs no custom consensus chain, native KNC or STARK prover. The selected cryptographic suite is distinct from the choice to add a proof, settlement rail, discovery service or Commons program. |

Chapter 36 controls general crypto and migration requirements; Chapter 38 controls the v5.4 successor selection. Earlier protocol fields retain their authority and economic meaning. Canonical bytes and algorithm tags are explicit: Keccak-256, SHA3-256 and length-qualified SHAKE256 cannot share an ambiguous identifier.

> **COMPATIBILITY IS AN ADMISSION DECISION**
>
> A candidate implementation may support a legacy peer and a PQ peer through separate, explicitly scoped profiles. It must not call that bridge quantum safe end to end if any trusted effect still depends on the excluded primitive. Unsupported required capability remains a visible refusal or pending integration task.

This is a proposed engineering target, not a claim of NIST module validation, deployed PQ consensus or immunity to future AI-assisted cryptanalysis. Research propositions remain versioned and qualified; accepted prior obligations are not canceled by a suite label.

<a id="page-76"></a>

## Core requirements / cryptographic scope and recovery

<sub>[PDF page 76](../wwaa-master-specification-v5.6.3.pdf#page=107) · section key `master_v53_crypto_invariants`</sub>

CORE-67–71 govern the selected v5.3 PQ target and its interaction with existing owners.

| ID | Proposed requirement |
| --- | --- |
| CORE-67 | A claimed end-to-end PQ path MUST inventory and qualify every relied-on signature, certificate, key-establishment step, proof wrapper, commitment, validator, credential and bridge dependency. An excluded dependency prevents that complete assurance claim. |
| CORE-68 | Digest and signature bindings MUST specify exact canonical bytes, purpose, algorithm, parameters, output length, version and execution domain. Changing a digest suite MUST create an explicit versioned mapping, never reinterpret an old identifier. |
| CORE-69 | Conjunctive signatures MUST bind one typed payload and all required key/suite identities; every required component MUST verify. Proof acceptance MUST bind the exact relation, public inputs and complete verifier path, with no hidden classical fallback. |
| CORE-70 | Cloneable agent runtimes MUST use qualified stateless signing. Sessions MUST separately define key establishment, KDF, record protection, confidentiality, replay control, restart epochs and compromise recovery; a signature or MAC alone grants no transferable execution authority. |
| CORE-71 | Recovery and suite restriction MUST follow an independently authorized precommitted policy with monotonic owner-visible epochs and fences. An operational suite cannot replace that recovery authority; alerts cannot confer a global ORIGIN god-key or erase existing claims. |

A signing primitive can be stateless while the account, nonce, channel, reservation and recovery protocol remain stateful. Those states still need durable ownership and replay handling. Removing elliptic curves does not eliminate software defects, secret theft, correlated implementation failures or malicious inputs.

CRY-001–040 develop the requirements. FRK execution domains and original-operation recovery remain controlling. Pinned verifier code does not supply fresh authority, available witness bytes, true sensor observations or liquid funds.

<a id="page-77"></a>

## Core requirements / automation, disclosure and bounded models

<sub>[PDF page 77](../wwaa-master-specification-v5.6.3.pdf#page=108) · section key `master_v53_workflow_invariants`</sub>

CORE-72–76 connect workflow evidence, economic effects and publication claims without weakening earlier safeguards.

| ID | Proposed requirement |
| --- | --- |
| CORE-72 | NLI, EBR and other learned results MUST be recorded as scoped evaluator evidence with pinned inputs, model/version, thresholds and limitations. A deterministic owner gate MUST separately enforce the current mandate, applicable constraints, resource state and required escalation. |
| CORE-73 | Discovery manifests and protocol adapters MUST declare exact capabilities and current terms. Registration, a 120-byte pointer, a bond or a successful handshake MUST NOT substitute for permission, integration validation, available capacity or a complete SLA. |
| CORE-74 | Every export MUST satisfy the actual tenant and rights policy, including derived topology, templates, benchmarks and proofs. Private endpoint names, redaction and ZK labels MUST NOT be treated as access control or a universal absence-of-leakage guarantee. |
| CORE-75 | Royalty, trust-flow, demurrage and liability models MUST preserve exact assets, funded budgets, accepted terms, reserved cover and scoped decision authority. Mathematical scores cannot mint money, double-pledge capital, prove common ownership or establish care solvency. |
| CORE-76 | Implementation and publication claims MUST identify their evidence status: design intent, verified source, draft design, measured result or qualified implementation. Formal artifacts MUST expose assumptions and match the intended state transition; a build or proof of a different statement cannot certify this protocol. |

Routine work may proceed automatically when all required conditions hold. Missing mandatory evidence, stale policy, disputed resource state or a required principal decision enters a defined pending/escalation path. An evaluator score must never become an implicit signing key or permission to broaden disclosure.

FLW-001–028 and MOD-001–024 develop these requirements. Existing CARE, RIGHTS, SCARCITY, VOUCH, PER, CLIENT and dispute protections remain applicable to the actual domain.

<a id="page-78"></a>

## Reconciliation / from HIA pilot to admitted workflow

<sub>[PDF page 78](../wwaa-master-specification-v5.6.3.pdf#page=109) · section key `master_v53_workflow_decisions`</sub>

DEC-157–163 define the evidence needed to substantiate the proposed integration.

| ID / design claim | Integrated decision |
| --- | --- |
| DEC-157 / current HIA homepage and hidden research | Treat the website description as a design assumption. A failed public fetch leaves the route inventory unknown. Verify the current site and repository before describing available services. |
| DEC-158 / 120 bytes and O(N²) to O(2N) | Separate a compact discovery-pointer target and hub-style connection count from full signed manifests, PQ keys and semantic integration effort. Measure the selected representation, churn and permission checks; no overall onboarding complexity guarantee follows. |
| DEC-159 / NLI and EBR eliminate staff bottlenecks | Treat learned checks as calibrated evidence. The deterministic owner gate still checks current permission, inventory, consent and required human review. A low energy or high entailment score cannot authorize a purchase or certify real-world correctness. |
| DEC-160 / a succinct proof auto-settles the result | Bind a supported proof to the exact program, model, input commitments, output, policy and operation. It establishes that relation under its assumptions; actual settlement still needs accepted terms, owner authorization and funds. |
| DEC-161 / PrivateFactsURL and ZK-PER keep all secrets | Use real authentication, field/audience access, egress policy and minimal disclosure. Derived graphs and benchmark aggregates can leak structure. Pin each PER predicate and permitted presentation; prove only the stated privacy relation. |
| DEC-162 / provenance parents automatically set splits | Accepted licenses and contribution terms establish obligations. A DAG records provenance and permitted allocation; neither inclusion nor a graph weight invents ownership, price or a royalty entitlement. Preserve exact integer conservation. |
| DEC-163 / open entry plus max-flow defeats Sybils | Keep title-free participation while allocating actual funded tasks under observer policy and bounded exposure. Max-flow is a capacity calculation over admitted evidence; funded adversaries, collusion and uncertain control remain threats. |

The homepage brief uses concrete operational language and links to the research detail. It must not advertise the proposed proof stack, quantum assurance or staffing automation as already deployed. \[[325](references.md#ref-325)\]

<a id="page-79"></a>

## Reconciliation / conservative crypto without universal guarantees

<sub>[PDF page 79](../wwaa-master-specification-v5.6.3.pdf#page=110) · section key `master_v53_crypto_decisions`</sub>

DEC-164–170 separate the research rationale, exact algorithms, proof path and operational cost.

| ID / design claim | Integrated decision |
| --- | --- |
| DEC-164 / Ethereum standardized the full pivot | The cited PQAI posts state a research direction and recommendation. Preserve their dates and source status; referenced EIPs/BIPs are proposals, not evidence that Ethereum, Bitcoin or WWAA already deployed the complete transition. |
| DEC-165 / attacked-round ratios rank absolute security | Report the cited reduced-round findings with their attack models and provenance. Different constructions and attack conditions do not provide a normalized security ratio or establish a full-round break. AI progress motivates review, not a proven deadline. |
| DEC-166 / one sponge family makes every path safe | Pin the exact Keccak/SHAKE function, domain encoding and security target. Wider output is not unlimited security. A shared primitive simplifies implementation but creates correlated exposure; preserve controlled suite agility and independent recovery. |
| DEC-167 / every STARK is automatically post-quantum | Inspect the complete commitment, Fiat-Shamir, recursion, wrapper, verifier, validator and transport path. FRI/WHIR-style choices need exact soundness and quantum assumptions. An excluded curve-based wrapper or trust anchor invalidates the stronger path claim. |
| DEC-168 / stateless signing solves VM snapshots | Use stateless signatures in cloneable agents; preserve durable account/session replay state, fresh randomness, fenced restart epochs and recovery. Stateless key use cannot prevent copied credentials, nonce reuse or duplicated external actions by itself. |
| DEC-169 / conjunctive signatures require unrelated breaks | Require both signatures on the same canonical context and payload. The proposed SLH-DSA plus ML-DSA pair needs qualification; RFC 10073 standardizes different traditional/PQ combinations. Shared hashes, code, entropy and key custody limit independence; budget actual large signatures. |
| DEC-170 / ML-DSA handshakes become private MAC channels | A signature authenticates; it does not establish a shared secret. Select a qualified KEM or provisioned PSK, KDF, key confirmation and authenticated encryption for confidential sessions. Shared MAC knowledge cannot prove which peer authored a transferable receipt. |

The new profile targets known quantum attack classes and implementation hazards. No algorithm or model is labeled immune to all future cryptanalysis. Existing cryptographic standards are cited by exact function and parameter set in Chapter 36. \[[325](references.md#ref-325)\]

<a id="page-80"></a>

## Reconciliation / identity, sealed ordering and migration

<sub>[PDF page 80](../wwaa-master-specification-v5.6.3.pdf#page=111) · section key `master_v53_recovery_decisions`</sub>

DEC-171–176 preserve account continuity and independent recovery while restricting the actual compromised capabilities.

| ID / design claim | Integrated decision |
| --- | --- |
| DEC-171 / current policy root is the permanent DID | Separate a stable account anchor from its versioned active policy root and owner-visible epoch. An authenticated update changes permitted keys without creating a new identity or resetting nonces, allocations, reputation history and obligations. |
| DEC-172 / LUCID hides keys until finality | The draft describes commitment before reveal after scheduling is fixed. That is not a general finality or key-theft theorem. Pin the real encryption/release mechanism, collusion model, availability, timeout and replay behavior; secrecy cannot repair a broken signature after disclosure. |
| DEC-173 / ORIGIN flags a suite off network-wide | An authenticated advisory is evidence. Each relevant authority applies its accepted emergency policy and fresh state. ORIGIN retains its scoped correction role; a status feed gets no universal ability to freeze accounts, rewrite policies or seize funds. |
| DEC-174 / revoke ROTATE_AUTH and owners are safe | Assess every affected action, including spend, delegation and disclosure. Recovery uses the independent precommitted owner policy, active epoch and original operation. Define partition/stale-status behavior and preserve funded claims; rotation-only restriction leaves other forgery paths. |
| DEC-175 / rehashing moves all legacy history into PQ | Preserve exact old bytes and verification context; introduce explicit algorithm-tagged mappings and admitted checkpoints. New hashing cannot establish that an already-compromised historical signature was genuine or erase unresolved effects. |
| DEC-176 / existing private proofs remain compatible | Inventory BBS-style credentials, Privacy Pass variants, PER proofs, selective-disclosure schemes and archive/bridge certificates. Qualify a PQ alternative or label the narrower assurance. Privacy, nonlinkability, availability and current authority need their own evidence. |

Recovery requires usable secrets and witnesses, not just a committed leaf. Specify high-entropy material, local custody, encrypted backups, authorized restoration and failure handling. A seed proof must bind the account, active policy epoch, destination operation and fresh challenge; no reusable public preimage should become a competing spending credential.

Historical signature verification and current action permission remain different operations. Neither an emergency algorithm policy nor a fork can erase earned payables, reserved cover, care decisions, pending cases or allowed remedies. \[[325](references.md#ref-325)\]

<a id="page-81"></a>

## Reconciliation / equations require owned resources and assumptions

<sub>[PDF page 81](../wwaa-master-specification-v5.6.3.pdf#page=112) · section key `master_v53_model_decisions`</sub>

DEC-177–182 give each model a precise meaning without converting a useful formula into an economic or physical guarantee.

| ID / design claim | Integrated decision |
| --- | --- |
| DEC-177 / inverse-DAG formula conserves royalties | Define orientation and eligible funded revenue. For W_ij forwarded from j to upstream i, require nonnegative outgoing fractions, sum_i W_ij &lt;= 1 and retained alpha_j = 1 - sum_i W_ij. A DAG gives a finite inverse series; production allocates bounded integers topologically with deterministic rounding. |
| DEC-178 / max-flow is Sybil immunity and replaces CAs | Max-flow/min-cut equality holds for a standard single-commodity capacity graph; coupled side constraints need qualification. Actual edge admission, independence, collateral reservations, root choice and resource reuse remain separate. Flow evidence grants neither organization identity nor base consensus or signing authority. |
| DEC-179 / node-bond differential equation funds pruning | Define units, accrual intervals, accepted charges and funded inflows. A continuous model is illustrative; discrete debits/credits must preserve account conservation and reserve floors. Expiring an index lease cannot delete history, active obligations or somebody else's rights. |
| DEC-180 / HHI triggers a solvent Continuity Endowment | Specify the market, window and uncertain control model. HHI is not proof of ownership, fraud or inevitable revenue. Adopt any charge prospectively under actual authority; HCE separately requires actual eligible assets, liquidity and protected claims. |
| DEC-181 / PoPE conjunction justifies superlinear liquidation | Triangulated observations remain fallible evidence. Pin liability units, reference footprint, parameters, finite reserved cover, findings, appeal and remedy authority. A formula cannot seize an unreserved treasury or make correlated sensors infallible. |
| DEC-182 / Lean and AI fuzzing certify the entire system | Select six precise state properties, expose every axiom and refinement assumption, and verify the intended statements. Differential tests can reveal disagreement, not prove both implementations correct. No proof of a model alone establishes real-world truth, liquidity or endowment solvency. |

Chapter 37 provides worked counterexamples, corrected models and a scoped formal-methods plan. INV-ENDOW-COVERAGE (the bounded solvency label), INV-FORK-CONSERVATION and INV-ATOM-01 have explicit premises; the identifiers are not self-validating certificates. \[[325](references.md#ref-325)\]

<a id="page-82"></a>

## v5.4 precedence / explicit targets and accepted history

<sub>[PDF page 82](../wwaa-master-specification-v5.6.3.pdf#page=113) · section key `master_v54_precedence`</sub>

Versioned protection changes future admissions under actual authority; it does not rewrite an earlier contract.

| Context | Controlling v5.4 interpretation |
| --- | --- |
| Fresh selected target | WWAA-CRYPTO-PQ/0.2 uses the qualified SLH-DSA signing selection and explicit confidential-channel profiles in Chapter 38. It excludes standalone ML-DSA authority and ML-KEM key establishment from that selected fresh assurance boundary. |
| Earlier WWAA-CRYPTO-PQ/0.1 | Its tier-2 SLH-DSA plus ML-DSA AND policy and tier-3 ML-DSA sessions remain earlier candidate choices. Existing accepted requirements survive until a scoped authorized cutover; no verifier may silently drop a required component. |
| Underlying cryptographic standards | The fresh selection is a risk-diversification decision. It does not declare ML-DSA or ML-KEM practically broken, change their standards status, or turn another candidate into a universally safe replacement. |
| Stateful signing exception | Cloneable agents retain stateless signing. A separate optional stateful signer must own nonduplicable signing state, anti-rollback and restart fencing; a RAM-only tree is not that control. |
| Confidentiality | The selected key-establishment mechanism, software delivery, custody and history must meet the stated scope. SHAKE-based signatures or a symmetric ratchet alone cannot create confidential bootstrap entropy. |
| Existing effects | No suite transition releases an unresolved hold, cancels an earned royalty, relabels an old signature, resets care funding or duplicates a resource allocation. |

Chapter 36 retains general CRY-001–040 requirements and now points its fresh selections to Chapter 38. The newer profile changes algorithms only where expressly stated; ownership, funds, rights, temporal evidence and physical authority retain their earlier meanings.

A public algorithm advisory is evidence. Each responsible owner applies its accepted policy and freshness rules. No globally privileged SPINE-ORIGIN key, constitutional amendment or compulsory economic levy is introduced. Chapter 39 adds financial profiles without changing this cryptographic selection.

<a id="page-83"></a>

## Core requirements / research and signing transitions

<sub>[PDF page 83](../wwaa-master-specification-v5.6.3.pdf#page=114) · section key `master_v54_auth_invariants`</sub>

CORE-77–80 bind the new protection to actual evidence, custody and acceptance rules.

| ID | Proposed requirement |
| --- | --- |
| CORE-77 | Cryptanalytic claims MUST identify the actual result, parameter regime, cost model, source status and construction applicability. An exposure percentage, asymptotic result or unchanged algorithm name MUST NOT substitute for a dependency inventory. |
| CORE-78 | Cloneable agent signing MUST remain stateless. Optional stateful signing MUST use a separately qualified authority with exclusive leaf/index allocation, rollback protection, fresh incarnation admission and complete exhaustion/recovery behavior. |
| CORE-79 | Suite changes MUST be independently authorized and versioned under the existing owner policy. Required components of accepted conjunctive envelopes MUST remain enforced until a prospective cutover; emergency unavailability is not consent to downgrade. |
| CORE-80 | Fresh confidential admissions MUST authenticate recipient key material, exact selected KEM/PSK, transcript, KDF, record protection and key status. A discovery URI, outer TLS session or deterministic ratchet MUST NOT supply unstated secret-establishment guarantees. |

The hash-oriented target still has assumptions: hash security, exact signature and proof constructions, entropy, parsers, side channels, key custody, trusted code and policy enforcement. Algorithm diversity can reduce some common dependencies; it does not make those dependencies independent automatically.

RCH, SIG and CHN requirements refine these rules. CORE-67–76, effect-time authorization and original-operation recovery remain controlling.

<a id="page-84"></a>

## Core requirements / confidentiality and physical continuity

<sub>[PDF page 84](../wwaa-master-specification-v5.6.3.pdf#page=115) · section key `master_v54_continuity_invariants`</sub>

CORE-81–84 preserve what a protocol version cannot repair by declaration.

| ID | Proposed requirement |
| --- | --- |
| CORE-81 | Confidentiality assessments MUST include recorded ciphertext, retained static decapsulation keys, backups, software delivery and secret erasure. Rekeying or changing wrappers MUST NOT claim to repair already captured ciphertext protected by an exposed earlier secret. |
| CORE-82 | Hardware evidence MUST name device, firmware, measured state, challenge, assurance, status scope and any certificate chain or its absence. Enrollment MUST NOT convert a weak bootstrap or copied key into continuing physical truth or unconditional PQ authority. |
| CORE-83 | Crypto migration MUST preserve identity, policy epoch, obligations and every unresolved operation with its encumbrances. Owners MUST block duplicate or conflicting effects until reconciliation; separately authorized unrelated work MAY proceed under its own available resources. |
| CORE-84 | Profile activation MUST follow interoperable negative/positive vectors, implementation and custody review, resource measurements, rollback analysis and an accepted owner policy. Newly published research and alternative standards MUST retain their exact evidence and deployment status. |

A completed handshake, authentic device report or mathematical proof is still a narrowly scoped fact. VOUCH owns money effects, service owners admit work, and dispute/eligibility authorities retain their own processes. Crypto status does not decide contribution merit, clinical need, fault or entitlement.

The publication supplies prospective requirements and acceptance fixtures. It does not execute key rotation, shut down external rails, install cryptography or alter an operating ledger.

<a id="page-85"></a>

## Reconciliation / the finding and the signing proposal

<sub>[PDF page 85](../wwaa-master-specification-v5.6.3.pdf#page=116) · section key `master_v54_decisions_a`</sub>

DEC-183–189 qualify the initial research interpretation and remove a snapshot-related regression.

| ID / proposal topic | Integrated decision |
| --- | --- |
| DEC-183 / research result and operational urgency | No practical break is established here. Use official sources with their actual regimes and cost models; record applicability and uncertainty. Research publication alone cannot authorize a protocol cutover. |
| DEC-184 / estimated 85% insulation | Replace the percentage with an object-by-object dependency inventory. MLWE key recovery, signature forgery, quantum hash collision, proof soundness and confidentiality need different mappings. |
| DEC-185 / prior ML-KEM exclusion | The v5.3 session table explicitly allowed qualified ML-KEM. The new target is a versioned change with an authenticated cutover, not a claim that the earlier architecture already removed this assumption. |
| DEC-186 / ephemeral trees and state management | Snapshots can clone the tree seed, counter and apparent fresh randomness. Restart creates safety only under a qualified fresh-epoch and exclusive-allocation authority; default agent signing stays stateless. |
| DEC-187 / handshake performance | Specify the complete workload and measure it. SLH parameter sets have different sizes and costs; a permutation timing is not a signed, authenticated, replay-protected handshake benchmark. |
| DEC-188 / retiring the border ML-DSA leg | A fresh pure-SLH suite is permitted under the new target. An existing AND contract still requires both components; migrate through independent authorized policy without relabeling an incomplete old signature. |
| DEC-189 / alternative signature families | Keep alternative families as separately qualified choices with current status, exact construction and shared dependencies. No constitutional two-family requirement or automatic candidate promotion is imported. |

These decisions aim to reduce structured-lattice reliance while keeping earlier authority and migration commitments intact. Chapter 38 records sources and proposed implementation gates. \[[350](references.md#ref-350)\]

<a id="page-86"></a>

## Reconciliation / confidential channels and inherited trust

<sub>[PDF page 86](../wwaa-master-specification-v5.6.3.pdf#page=117) · section key `master_v54_decisions_b`</sub>

DEC-190–196 make exposure, secret establishment and continued hardware assurance explicit.

| ID / proposal topic | Integrated decision |
| --- | --- |
| DEC-190 / object encryption and symmetric ratchets | A deterministic ratchet cannot create an unknown secret after its input becomes known. Choose an independently protected bootstrap and appropriate fresh entropy; preserve the actual forward-secrecy and recovery limits. |
| DEC-191 / alternative KEMs and hash-family purity | Pin the exact algorithm and revision, its status, hash internals, key/ciphertext sizes and implementation. Absence of a cyclotomic module does not prove immunity or make a construction SHAKE256-only. |
| DEC-192 / application-layer browser confidentiality | Client code and recipient-key delivery are security dependencies. If a compromised delivery path can replace the encryption code, object encryption cannot protect plaintext from that code. |
| DEC-193 / URI-pinned large public keys | A URI locates bytes; authenticated content, key status, retention and local custody establish usable key material. Static-key amortization retains an epoch compromise window and does not itself give forward secrecy. |
| DEC-194 / point-in-time device enrollment | Separate current device credentials from vendor evidence while retaining bootstrap provenance, compromise status, firmware change and challenge checks. A later hash commitment cannot rehabilitate a forged enrollment. |
| DEC-195 / hash-based proofs and quantum work factors | STARKs still use polynomial/field mathematics. Evaluate the actual commitment, transcript and verifier assumptions; quantum collision and preimage tasks have different bounds. No zero-risk claim follows. |
| DEC-196 / migration and historical exposure | Future authorization can move to a stronger policy while archived signatures and ciphertext retain their original status. Preserve source bytes, time/authority basis and prior obligations; use separate incident and recovery handling. |

Source statuses and parameter choices are dated. They are not an assurance of automatic ecosystem adoption, immunity to future attacks or measured latency. Existing constitutional exclusions and economic commitments remain unchanged. \[[350](references.md#ref-350)\]

<a id="page-87"></a>

## v5.5 precedence / claims, backing and adoption

<sub>[PDF page 87](../wwaa-master-specification-v5.6.3.pdf#page=118) · section key `master_v55_precedence`</sub>

A protected entitlement and the asset position funding it are different records with different rules.

| Context | Controlling interpretation |
| --- | --- |
| New opted-in private holdings | VOUCH-COMMONS-DECAY/1.0 applies one baseline share index to all redeemable private positions in its asset/issuer/authority domain. VOUCH-HOLD/1.1 funds protected claims and lifecycle costs separately. |
| Accepted prior liabilities | Preserve accepted claims through funded conversion or a separate legacy series. No freely interchangeable exempt path may remain inside the new indexed asset. Migration requires consent and funded continuity, never a retroactive principal cut. |
| Public-purpose Commons capital | Exemption requires non-redeemable program ownership without a private withdrawal/refund right. Public expenditure has independent purpose and allocation authority. Labels or donations alone do not establish this boundary. |
| Other carrying or concentration charges | Registry maintenance, custody fees and exposure-based overlays retain their own bases and consent. They cannot be disguised as the universal baseline index or silently financed from another beneficiary. |
| Fixed-point economics | The exact share numerator is authoritative. Floored balance displays and four-decimal examples are views, not a permission to collect or discard another fraction. |
| Proof and scope | The conservation argument covers admitted closed private-capital paths under explicit assumptions. It does not prove real service, stop subsidy fraud, prevent outside asset substitution or guarantee an economy-wide equilibrium. |

SYS-009 now distinguishes preserved beneficiary face values from private backing subject to an adopted index. Earlier simple-accrual examples remain explicitly legacy. The current crypto target stays WWAA-CRYPTO-PQ/0.2; no financial profile changes key authority or data permissions.

DEC-197 follows the existing DEC-183–196. Submitted aliases map as follows: INV-VOUCH-DECAY-01 to IDX-001/002/009; INV-VOUCH-HOLD-02 to HLD-005/006/008/017; INV-VOUCH-FAULT-03 to HLD-007/010/012/018; INV-VOUCH-EXEMPT-04 to CMS-001–008. These are cross-references, not duplicate requirements.

<a id="page-88"></a>

## Core requirements / indexed backing and funded floors

<sub>[PDF page 88](../wwaa-master-specification-v5.6.3.pdf#page=119) · section key `master_v55_accounting_invariants`</sub>

CORE-85–89 bind private value, exact accounting, time and available cover.

| ID | Proposed requirement |
| --- | --- |
| CORE-85 | An adopted decay asset MUST apply its pinned baseline index to every redeemable private share position, including holds, disputes, bonds and warranties. Changing keys or lifecycle labels MUST NOT reset or suspend that index. |
| CORE-86 | The ledger MUST conserve exact private and Commons numerators across index advancement, transfers, conversions, issuance and retirement. Read-time display rounding MUST NOT create a collectible charge or destroy owned fractional value. |
| CORE-87 | Index policy MUST bind asset, issuer/authority, epoch origin, duration, coefficient, arithmetic and precision limits. Accepted protected horizons MUST retain their guaranteed index lower bound or receive authorized funding before an adverse change. |
| CORE-88 | A protected face entitlement MUST have sufficient exclusively controlled backing and separately assigned carry through its accepted financial horizon. A service deadline alone MUST NOT stand in for the complete funded lifecycle. |
| CORE-89 | Buyer backing, seller restitution, fees, warranty tails and dispute reserves MUST name exclusive funding slices, payers and release priorities. The same collateral or parent allowance MUST NOT secure overlapping promises twice. |

A senior claim stays fixed because the admitted backing absorbs its cost under the agreed waterfall. The claim is not itself a privileged balance that can shelter the owner’s shares. If funding or authority is unavailable, the proposed guarantee cannot be advertised as secured.

IDX and HLD requirements supply the exact equations, records, transition conditions and bounded examples. Existing asset typing, idempotency, authorization and original-operation rules remain controlling.

<a id="page-89"></a>

## Core requirements / mandate, Commons and continuity

<sub>[PDF page 89](../wwaa-master-specification-v5.6.3.pdf#page=120) · section key `master_v55_funding_invariants`</sub>

CORE-90–94 preserve the user-approved ceiling and the boundaries of funded protection.

| ID | Proposed requirement |
| --- | --- |
| CORE-90 | Before an effect, the broker MUST atomically reserve all admitted exposure by asset, including carry, required fees and funded extension allowances, within the accepted mandate. Seller cover is a distinct acknowledgement; model text cannot approve either increase. |
| CORE-91 | DECAY_EXEMPT capital MUST have accepted non-redeemable public-purpose ownership with no depositor refund or private beneficial control. Authorized public disbursements MUST follow the declared conversion and private-share boundary. |
| CORE-92 | A fee credit MUST consume realized, disjoint share-time allocations under the same asset, beneficiary and levy policy. It MUST NOT refund baseline decay, cancel protected allocations, mint collateral or be reused through aliased receipts or fee/trust contributions. |
| CORE-93 | Extensions and warranty continuation MUST preserve funding lots, refund reference, earned claims and unresolved operations. Additional protected time MUST be funded before admission; expiry or an unfunded future recovery MUST NOT erase an accepted obligation. |
| CORE-94 | Migration MUST preserve claims and allocations through funded conversion or a separate legacy series, without a free par round-trip shelter in the indexed asset. Branches and rails MUST preserve custody, index generation and actual authority; offline calculation is not finality. |

A new carrying profile does not change care eligibility or authorize a reduction in already committed service. Any necessary private-hold carry has an identified permitted sponsor or operating allowance; programme funds and provider entitlements retain their own restrictions.

A finite reserve and a release policy have explicit failure limits. Beyond those limits, record the shortfall and continuing liability, and activate the accepted response; do not describe a deficient payment as a fully protected refund.

<a id="page-90"></a>

## Reconciliation / conservation and exact time

<sub>[PDF page 90](../wwaa-master-specification-v5.6.3.pdf#page=121) · section key `master_v55_decisions_a`</sub>

DEC-197–202 turn the shelter argument into an implementable, scoped accounting contract.

| ID / proposal topic | Integrated decision |
| --- | --- |
| DEC-197 / Zero-Shelter theorem | State a conditional closed-private-capital conservation result. The comparison uses the same initially controlled capital and time, with disclosed external flows and rounding; it is not universal Sybil impossibility. |
| DEC-198 / protected balances never decay | Preserve the fixed claim and fund its carry. For a newly adopted index, all private backing decays regardless of hold label; public-purpose exemption has a separate ownership test. |
| DEC-199 / 60-second or 1-second tick | Select 60-second economic epochs in the reference profile. Epoch origin and authority are explicit; transactions need not wait for a block and local wall-clock claims cannot reset the index. Other tick profiles need distinct negotiated policy. |
| DEC-200 / 4% per year | The example ratio uses continuous annual force 0.04 over a 365-day year. Label that convention; its effective annual loss differs from 4%. Live calculations use the pinned integer coefficient, not floating exp(). |
| DEC-201 / Q64.64 dust and skipped epochs | Pin one canonical recurrence and exact numerator ownership. Splitting a view or changing the calculation batch must not sweep fractions. A shortcut must reproduce the recurrence exactly or remain an unaccepted estimate. |
| DEC-202 / one index forever | Specify positive precision limits, checked intermediate widths, rate commitments and an authorized continuation before exhaustion. A reset or branch label cannot forgive elapsed decay or devalue old claims. |

The arithmetic reference distinguishes the ideal continuous example from the canonical discrete profile. Its tests are executed numerical checks; they are not formal verification of a deployed monetary system. \[[372](references.md#ref-372)\]

<a id="page-91"></a>

## Reconciliation / carry, cover and lifecycle

<sub>[PDF page 91](../wwaa-master-specification-v5.6.3.pdf#page=122) · section key `master_v55_decisions_b`</sub>

DEC-203–208 preserve the party’s promise without relying on an unfunded future transfer.

| ID / proposal topic | Integrated decision |
| --- | --- |
| DEC-203 / delivery T_max | Fund the entire admitted financial horizon, including applicable challenge, appeal, release and recovery allowances. A finite reserve cannot guarantee fixed nominal value through an arbitrary outage. |
| DEC-204 / existing Border bond is free cover | Use only an exclusive unencumbered slice. The lien can have no incremental baseline decay relative to the same already-held shares, but still has liquidity/opportunity cost and cannot also cover another risk. |
| DEC-205 / seller breach refund | After the accepted fault decision, transfer only the shares needed for the accrued protected loss and allowed rounding. Release the rest under its existing rules; neither every timeout nor the full lien is automatic forfeiture. |
| DEC-206 / loser pays dispute carry | Someone must pre-fund the extension before time is added. Later cost allocation is a separate bounded recovery; a hoped-for losing party cannot fund today’s protected floor. |
| DEC-207 / renewable warranty | A short funded epoch does not guarantee an unfunded multiyear promise. Reserve the whole accepted coverage or bind qualified continuation capacity; preserve timely claims and runoff when renewal fails. |
| DEC-208 / restart the hold on renewal | Keep immutable funding lots and the original refund reference across additions, partial releases and extensions. A new epoch or operation ID cannot erase accrued loss or reuse pledged cover. |

These changes retain COM, BDR, LAB, BND, CARE and VOUCH authority boundaries. Currency-value decay is distinct from the decline of an unused future attestation-offer ceiling. \[[370](references.md#ref-370)\]

<a id="page-92"></a>

## Reconciliation / Commons, credits and migration

<sub>[PDF page 92](../wwaa-master-specification-v5.6.3.pdf#page=123) · section key `master_v55_decisions_c`</sub>

DEC-209–214 separate public-purpose money from private cost relief.

| ID / proposal topic | Integrated decision |
| --- | --- |
| DEC-209 / one-way public pools | Prohibit depositor redemption and private beneficial control while permitting independently authorized public-purpose expenditure. Outgoing private value re-enters the selected share regime; a pool label does not prove eligibility or honest care. |
| DEC-210 / fee credits against 2% | Consume actual assigned decay receipts once against only the expressly offsettable Commons obligation. Preserve creator, seller, infrastructure and restricted-care entitlements; gross tariff and seller-net price are distinct variables. |
| DEC-211 / six months of free carry | Treat the six-month statement as a rough convention-dependent comparison. Full cost includes buyer and seller capital, any fee reserves, exact horizons and the allowed credit allocation; there is no universal zero-surcharge threshold. |
| DEC-212 / transparent P+C0 reserve | Reserve the complete buyer ceiling through the broker, including permitted fees, conversion margin and admitted extension/warranty costs. Show required commitment and expected release; do not hide seller liens inside the buyer’s approval. |
| DEC-213 / remove the old exemption now | Adopt prospectively. Preserve earlier liabilities through funded conversion or a separate legacy series; a freely interchangeable exempt balance would retain the shelter. Existing claims do not consent merely because the document changed. |
| DEC-214 / deterministic offline balance | A pinned index makes local calculation repeatable. Spend authority, clock uncertainty, branch allocation and external payment finality still need their own fences; a partition cannot mint a second funded floor. |

Leaving to fiat or another asset remains possible under its actual fees, liquidity and laws. The protocol does not establish a savings ban, guaranteed KNC demand or a proved anti-monopoly equilibrium. \[[370](references.md#ref-370)\]

<a id="page-93"></a>

## One ecosystem / a table, a model and a trade ring

<sub>[PDF page 93](../wwaa-master-specification-v5.6.3.pdf#page=124) · section key `master_worked_path`</sub>

**Proposed v5.6.1 application** · [37a / CORE-COMPOSITION](#page-37a) · [38a / Who can make a fact hold?](#page-38a) · [93a / One consultation, several decisions](#page-93a)

This illustrative path shows the full composition without forcing every transaction to use every optional profile.

| Step | Linked contract and authority |
| --- | --- |
| 1. Buyer intent | WWAAA records a bounded search for a restored walnut table and optional trade offer. Share only the approved geography, specifications and budget. Search consent is not a purchase mandate. |
| 2. Discover and inspect | ROUTE finds eligible listings and carrier options. SPINE stores attributed item observations; ORIGIN may help examine design/source provenance. None alone proves title or physical condition. |
| 3. Optional specialist service | Accept an advisory grant, including any scarce seat. A separate compute job needs input/worker/verifier rights, its own capacity and an accepted tariff such as 95/3/2. |
| 4. Quote and accept | Bind item revision, taxes, transport, inspection/return terms and price. Buying the table does not convey its CAD or advisory license. Stock, capacity and money remain distinct. |
| 5. Fulfill and observe | LOGISTICS records each custody handoff and exception. The buyer retains inspection evidence. A co-signed receipt updates custody, not every possible damage claim. |
| 6. Allocate eligible value | VOUCH records the merchant payable, carrier legs, any accepted creator share and funded fees. Knowledge 70/28/2 and compute 95/3/2 do not automatically apply to the table price. |
| 7. Clear mature debt | Consenting holders may submit eligible same-asset debts to CLEAR. A cycle can extinguish principal without new principal cash; fees and residual funding retain their own source and finality. |
| 8. Learn, review and repair | Observer-relative outcomes inform later routing. SPINE governs local memory; commerce remedies, origin corrections, trust updates and funded financial adjustments use separate authorities. |

> **WHAT THE MASTER MAKES COMMON**
>
> Identity, accepted terms, exact versions, evidence boundaries, finite budgets and recovery are common. Each service retains the additional facts needed to say what it delivered and what it still owes.

The same table can carry accepted restoration work, active component state and licensed design information. Material passports add measured lots and custody; stewardship adds scoped funded service. None automatically turns historical labor or the underlying land into an unlimited royalty on every later transaction.

---

<a id="page-93a"></a>

## One consultation, several decisions

<sub>Proposed v5.6.1 · Worked path · [Folio 93a](../wwaa-master-specification-v5.6.3.pdf#page=125) · section key `v561_93a`</sub>

### Example / a licensed maintenance estimate

A tenant asks for an estimate. The broker binds the provider, procedure revision, permitted disclosure, quoted fee and budget reservation. The procedure cites a licensed source. The request now touches a grant, a memory revision, an execution record and a payment. One request ID correlates the work. Each owner retains its local key.

### Before the request leaves

The publisher permits local use but forbids forwarding the underlying record. The submitting broker checks the intended egress and the recipient. The worker receives only the permitted input. If that projection cannot satisfy the job, the broker declines that dispatch and keeps unrelated queries available.

### While work is in flight

A withdrawal reaches the memory owner after the computation starts. The owner closes the revision to new promotion under its policy. The worker's historical completion remains evidence of work already done. Anyone requesting a fresh disclosure has to satisfy current authority again. The accepted fee for performed work follows the original terms.

### After a lost posting reply

The ledger reports an existing posting for the licensed use. A second receipt with another transport identifier describes that same use. The royalty owner reuses the event and issues no duplicate accrual. If the ledger cannot establish the posting, the reviewer sees the unresolved reference and retained exposure.

> The audit links revision, use, reservation, delivery and settlement through scoped references. It records the denied new disclosure and the paid original service as separate correct outcomes. Public logs need neither the tenant's identity nor the licensed source.

Related folios · [93](#page-93) · [97](01-concept-and-architecture.md#page-97) · [102a](02-memory-and-provenance.md#page-102a) · [117](04-exchange-and-assurance.md#page-117) · [125](05-publisher-rights-and-use.md#page-125) · [142](07-value-and-royalty-clearing.md#page-142) · [171](11-utilization-and-systemic-economics.md#page-171) · [447](35-from-a-bounded-workflow-to-the-mesh.md#page-447) · [553a](appendix-p-implementation-audit.md#page-553a)

<a id="page-93b"></a>

## Follow one 10 KNC consultation

**Worked path  /  Epoch-0** · [Folio 93b](../wwaa-master-specification-v5.6.3.pdf#page=126) · v5.6.2 review

**The pinned SDK splits a sponsored consultation into an 8 KNC compute service and a 2 KNC knowledge service. A future 12 KNC benchmark would measure a different service. [R3–R5]**

| At the initial index | Gross | Primary | Rights | Audit |
| --- | --- | --- | --- | --- |
| Compute 95 / 3 / 2 | 8.00 | 7.60 | 0.24 | 0.16 |
| Knowledge 70 / 28 / 2 | 2.00 | 1.40 | 0.56 | 0.04 |
| Combined KNC | 10.00 | 9.00 | 0.80 | 0.20 |

These are exact nominal examples at genesis precision. Actual settlement uses integer shares and the accepted split. Moving shares to rights or audit accounts does not retire them. Even the compute-only 5% outside the primary payment may support related beneficiaries.

### Who can fund the next job?

At issuance, the specification bounty pool holds 8 million KNC. A custodian treasury holds 1 million and eight built-in worker balances hold 125,000 apiece. Rights and audit accounts begin empty. A gross ledger total includes money the next caller cannot spend.

| Question | Arithmetic before decay, reserves and replenishment |
| --- | --- |
| How many at 10? | 800,000 one-way sponsored successes. At 60 per rolling hour continuously, about 555.6 days. |
| How many at 12? | 666,666 complete jobs with 8 KNC left. This is a price sensitivity calculation only. |
| Where is the bottleneck? | The pool pays 14,400 KNC per day at 60 hourly successes priced at 10. Even redirecting all first-day model decay would provide only about 822 KNC. |

> For the dashboard, show spendable sponsor balance minus commitments, realized net outflows, rejected work and days of coverage. A refunded attempt is not a funded sale.

[Economic review index](README.md#liquidity) · [Next insert 153a](09-commons-research-profile.md#page-153a)

---

<a id="page-94"></a>

## WWAAA / the idea in one picture

<sub>[PDF page 94](../wwaa-master-specification-v5.6.3.pdf#page=127) · section key `edge_picture`</sub>

A local assistant organizes approved material, finds missing expertise and accounts for explicitly funded rewards.

<a id="figure-3"></a>

**[View figure in the PDF](../wwaa-master-specification-v5.6.3.pdf#page=127)** · Figure 3. WWAAA is the local application. SPINE governs memory; WWAP-ROUTE finds expertise; WWAP carries consultations; VOUCH records funded obligations.

Start with one useful local node. Select folders, inspect what was captured, review draft knowledge and ask questions. The node can use approved local memory immediately; it does not require a populated public marketplace.

When knowledge is missing, policy may permit a mesh consultation, a web/paper lookup or a Request for Knowledge. Each source remains attributable, each purchase is bounded, and external evidence enters as an Episode before local approval.

> **TWO CONTROLS STAY VISIBLE**
>
> The owner decides what becomes authoritative or public. The payer decides what is funded. A citation creates an evidence link; money becomes payable only through an accepted, funded allocation and a valid beneficiary claim.

[← Opening and orientation](00-opening-and-orientation.md#page-1) · [Contents](README.md#contents) · [Chapter 1 — Concept and architecture →](01-concept-and-architecture.md#page-95)

