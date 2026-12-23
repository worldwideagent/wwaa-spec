# 102a | Chapter 2 / SPINE | Withdrawal races with promotion
@ 100 101 102 103 104 105 105a 342 388 553a

## CORE-101 application / SPINE admission

A worker has evaluated source revision R at policy epoch 7. The admission owner is about to publish candidate P, derived from R. Meanwhile the authorized publisher retracts R. The mere presence of R in a signed history supplies no present authority to use it.

! promotion

## The decisive check

Bind the candidate digest, exact dependency revisions, purpose, grant, policy epoch, expected target head, source status frontier and operation key. Immediately before committing a promotion, the admission writer MUST revalidate these facts under the same serialization boundary as the compare-and-set, provenance edges and eligibility update. Check every required ancestor, including a replacement dependency introduced during review.

A valid source check must remain enforceable until commit. Where a remote authority controls withdrawal, use an agreed conditional admission, fenced interval or equivalent ordered protocol. If a sequence gap, lost channel, expired authority or incomplete dependency graph makes that impossible, withhold the promotion. Re-read after restoring continuity.

> The source owner orders its withdrawal. SPINE owns local admission and serving. A cached answer, old approval or prior scan cannot close the interval between them. An already delivered copy can require notification or a remedy.

# 105a | Chapter 2 / SPINE | Repair a derivative without erasing history
@ 102 105 113 126 342 389 391 611 553a

## CORE-101 application / withdrawal and serving

When withdrawal wins the admitted ordering, the admission writer MUST block promotion using the superseded frontier. When promotion wins, retain the original decision and its provenance. Apply the later withdrawal at its effective scope. Immediately restrict any affected current use that requires that authority. Reopen evaluation using a permitted source or the accepted appeal route.

## Invalidate before the next use

Follow reverse dependencies to materialized views, cached responses, serving indexes, exported procedures and queued publication. A consumer MUST check current eligibility at release. Until a complete affected set is known, guard the relevant dependency scope. Continue independent requests. Respect retention, erasure and disclosure policy when preserving a decision, including a minimal tombstone where the content cannot be kept.

## CMP-SPINE-001 / adverse and recovery cases

Delay withdrawal event 8 and deliver 9. Admit no candidate that depends on the gap. Restore missing authenticated evidence in order. Replay 8 twice and require the same withdrawal and one downstream repair task. A contradictory event at 8 calls for review. Test both admission orders and a retraction arriving during revalidation.

Restore a backup from frontier 7. Fence the former writer and obtain the current frontier independently of that copy. Rebuild reverse edges and eligibility before serving. Crash just before and after admission or invalidation, then compare the head, ancestry, visibility and notification work. A stale worker cannot re-enable a retracted item.

> Distinguish proof of a past decision from permission to republish. The reviewer needs the affected revision, observed gap, blocked purpose, retained obligations, responsible issuer and safe next action.

# 131a | Chapters 1 to 6 | Who may use the input?
@ 96 117 113 125 131 514 515 516 538 565 568

## CORE-101 applications / discovery to allocation

Each rule applies when its transition is enabled. The named effect owner checks the related appendix record at the point of use.

## 1 and 4 / Discovery to request, Appendices A to C

The submitting broker MUST validate the selected endpoint, authority, recipient, operation scope and quote against the current mandate before release. Rebind or refuse a changed destination. Preserve an answer receipt only for its declared response. It cannot authorize a new request.

## 2 and 3 / Provenance to remedy, Appendix L

Use the SPINE admission rule at 102a and the withdrawal rule at 105a. The claim owner MUST bind evidence to the precise revision, occurrence and remedy power. A match alone cannot decide authorship or impose forfeiture. After a correction, retain the disposition and notify dependent users within scope.

## 5 / Grant to egress, Appendix Q

The disclosing owner MUST intersect purpose, term, audience and dependency permissions at egress. If a dependency is withdrawn after proposal, suppress unauthorized material. A narrower substitute that changes a critical term needs fresh acceptance. Reconcile prior use under its effective grant.

## 6 / Invitation to allocation, Appendix R

The supply owner MUST serialize the capacity decrement with issuance or reserve disjoint capacity before delegation. Race the last entitlement across two replicas, lose the winner's reply and retry. Require one allocation or an unresolved reservation until the original authority reconciles it.

# 178a | Chapters 7 to 11 | Keep obligations distinct from postings
@ 139 142 148 155 164 171 178 518 519 520 521 543 579

## CORE-101 applications / financial transitions

## 7 / Use and accrual, Appendix E

The royalty owner MUST identify one authorized use under the accepted rights and frozen contribution rule. Bind accrual to that event and its asset. Reordered receipts or overlapping provenance paths cannot create another use. Preserve accrued obligations after prospective withdrawal.

## 8 / Clearing decision, Appendix M

A prepared participant MUST retain its escrow while a cross-owner decision is uncertain. Verify the decision authority, exact member set, epoch and residual obligations before finalizing. A coordinator restart or a different participant's timeout cannot choose the outcome. Resume the original round by identity.

## 9 / Redemption, Appendix J

The issuer MUST bind any burn or retirement to the agreed delivery-versus-payment step. Keep failed conversion and unsettled delivery separately recoverable. Replaying a confirmed delivery can reproduce the same retirement evidence without consuming another unit.

## 10 / Endowment, Appendix Z

The programme owner MUST verify funded, permitted disbursement independently of eligibility. Preserve the beneficiary obligation if a custodian times out. Reconcile a replacement custodian against the existing allocation before moving any reserved right.

## 11 / Utilization and remedy, Appendix V

The utilization owner MUST deduplicate the qualifying event independently of payment. The remedy owner checks the accepted duty, finding, response window and cover before posting. Neither a high score nor repeated reports can expand the pledged amount.

# 233a | Chapters 12 to 16 | Bound evidence, budgets and price
@ 185 192 210 213 221 233 532 593 596 598 601 603 605 607

## CORE-101 applications / changing trust boundaries

## 12 / Enclave payout, Appendix AA

Before internal distribution, the ledger MUST preserve external payables, reserve duties and accepted restrictions across policy changes. An internal score can choose an eligible allocation only within remaining authority. Restore the same priority schedule after a crash.

## 13 / Border handoff, Appendix AB

The border owner MUST bind local and remote reservation identities, expiry conditions and liability for work in transit. Reconcile a missing acknowledgement with the remote authority. A gateway restart cannot release funds or resend a potentially mutating instruction by lookup.

## 14 / Portable evidence, Appendices AC to AG

The consumer MUST verify issuance, applicable history, scope, status and disclosure authority before relying on a portable result. Keep the witness delivery decision separate from admission, underwriting and payment. At a history gap, suspend affected reliance, request the missing chain and preserve earned claims.

## 15 / Projection to policy, Appendix J

The policy owner MUST distinguish observed assets and obligations from projected stocks, prices and adoption. Re-run changed assumptions before treating a forecast as decision support. A model output creates no spendable reserve.

## 16 / Price to acceptance, Appendix B

The accepting authority MUST bind the final terms, fee policy, quantity and quote validity. A delayed selection cannot silently take a new price. If earlier acceptance might already have committed, reconcile that operation before admitting a replacement.

# 279a | Chapters 17 to 21 | Decide what a receipt can establish
@ 243 247 253 257 259 267 278 279 517 524 535 547 571

## CORE-101 applications / evidence at the decision

## 17 / Outcome to consequence, Appendix N

The outcome owner MUST preserve observer scope, evidence lineage and disputed status. An appeal may revise the view used for a later decision. A financial remedy still needs a separate authorized finding and available cover under the accepted procedure.

## 18 / Evaluation to action, Appendix S

The evaluator MUST bind the information set, cutoff and completeness of the record. A correction prompts recomputation of affected uses. An evaluation or reputation report confers no trading, posting or transfer authority.

## 19 / Checkpoint to release, Appendix D

The relying ledger MUST check the intended history or compartment, verifier policy, branch and applicable finality before admitting a dependent release. Preserve unresolved cross-ledger exposure after a partition. A valid opening for one compartment discloses no authority in another.

## 20 / Route to disclosure, Appendix H

At forwarding the route owner MUST enforce the current destination, allowed metadata, purpose, hop limits and funding. Re-check a stale advertisement after failover. A successful route cannot establish permission for the ultimate recipient to perform a service.

## 21 / Execution to settlement, Appendix K

The service owner MUST bind worker identity, lease generation, measurement and accepted output. Suppress stale workers after reassignment. Reconcile overlapping metering ranges before settling. Recover a lost acknowledgement without counting the same work twice.

# 294a | Chapter 22 / Commerce | Separate the booking from its effects
@ 287 289 290 291 294 349 549 728 735a 736a 743a

## CORE-101 application / COM-006 and Appendix O

At acceptance bind the exact listing, provider, time, scope, indivisibility, fee and remedy rules. The service owner MUST identify whether a guest's acceptance is itself binding or a request for later confirmation. Register each capacity, access, delegated service and money obligation before handing over its execution authority.

## When a stay is interrupted

A property operator may end a service without releasing a channel manager's allotment. A cancelled room may still carry an active credential. A voided card authorization may leave a delayed charge at another payment endpoint. Check each terminal fact at its owner. For a partial stay, require explicit severability and disjoint rights before replacing any released slice.

## What the guest should see

Offer read-only status for the original operation. Distinguish an explicit execution retry, withdrawal, reversal and replacement. Show what was delivered, what is still assigned, who can still charge, the amount held or spent, the next check and the person or service responsible for review.

A service marked closed on an application screen does not release an uncertain external effect. Apply Chapter 40 for the complete closure set and exclusive choice. If the operator cannot enforce a refusal through a delegated path, keep that path unresolved.

> A paid cancellation fee can coexist with a fully released stay. Conversely a zero balance due cannot prove that a booking has ended. The replacement decision needs both the remaining service need and current budget authority.

# 335a | Chapters 23 to 27 | Protect people and physical custody
@ 300 309 315 319 327 335 549 573 576 585 589 591

## CORE-101 applications / external and protected effects

## 23 / Work to pay, Appendix T

The service authority MUST preserve the accepted work unit, completion evidence, earned wage and any independent warranty. Resolve a disputed portion under its procedure. Do not hold unrelated earned amounts solely because an optional observation is unavailable.

## 24 / Care handoff, Appendix X

The care coordinator MUST identify current consent, provider authority, continuity duties and funded coverage before assigning a replacement. During a failed handoff retain the existing duty and route to the accepted continuity procedure. Separate safety escalation from financial disposition.

## 25 / Eligibility to support, Appendix Y

The programme authority MUST bind the beneficiary decision, review period, authorized representative and funding. A later reassessment changes future eligibility only as permitted. Reconcile any protected existing support under its own terms.

## 26 / Physical handover, Appendix O

The custody owner MUST check the current holder, expected recipient, item, quantity and handoff right before transfer. On competing scans or an interrupted handoff, retain both observations and establish actual custody before authorizing another release.

## 27 / Recovery and stewardship, Appendix U

The resource owner MUST account for unique material lots and prevent the same recovery credit from being assigned twice. Preserve remediation duties if a sensor is missing or a custodian disputes the destination. Check actual authorized disposition before recording a completed recovery.

# 391a | Chapters 28 to 32 | Keep authority current across a handoff
@ 344 349 353 359 367 370 385 388 391 395 522 523 529 582 608 610 612 614 616

## CORE-101 applications / clients and infrastructure

## 28 / Agent presentation, Appendix I

The client MUST separate a draft from approval and an observation from a terminal decision. An expired funded request or cached display cannot reallocate committed value. Show original identity, evidence age, outstanding scope and the next permitted action.

## 29 / Exit, Appendix W

Before cutover, the accepting client MUST inventory pending work, terms, liabilities and unresolved references. Preserve old evidence, fence writers and reconcile with current authorities. Incomplete migration permits inspection and repair only for the affected actions.

## 30 / Durable recovery, Appendices F and G

The executing owner MUST commit the local decision and any work to deliver before transmission. On recovery distinguish an unsent intent, possible delivery and a confirmed effect. Test interruption on both sides of each commit. Unknown work remains reserved.

## 31 / Overload and backlog

The service MUST retain authoritative decisions, outstanding obligations and reconciliation capacity when shedding optional work. Refuse dependent admissions when a queue loses the ability to meet the accepted durability or recovery bound. A backlog limit cannot convert pending work to failure.

## 32 / Partition and review, Appendices AH to AL

A returning writer MUST prove its current allocation and epoch before acting. Reconcile archived work, delegated rights, claims and appeals before merge. Retain contradictory records for the scoped adjudicator and withhold overlapping actions until an enforceable decision is available.

# 438a | Chapters 33 to 35 | Carry authority across a change of domain
@ 403 407 414 416 424 425 430 431 438 440 446 447 617 619 621 623 624 626 628 630 634

## CORE-101 applications / attestations, forks and workflows

## 33 / Attestation to local privilege, Appendices AM to AP

The relying owner MUST verify scope, current status, privacy constraints, uniqueness and any required funded cover. Consume an exclusive right with its admission decision. A valid attestation cannot create a new privilege outside the accepted policy. After contradictory use, suspend the affected admission and route the evidence to review.

## 34 / Branch allocation, Appendices AQ to AT

The allocator MUST bind the parent snapshot, branch, slice, remaining rights and writer epoch. Reconcile debits, prepared transfers and residual rights before admitting either branch's spend. A copied history is insufficient. A cross-branch royalty requires one authorized use and one economic event even when several relays deliver it.

## 34 / Physical continuity

If a machine, key or branch moves, identify the actual custodian and reconcile outstanding obligations with the receiving authority. Fence stale delegates at the effect. Preserve protected continuity claims and restrict only contested or overlapping rights while standing is uncertain.

## 35 / Workflow handoff, Appendix AV

The workflow owner MUST identify the responsible actor and accepted evidence at each transition from discovery through service, billing and repair. An observed public endpoint, advertised capability or local SDK test establishes only what that observation exercised. Bind deployment evidence to the running version before claiming integrated recovery.

# 475a | Chapters 36 to 38 | What assurance survives composition?
@ 454 465 466 473 474 475 484 490 492 558a 631 637 639 640 641 643 645

## CORE-101 applications / assurance and release

## 36 / Admission, Appendix AU

The verifier MUST preserve the accepted verification policy, exact bytes, purpose, issuer, version and trust context of each evidence item. Check current authority separately for a fresh action. A valid historical signature cannot supply present permission or establish finality at a different effect owner.

## 37 / Model to implementation, Appendices AW and AX

The reviewer MUST identify which abstract transitions correspond to durable writes, messages, observations and irreversible effects. Record the initial states, bounds, scheduler assumptions, excluded faults and counterexamples for missing guards. Explain how implementation tests exercise the same invariants. An unexplored schedule remains outside the demonstrated result.

## 38 / Version change, Appendices AY to BB

Before activation, the deployment owner MUST inventory affected capabilities, credentials, sessions, pending work and recovery dependencies. Retain the original verification context. Check the authorized cutover and active writer at each new effect. Rehearse interrupted migration and recovery under the accepted policy. Suppress new reliance if the dependency cannot meet it.

## Integrated evidence

Re-run the affected workflow when an adapter, policy, evidence rule, software version or failure boundary changes. An unchanged record shape cannot establish unchanged behavior. A passing model, local test, component qualification and observation of a deployed version each answer a different question.

> Apply the review gates on 553a and 558a to the exact claim. The optional profiles and earlier assurance decisions keep their own adoption and migration conditions.

# 505a | Chapter 39 / Funding | Preserve the claim through delay
@ 493 496 501 503 504 505 507 510 511 646 648 649 650 651 653 735a

## CORE-101 application / Appendices BC to BF

When indexed funding is adopted, the funding owner MUST maintain the accepted protected face, exact backing lots, remaining horizon, carry and any separately pledged restitution. Track private shares and public accrual under the accepted index and rounding rule. A release cannot manufacture principal or consume a lien that secures another duty.

## Before an uncertain effect can outlive cover

Identify who monitors the horizon during an outage. Test both scheduled monitoring and a late receipt with no intervening poll. Admit a continuation only with authorized additional cover and preserved ownership, prior losses and return destinations. Otherwise record COVERAGE_BREACH, retain the protected obligation and suspend dependent automatic release until authorized repair.

## On a terminal disposition

Reconcile the actual charge, surviving fee, released lots, restitution and independent exposure as separate events. Allocate under the applicable terminal index. Apply an eligible prior credit only once to its permitted fee. A refund cannot recreate a consumed credit. Late compensation cannot erase the original transaction or an intervening breach.

## Recovery test

Crash between a remote reversal and local accounting. Replay the receipt with reordered credit notices, then resume from a stale snapshot. Compare protected claims, exclusive lien usage, principal allocation, conserved residual, fee credit and pending remedy against the uninterrupted execution. Check the breach path again after restart.

> The fixed-unit calculation on 743a isolates authority and refund policy. It does not exercise indexed cover, backing ownership or financial continuation.
