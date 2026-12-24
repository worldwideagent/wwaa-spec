---

# Chapter 40 — Commerce closure and replacement

[← Reference register](references.md#page-669) · [Contents](README.md#contents)

<a id="page-723"></a>

## 40 / When can a guest book again?

<sub>[PDF page 723](../wwaa-master-specification-v5.6.3.pdf#page=821) · section key `close_start`</sub>

**Proposed v5.6.1 application** · [734a / Close the actual paths to execution](#page-734a)

A guest signs for one stay and the reply disappears. The first host sees no record. Before trying another host, the guest needs a reason to believe the first request cannot still succeed.

> **THE DECISION**
>
> Keep the purchase open until each responsible authority has closed its part. A signed empty lookup records a moment in time. A cancellation receipt records a decision the issuer must continue to enforce.

This edition adds a portable receipt held by the guest, separate financial reconciliation and a check that admits only one replacement for the same need. The mechanism works over HTTPS when every owner can enforce its decision. A missing owner can still delay release.

| Section | Page |
| --- | --- |
| [Where a truthful lookup fails](#page-724) | [724](#page-724) |
| [Audit of the public account and earlier rules](#page-725) | [725](#page-725) |
| [v5.3, v5.5 and v5.6 page crosswalk](#page-726) | [726](#page-726) |
| [Reproduced SDK decisions](#page-727) | [727](#page-727) |
| [CORE-95–100 and DEC-215–226](#page-728) | [728](#page-728) |
| [Owner roles, authority and receipt rules](#page-731) | [731](#page-731) |
| [Cancellation before first arrival](#page-733) | [733](#page-733) |
| [Payment, funding and the successor decision](#page-735) | [735](#page-735) |
| [Receipt fields and structural fixture](#page-739) | [739](#page-739) |
| [Worked example with cancellations and fees](#page-743) | [743](#page-743) |
| [Sixteen acceptance tests](#page-744) | [744](#page-744) |
| [Finite model, release gates and sources](#page-746) | [746](#page-746) |

v5.6 Engineering Draft 0.1  /  20 December 2026. The existing page sequence through p. [722](references.md#page-722) is preserved. Chapters 22 and 40 must be read together. References \[[374](#ref-374)–[381](#ref-381)\] document the review and its limits.

<a id="page-724"></a>

## An empty lookup can be accurate

<sub>[PDF page 724](../wwaa-master-specification-v5.6.3.pdf#page=822) · section key `close_trace`</sub>

Suppose the quote remains acceptable until 10:05. All clocks below agree. No party has to misrepresent a fact for two stays to be created.

| Time | Events under an unsafe replacement rule |
| --- | --- |
| 10:00 | The guest reserves eight units and signs purchase A. A network queue delays the request. The client loses the reply channel. |
| 10:01 | The host signs a lookup reporting no matching order. The payment service sees no hold. Neither owner has changed its future acceptance rule. |
| 10:02 | If the guest treats these observations as cancellation, a second host can accept purchase B. The error is possible even when the guest can afford both. |
| 10:03 | The original A reaches the first host. The request still carries valid authority. The first host can now accept A and submit its payment request. |
| 10:05 | The acceptance window closes. Both orders were accepted in time. Expiration cannot determine which replies the guest received. |

### A second failure needs no delayed request

A host can commit at 10:04:59 and lose the response. At 10:05:01 strict quote expiry blocks first acceptance, yet the booking still exists. Ask the authoritative journal about earlier decisions. A short acceptance window reduces delay risk without settling that question.

> **WHAT CHANGES THE OUTCOME**
>
> At 10:01 the host could instead authorize and commit a refusal for A under its original key. Every later worker must obey that decision. Obtain matching evidence for the inventory and payment paths before treating the purchase as closed.

<a id="page-725"></a>

## What the public draft establishes

<sub>[PDF page 725](../wwaa-master-specification-v5.6.3.pdf#page=823) · section key `close_audit`</sub>

The v5.3 recovery rules carry through v5.5. Both leave the format and enforcement of a general commerce cancellation receipt unspecified. \[[374](#ref-374)–[377](#ref-377)\]

| Claim | Audit conclusion |
| --- | --- |
| Lost acknowledgement | Supported. Keep the original operation and any unresolved exposure. Track order, inventory and payment separately. A lost reply can follow either a commit or non-arrival. |
| Retry the same stay | Conditional. Query first. A repeat execution can create the first booking. Retry only when still wanted, authorized and protected by the owner’s actual idempotency window. |
| Signed absence and no visible lock | Insufficient. Two observations can both precede a delayed instruction. A signed rejection warrants only the effect and future refusal the issuer is authorized and able to enforce. |
| Quote or hold expiry | Separate clocks. Expiring unused authority can stop future admission. The guest still needs evidence about earlier acceptance, other instructions and surviving claims. |
| Dispute and bond | Useful evidence. Preserve signed bytes and issuer role. Recovery depends on the accepted terms, covered harm, available collateral and decision process. No automatic award follows. |
| Burn a nonce in the next block | Conditional design option. Show final ordering against the original acceptance and require every relevant writer to honor it. An unrelated rail or earlier booking remains independent. |

The worldwideagent.ai v5.3 helper’s Dropped ACK result retained the original budget exposure through client changes and directed the user to the provider. Its local lookup linked pp. 263, 370 and 555–556. The statement is consistent with the draft. It supplies no closure record. \[[374](#ref-374)\]

The motivating problem was a guest’s request for proof that a missing booking could never execute. OpenStay is an illustration \[[378](#ref-378)\]. No running booking or payment system was qualified in this review.

<a id="page-726"></a>

## Reading the earlier requirements

<sub>[PDF page 726](../wwaa-master-specification-v5.6.3.pdf#page=824) · section key `close_crosswalk`</sub>

Use the left column to check claims made against the public v5.3 edition. The middle column locates the corresponding material in v5.5 and this edition.

| v5.3 pp. | v5.5 / 5.6 | Stable rule and role in this revision |
| --- | --- | --- |
| 38, 47–48 | 42, 51–52 | CORE-09, DEC-09 and independent owner states. A local clock cannot decide whether a remote operation committed. |
| 116, 218 | 131, 233 | SCA-007 and quote_control. Prior issuance, final unused rights and compensation have different consequences. |
| 123–124 | 138–139 | VOUCH preserves rail-specific finality and uncertain payment exposure. |
| 176–179 | 191–194 | BDR-010–012 bind original identity and proven unused reservations. BDR-011 is on pp. [177](11-utilization-and-systemic-economics.md#page-177) and 192 respectively. |
| 272–276 | 287–291 | COM-004–009 govern authority, checkout, lifecycle and adapters. COM-006 is on pp. [274](21-cooperative-compute.md#page-274) and 289. |
| 279–280, 498 | 294–295, 551 | Hospitality, mobility and Appendix O.3. A native command journal already records rejection. Add close before first arrival. |
| 344, 350 | 359, 365 | Failure recovery and Lean Core. A common ledger is optional. |
| 367, 370 | 382, 385 | CLI-007/008 and CLI-017–020. Preserve the full budget and active records through migration. |
| 410, 570 | 425, 625 | ClaimAndSpend and FRK-T09 provide the precedent for authenticated non-use, fenced cancellation or return. |
| 415, 572 | 430, 627 | IBC-011/012 separate delivery acknowledgement from application and monetary outcomes. |
| 467, 474 | 520, 527 | Provider key retention and the limits of a local worker fence. |
| 431, 580 | 446, 635 | FLW-011 and FLW-T04 explicitly test the lost booking reply. |
| Later profile | 504–507 | HLD-013–026 extend recovery to funded claims and uncovered horizons. |

For the booking example, v5.3 pp. 279, 344, 498 and 580 are more direct than pp. 343 and 587. The latter concern a knowledge-service example and glossary material.

<a id="page-727"></a>

## Reproducing the broker decision

<sub>[PDF page 727](../wwaa-master-specification-v5.6.3.pdf#page=825) · section key `close_broker`</sub>

**Proposed v5.6.1 application** · [747a / What a recovery demonstration establishes](#page-747a)

Each run started with a fresh budget of 10. Reserving 8, losing the acknowledgement and repeating the same reserve left 2 available. The table shows the next local decision. \[[376](#ref-376), [379](#ref-379)\]

| Provider outcome | Signature supplied | Verifier calls | Local state | Available |
| --- | --- | --- | --- | --- |
| not_found | No | 0 | unknown | 2 |
| not_found | Yes | 0 | unknown | 2 |
| expired | Yes | 0 | unknown | 2 |
| cancelled | Yes | 0 | unknown | 2 |
| rejected | No | 0 | unknown | 2 |
| rejected | Yes | 1 | released | 10 |
| confirmed | Yes | 1 | captured | 2 |

The pinned Broker.reconcile implementation recognizes two outcomes. For rejected and confirmed, it checks the operation ID, intent CID and provider against the reservation and relies on a caller-supplied verifier returning True. Signed replies with any one of the three bindings changed stayed unknown in three additional runs.

The other outcome names bypass the callback entirely. The result for a signed cancelled message therefore describes an unrecognized status. It says nothing about whether a real provider completed a cancellation. A local captured status likewise carries no independent bank evidence.

> **COMPATIBILITY LIMIT**
>
> The tested broker tracks a local reservation in memory. A matching rejection can restore that reservation without demonstrating a durable remote barrier. A v5.6 adapter must enforce the owner evidence rules before making unresolved capacity or money available.

Commit 6b04d58e90952506ad4ea8fb17ae5ea7e23a5b5d. Python 3.12.16, RFC 8785 serialization and disposable test signatures. The repository’s separate test also reserves two other units. Its remaining balance therefore differs from these isolated runs.

<a id="page-728"></a>

## The closure contract

<sub>[PDF page 728](../wwaa-master-specification-v5.6.3.pdf#page=826) · section key `close_core`</sub>

**Proposed v5.6.1 application** · [42a / Four decisions on interacting effects](00-shared-contracts.md#page-42a) · [294a / Separate the booking from its effects](22-commerce-and-merchant-evidence.md#page-294a) · [734a / Close the actual paths to execution](#page-734a)

These shared requirements govern automatic substitution of an uncertain external effect. They extend CORE-09 and COM-006. The optional wire profile begins on p. [731](#page-731).

| Scope | Required behavior |
| --- | --- |
| CORE-95 / Original authority | The broker MUST journal one authorized operation and reserve the full exposure before usable signed instructions leave its control. A change in provider, terms or scope requires an independently authorized action. |
| CORE-96 / Observation | An observation, timeout, quote expiry, lost response or client change MUST NOT release an uncertain effect. The client MUST distinguish read-only status from a request that could execute. |
| CORE-97 / Owner closure | An issuer asserting unused closure MUST establish prior non-execution and prevent future execution for that scope. If an effect occurred, preserve its history and any separate remedy. |
| CORE-98 / Completeness | The broker MUST account for every required service, capacity, delegation and payment authority. One issuer can cover multiple effects only within powers it actually holds. |
| CORE-99 / Accounting | Each owner MUST apply its own release, compensation or charge once. A global replacement decision MUST retain every unresolved amount, fee, funding duty and dispute. |
| CORE-100 / One successor | For an exclusive purchase, a broker MUST admit at most one successor per generation and slice. Replacement requires closed prior exposure, remaining need, valid authority and adequate funds. |

> **ADOPTION**
>
> All implementations claiming automatic safe replacement must satisfy these six rules. WWAP-COMMERCE-CLOSE/1.0 defines the interoperable evidence profile. A legacy integration may offer lookup and assisted recovery without claiming automatic replacement.

In this chapter a fence is a durable owner decision that prevents a later execution of the same authorization. It applies at the point where the effect can still be stopped.

<a id="page-729"></a>

## Reconciliation / intent and execution

<sub>[PDF page 729](../wwaa-master-specification-v5.6.3.pdf#page=827) · section key `close_decisions_a`</sub>

**Proposed v5.6.1 application** · [42a / Four decisions on interacting effects](00-shared-contracts.md#page-42a) · [734a / Close the actual paths to execution](#page-734a)

DEC-215–220 record the choices that affect providers, adapters and the guest’s signer.

| Scope | Required behavior |
| --- | --- |
| DEC-215 / Signer-side evidence | The guest holds the receipt. The responsible owner signs it. A user’s signed request to cancel expresses intent and cannot establish a remote outcome. |
| DEC-216 / An unseen order | Accept an authorized close on the original command key even before any booking ID exists. Persist a refusal under that key before returning a terminal receipt. |
| DEC-217 / Lost checkout | Keep the original operation. Query when uncertain. Stop mutating retries before starting closure. After an idempotency guarantee lapses, use owner evidence or assisted reconciliation. |
| DEC-218 / Expiry | Represent final non-use after expiry only when the issuer has checked prior execution and closed future acceptance. A clock reading, client TTL and a bare expired string are inadequate. |
| DEC-219 / Two commands race | The owner serializes closure with actual execution. If execution wins, report what occurred. A later cancellation is a new, linked effect governed by the original contract. |
| DEC-220 / The last writer | Require binding at every independent writer, including queues and delegated allotments. A shared ledger can order a covered command only under finality rules all relevant owners enforce. |

The same command may reach a property-management system directly, through a marketplace or from a retry queue. A single order number is useful only if all those paths converge on the same execution authority or supply independent evidence.

Precedents include Appendix O.3, ClaimAndSpend and IBC-011/012. No entity acquires authority over another owner’s journal.

<a id="page-730"></a>

## Reconciliation / release and rebooking

<sub>[PDF page 730](../wwaa-master-specification-v5.6.3.pdf#page=828) · section key `close_decisions_b`</sub>

**Proposed v5.6.1 application** · [42a / Four decisions on interacting effects](00-shared-contracts.md#page-42a) · [734a / Close the actual paths to execution](#page-734a)

DEC-221–226 separate financial exposure, service need and authority to buy again.

| Scope | Required behavior |
| --- | --- |
| DEC-221 / Owner coverage | Pin the initial owner plan and enumerate every admitted child operation. A final parent record must close creation of further children. Missing mappings, unknown paths and incomplete inventories block automation. |
| DEC-222 / Payment evidence | Require the actual rail disposition for each instruction. Record non-use, final void, charge, refund and surviving liability separately. A host report cannot clear a separate authorization. |
| DEC-223 / One remaining need | Serialize replacement on a private purchase choice. A larger budget or a zero-price order can still admit a duplicate stay. Claim the next generation once under current authority. |
| DEC-224 / Carry and remedies | Keep Chapter 39 funding rules in force. Unresolved exposure outliving a funded window causes recovery or a recorded coverage breach. Keep the accrued rights and evidence. |
| DEC-225 / Portability | Export the authorized records needed to resume the same operation. Require one active writer or disjoint allocations. A copied client database cannot safely coordinate successors by itself. |
| DEC-226 / Limits of finality | An unreachable or contradictory owner can prevent safe automated progress. Escalate under the accepted contract and show remaining exposure. Keep any consciously overlapping purchase separate. |

> **COMPATIBILITY**
>
> This is a prospective profile. It cannot turn an earlier signed lookup, a legacy cancellation label or a prior authorization into stronger evidence. Existing rights continue under their accepted terms.

<a id="page-731"></a>

## WWAP-COMMERCE-CLOSE/1.0

<sub>[PDF page 731](../wwaa-master-specification-v5.6.3.pdf#page=829) · section key `close_profile`</sub>

**Proposed v5.6.1 application** · [734a / Close the actual paths to execution](#page-734a)

One purchase can create several independent effects. The signer keeps a bundle of decisions from the parties who can still make those effects happen.

<a id="figure-38"></a>

**[View figure in the PDF](../wwaa-master-specification-v5.6.3.pdf#page=829)** · Figure 38. Closure of one hospitality purchase. The three roles can reside in the same service or in independent systems. Include any additional delegated owners.

**Text in the figure**

- Guest signs for one stay
- The broker records operation A and reserves its full cost before dispatch.
- Order authority
- A cannot create a stay. Any accepted booking has a final disposition.
- Inventory authority
- Each night is free or finally accounted for. Old workers cannot reclaim it.
- Payment authority
- Original instructions are closed. All amounts have final recorded treatment.
- Guest broker verifies all owner records and claims one successor
- If every required effect is closed, check current authority and budget. Otherwise keep A visible and identify the missing owner.
- Each authority signs only the effects it controls. A single operator may cover several roles.

| Scope | Required behavior |
| --- | --- |
| CLS-001 / Capabilities | Before signing, the broker MUST pin supported versions, cancellation powers, issuer roles, retention, finality rules and any uncovered paths. An unsupported path disables automatic replacement. |
| CLS-002 / Coverage | Bind the required owner roles and operations for each slice to the original authorization. The broker MUST obtain evidence for the entire set, including every delegated effect. |
| CLS-003 / Separation | A status query MUST be read-only with respect to the purchase. A cancellation request MUST be separately authorized and addressed to the original operation. The buyer retains each issuer’s signed result. |

A slice is the smallest contractual unit that can be closed independently. Treat an indivisible bundle as a single slice.

<a id="page-732"></a>

## Before signing and after a lost reply

<sub>[PDF page 732](../wwaa-master-specification-v5.6.3.pdf#page=830) · section key `close_intent`</sub>

**Proposed v5.6.1 application** · [734a / Close the actual paths to execution](#page-734a)

A quote may be an offer, a request for confirmation or a binding commitment on acceptance. Pin the actual contract rule before letting signed bytes leave the client.

| Scope | Required behavior |
| --- | --- |
| CLS-004 / Pre-dispatch | The broker MUST reserve local exposure and a private choice for every exclusive slice in one local transaction. Obtain required remote reservation acknowledgements under BDR-009 before dispatch. Persist the original identities, bytes or recoverable canonical inputs, intent digest, mandate version, owner plan and dispatch state before external use. |
| CLS-005 / Unknown outcome | If any authorized instruction could have escaped, retain UNKNOWN until reconciled. For an existing signed action found outside the journal, record the exposure, block overlapping automation and obtain the original owner mappings before resuming. |
| CLS-006 / Execution retry | Retry only the same canonical action, principal scope, provider, key and digest, under current authority and a still-effective remote guarantee. On withdrawal, durably suppress new execution dispatches and mark already leased or sent work outstanding. |

### Three distinct commands

| Scope | Required behavior |
| --- | --- |
| STATUS | Read the authoritative result. An empty reply or an unavailable replica changes no permission to execute and frees no reservation. |
| EXECUTE | May act for the first time. A stable idempotency key prevents a second effect only for the namespace, operation and retention period the provider actually enforces. |
| CLOSE | Use a distinct request ID and digest. Bind the original command and the intended slice. Permit only authorized non-use closure or the separately authorized remedy under pinned terms. |

A broker that can prove no usable instruction ever left its exclusive custody may abort an unsent draft locally. A signed request whose delivery is uncertain does not meet that condition.

<a id="page-733"></a>

## Close before the first arrival

<sub>[PDF page 733](../wwaa-master-specification-v5.6.3.pdf#page=831) · section key `close_owner`</sub>

**Proposed v5.6.1 application** · [734a / Close the actual paths to execution](#page-734a)

The seller needs an index it can consult even when there is no booking number. Use the same key for the original execution and the decision that bars it.

| Scope | Required behavior |
| --- | --- |
| CLS-007 / One command slot | Define the owner slot by immutable issuer namespace, tenant and principal scope, operation family and original owner operation ID. Check the request digest as a bound value. A changed digest MUST conflict in the same slot. Resolve aliases to it. |
| CLS-008 / Durable refusal | A valid close request MAY arrive first. Verify the caller’s power and original binding. Serialize with execution on the owner slot. If unused, atomically commit a refusal, its version, covered slices, closed child list and receipt outbox before signing a terminal answer. |
| CLS-009 / Commit wins | If execution already won, return the recorded effect and its actual state. For a live remote handoff, keep PENDING. Any cancellation, refund or fee is a distinct authorized operation. Preserve its link to the earlier effect. |

**OWNER-LOCAL DECISION   /   NON-EXECUTABLE SKETCH**

```
owner transaction on scoped original slot:
    authenticate caller and bind target, terms, slice, request digest
    lock or insert original slot under the unique owner key
    verify original execution digest, reject any mismatch
    deduplicate CLOSE independently by close request ID and digest
    freeze new local execution and further delegation for this scope
    if external outcome is uncertain: retain pending evidence
    elif an effect exists: return its recorded history and open duties
    else: persist refusal, fence version and closed delegation set
    journal outcome and queue any receipt in the same transaction
after commit: sign the committed record, deliver or allow retrieval
```

Keep the original EXECUTE digest in the slot even when CLOSE arrives first. Deduplicate each command separately. If a worker crashes after commit, a duplicate close retrieves the same decision. A pending acknowledgement points to a current status query. No receipt can imply success from an uncommitted write.

| Race outcome | Permitted transition |
| --- | --- |
| Close wins | ABSENT or unexecuted preparation becomes FENCED_UNUSED only with no earlier effect and a durable refusal. An identical late EXECUTE returns that refusal. |
| Execution wins | A committed effect retains its identity. An uncertain handoff remains PENDING. Only verified completion of its remedy can justify EFFECT_REVERSED. |

In Appendix O.3, extend claim_command and finish_rejected with this transition. Reject unauthenticated attempts to preempt another principal’s command.

<a id="page-734"></a>

## Every execution path must agree

<sub>[PDF page 734](../wwaa-master-specification-v5.6.3.pdf#page=832) · section key `close_writers`</sub>

**Proposed v5.6.1 application** · [734a / Close the actual paths to execution](#page-734a)

A local transaction cannot stop work already handed to a second system. Control the final admission of each effect or collect the downstream owner’s decision.

| Scope | Required behavior |
| --- | --- |
| CLS-010 / Final check | Every writer MUST check the owner’s current generation and terminal record at the same serialization point as its effect. Include scheduled retries, duplicate aliases, failover workers, offline delegates and restored queues. A preliminary read alone leaves a race. |
| CLS-011 / Child operations | Register child identity and role before handing off authority. Freeze new delegation before sealing the child list. Bind each child to the parent and slice. Recursively reconcile the union of declared, recorded and disclosed work. Reject missing mappings, cycles and contradictory inventories. |
| CLS-012 / Retention | The refusal MUST survive all permitted delayed delivery, key reuse, backups, partitions and restores. An owner may compact only behind a durable rule that rejects every older admission and preserves evidence for the applicable dispute and retention period. |

### When the readiness check fails

A provider may retain idempotency keys for only a day while a worker can retry for a week. After the provider’s guarantee expires, disable execute retries. An old command can still arrive from that worker. Quarantine it or prove that the provider will refuse it before clearing the purchase.

If an offline agent holds an independent right, require a final consumption record, authenticated return or enforceable revocation plus reconciliation of earlier use. A payment ceiling alone cannot resolve an exclusive room conflict.

> **RECOVERY AFTER RESTORE**
>
> Restore the decision log, accepted generation and unexpired worker leases before reopening writes. A replica that cannot establish the current barrier remains read-only for that scope.

---

<a id="page-734a"></a>

## Close the actual paths to execution

<sub>Proposed v5.6.1 · Chapter 40 / Decision boundaries · [Folio 734a](../wwaa-master-specification-v5.6.3.pdf#page=833) · section key `v561_734a`</sub>

### CORE-101 application / CLS-001 through CLS-012

Before signing, identify each independently effective order, capacity allocation, access right, payment instruction and delegation. Pin the principal scope, original operation, intent, provider, quote, accepted terms, slice, authority epochs, owner plan and retention horizon. The instruction owner MUST reserve exposure and journal possible dispatch before releasing usable bytes. Unknown prior activity calls for reconciliation by the original identity.

### Withdrawal and competing delivery

A read-only status query MUST NOT issue an execution retry. Authenticate a withdrawal separately. Stop new dispatches of the affected instruction. Account for work already sent, leased or in transit. A close may reach the owner before the original order. The owner serializes both on the same durable slot, including aliases. If delivery committed first, preserve that fact and require the agreed remedy.

### End delegation before declaring coverage

Each delegator MUST register a child and its execution scope before handing over power. Seal further creation at the same ordering boundary used to authorize new children. Bind the final list and include the union of planned, recorded, reported and discovered descendants. Resolve every independent alias, queue, offline allotment and upstream permission recursively. Require a verified exclusion for an inapplicable path.

A missing binding, unsealed parent, unaccounted child, unsupported adapter, unresolved cycle or continuing independent right blocks replacement of the affected slice. A parent can attest to a child's refusal only if it actually enforces that decision. A gateway cannot close a writer it cannot control.

> Terminal non-use must both establish no prior execution and prevent later execution. A truthful empty lookup can precede first delivery. Keep the original reservation through silence, timeout, quota expiry, retry exhaustion and client change.

Related folios · [42a](00-shared-contracts.md#page-42a) · [294a](22-commerce-and-merchant-evidence.md#page-294a) · [723](#page-723) · [728](#page-728) · [729](#page-729) · [730](#page-730) · [731](#page-731) · [732](#page-732) · [733](#page-733) · [734](#page-734) · [735a](#page-735a)

<a id="page-735"></a>

## Close the payment path separately

<sub>[PDF page 735](../wwaa-master-specification-v5.6.3.pdf#page=834) · section key `close_payment`</sub>

**Proposed v5.6.1 application** · [735a / Which payment instruction can still settle?](#page-735a)

The mandate tracks authorized exposure. A payment operator tracks money. The host tracks performance. A status from any one of these has a limited meaning.

| Scope | Required behavior |
| --- | --- |
| CLS-013 / Original instructions | Reconcile every authorization, hold, capture, adjustment and refund under its original provider ID and asset. Require authoritative evidence of final non-use, final reversal or known consumption with all residuals recorded. |
| CLS-014 / Financial exposure | A balance snapshot, a pending void or a refund request MUST NOT free unresolved funds. Preserve independently funded chargebacks and continuing duties. A final fee consumes budget according to the mandate. |
| CLS-015 / Funding | Apply Chapter 39 where adopted. Preserve private share decay, protected claims, seller liens and single-use fee credits. A close request grants no extension. Use pre-authorized cover or record COVERAGE_BREACH and retain the claim. |

| Observation | Evidence needed for the affected slice |
| --- | --- |
| No hold ID yet | Bind the preassigned payment instruction key. Require durable non-use at the relevant owner or complete evidence that invocation was impossible and can never start. |
| Authorization visible | Obtain a final void or definitive rail expiry that excludes earlier or later capture. Check pending downstream submissions. |
| Payment captured | Keep the charge. Link a final refund or an agreed charge. Only known, booked, independently covered and nonconflicting residuals can remain. Cover alone cannot resolve an uncertain capture. |
| No payment path | Require the original contract and owner plan to establish a free transaction with no charge capability. Missing evidence is insufficient. |

Apply this check to each asset independently. Never add nominal values of unrelated assets to decide whether resources are available.

---

<a id="page-735a"></a>

## Which payment instruction can still settle?

<sub>Proposed v5.6.1 · Chapter 40 / Payment · [Folio 735a](../wwaa-master-specification-v5.6.3.pdf#page=835) · section key `v561_735a`</sub>

<a id="dec-228-application"></a>

### DEC-228 / CLS-013 through CLS-015

The payment authority MUST serialize capture and void at the last downstream actor still able to create the charge. Bind authorization, hold, capture, clearing submission, refund and every effective alias to the original provider instruction, slice, asset, amount and accepted policy. Include delayed queues, retries, failover and batch submissions.

![One payment identity, two possible commit orders](https://github.com/worldwideagent/wwaa-spec/raw/883172921d555d7c9c12002237cd92ab3a8e4e06/docs/v5.6.1/figures/payment.svg)

**One payment identity, two possible commit orders**

- Void commits first → Fence all late captures → FENCED_UNUSED
- Capture commits first → Retain charge and fee → EFFECT_FINAL
- Reversal then commits → Link refund to capture → EFFECT_REVERSED
- Outcome unavailable → Keep original exposure → PENDING

### Persist before reporting

Check the current writer generation and slot under the effect's serialization boundary. The owner MUST durably commit its actual result, version, evidence references and replay rule before issuing terminal evidence. If a gateway has already forwarded a capture beyond its control, retain PENDING until the downstream outcome is enforceable. Preserve previously accepted partial effects independently.

### Distinct dispositions

PENDING keeps the affected exposure. FENCED_UNUSED proves both prior non-use and enforced future refusal. EFFECT_FINAL records actual consumption. A later EFFECT_REVERSED links the prior effect to confirmed compensation and states the residual. A final charge never becomes unused through relabelling.

> Acknowledged cancellation, a void request, an unposted refund and an expired local authorization each leave open the question of downstream settlement. Any separate chargeback or liability must retain its own cover and evidence.

Related folios · [42a](00-shared-contracts.md#page-42a) · [139](07-value-and-royalty-clearing.md#page-139) · [192](13-border-duties-and-recovery.md#page-192) · [291](22-commerce-and-merchant-evidence.md#page-291) · [505a](39-conserved-decay-and-protected-commitments.md#page-505a) · [735](#page-735) · [740](#page-740) · [743a](#page-743a) · [745a](#page-745a)

<a id="page-736"></a>

## Only one replacement may proceed

<sub>[PDF page 736](../wwaa-master-specification-v5.6.3.pdf#page=836) · section key `close_successor`</sub>

**Proposed v5.6.1 application** · [736a / Two agents want the same remaining stay](#page-736a)

Suppose two clients see proof that A is closed. One tries host B and the other host C. Both can be affordable and both can be valid in isolation.

| Scope | Required behavior |
| --- | --- |
| CLS-016 / Private choice | The principal’s coordinating authority MUST bind a private choice_id, slice and generation to the exclusive need before initial dispatch. All delegates spending that right share one writer or provably disjoint rights. Never infer exclusivity solely from dates or personal data. |
| CLS-017 / Release once | Reconcile each reservation once in its owner’s journal. Apply terminal amounts and prior adjustments in one local update keyed by reservation, slice and posting kind with unique effect references. A second receipt for the same event cannot create another credit. |
| CLS-018 / Successor | Before dispatch, atomically compare the expected choice generation and predecessor, verify closure and remaining need, evaluate current authority and cost, reserve the new amount, advance the generation and record one successor and its outbox. A losing contender reads the winner. |

**AUTOMATIC REPLACEMENT   /   APPLY PER INDEPENDENT SLICE**

```
eligible(slice) =
    owner_plan_sealed AND all_required_results_verified
    AND no_live_or_uncertain_old_service_or_capacity
    AND no_unresolved_old_financial_exposure
    AND remedies_final_and_accounted AND no_material_conflict
    AND remaining_need AND current_mandate_allows_new_terms
    AND available_budget_covers_new_all_in_cost
dispatch only after one committed successor claim
```

A successful original stay satisfies the need. A buyer who wants a different stay after cancellation needs a separate operation ID. An existing mandate can authorize it if the new recipient, price, terms, disclosure and timing all fall within scope.

Without a shared choice authority, two disconnected clients must defer this automatic action. There is no global inference about independently created purchases.

---

<a id="page-736a"></a>

## Two agents want the same remaining stay

<sub>Proposed v5.6.1 · Chapter 40 / Private choice · [Folio 736a](../wwaa-master-specification-v5.6.3.pdf#page=837) · section key `v561_736a`</sub>

<a id="dec-230-application"></a>

### DEC-230 / CLS-016 through CLS-018

The principal's choice authority owns one exclusive right for the accepted slice. Its writer MUST serialize every contender on that same right, including separate apps and autonomous agents. Use one current writer or provably disjoint allocations. A copied wallet, independent local mutexes or two cached permissions cannot make the same right disjoint.

![The candidates share the same predecessor right](https://github.com/worldwideagent/wwaa-spec/raw/883172921d555d7c9c12002237cd92ab3a8e4e06/docs/v5.6.1/figures/contenders.svg)

**The candidates share the same predecessor right**

- Agent B requests 7 → A / slice S / epoch g → Compare in one journal
- Agent C requests 7 → A / slice S / epoch g → Compare in one journal
- B wins this schedule → Advance once to g + 1 → Reserve B and queue B
- C still expects g → Observe winner B → No C dispatch

### At admission

Contenders present the same choice, slice, expected generation and predecessor. Each supplies its own proposed terms, provider, current need and all-in cost. The winning commit consumes one predecessor right. A loser observes the committed winner or remains pending on uncertainty. It MUST NOT silently retry against a later generation, mint a fresh choice or dispatch its own order.

An authorized additional purchase has separate intent and disclosed overlap. Treat it as such rather than automatic substitution. Dates, listing text and personal information cannot reliably infer or enforce exclusivity.

> A budget of 100 can fund both alternatives. Two free alternatives consume no funds. In both cases the governing constraint is the one remaining right. Economic conservation alone cannot enforce it.

Related folios · [51a](00-shared-contracts.md#page-51a) · [385](32-continuous-mesh-and-streets.md#page-385) · [391](32-continuous-mesh-and-streets.md#page-391) · [735a](#page-735a) · [736](#page-736) · [737](#page-737) · [742a](#page-742a) · [743a](#page-743a) · [745a](#page-745a)

<a id="page-737"></a>

## What travels with the signer

<sub>[PDF page 737](../wwaa-master-specification-v5.6.3.pdf#page=838) · section key `close_custody`</sub>

**Proposed v5.6.1 application** · [736a / Two agents want the same remaining stay](#page-736a) · [738a / A contradiction can arrive after replacement](#page-738a)

Changing a client should carry the unresolved purchase forward. It should also let the new client verify exactly what was closed.

| Scope | Required behavior |
| --- | --- |
| CLS-019 / Portable records | Export original authorized bytes, owner plan, authorized references and mappings, all status and terminal records, evidence needed for verification, posting IDs, choice state and any pending remedies. Encrypt the export for its intended holder. Keep private correlations local. |
| CLS-020 / Resume safely | A successor client MUST establish the current writer generation and authoritative reservation state. Reconcile incomplete imports before mutation. A missing bundle, broken reference or stale snapshot permits inspection and assisted recovery only. |
| CLS-021 / Conflicts | Keep authenticated contradictory evidence. Freeze affected automation, seek a current authoritative resolution, account for any newly discovered exposure and open scoped review. Never silently reinterpret a paid booking or erase a successor. |

### Interpret versions in the correct namespace

Order only records from the same slot, issuer, role, slice and recognized epoch lineage. Compare versions numerically. Ignore duplicate bytes for posting. Retain older compatible history. A later reversal explicitly references the earlier effect. A higher number alone cannot legitimize an execution after a final refusal.

Check signing authority at issuance, continuity of the issuing role, present status and the applicable incident policy. Protect guest identity, stay details and rail references under the existing disclosure rules. Keep unrelated itinerary and payment data out of a seller’s receipt.

> **KEY DISTINCTION**
>
> The guest signs a request to close. The host signs a decision within its authority. The guest keeps that decision and the corresponding evidence from each other owner.

<a id="page-738"></a>

## What to do when an owner is silent

<sub>[PDF page 738](../wwaa-master-specification-v5.6.3.pdf#page=839) · section key `close_fallback`</sub>

**Proposed v5.6.1 application** · [738a / A contradiction can arrive after replacement](#page-738a)

The safe result can remain pending. A protocol needs a recovery process for that outcome even when it cannot guarantee a completion time.

| Scope | Required behavior |
| --- | --- |
| CLS-022 / Escalation | Publish query terms, review contacts, recheck schedule, evidence retention and escalation thresholds. At the threshold mark the case overdue, retain the claim and switch to the authorized review channel. Absence of a reply supplies no closure. |
| CLS-023 / Remedies | An adjudicator can bind an owner only within accepted powers and enforceable controls. Record the order, amount, covered loss and actual implementation separately. An indemnity can compensate loss while the original booking still exists. |
| CLS-024 / Shared ordering | A ledger-based extension MUST bind the same operation and decision to all relevant writers. Establish the winning order, applicable finality and enforcement before relying on it. Check prior and downstream effects independently. HTTPS deployments can use durable owner journals. |

| Situation | Client action |
| --- | --- |
| Owner temporarily unavailable | Offer read-only lookup with backoff. Show the unresolved amount, affected stay and next review. Preserve the original operation. |
| No enforceable refusal capability | Permit assisted cancellation. Disable an automatic guarantee. A seller’s signed statement remains useful evidence within its actual scope. |
| Guest accepts overlap | Where terms permit it, require separate, explicit authority and independent funding for both possible outcomes. Show both exposures. This is a new purchase outside automatic safe replacement. |

A bond can fund an award under the pledged scope, limits and dispute rules. A signed contradiction can support the case. Neither creates an automatic right to that bond.

---

<a id="page-738a"></a>

## A contradiction can arrive after replacement

<sub>Proposed v5.6.1 · Chapter 40 / Recovery · [Folio 738a](../wwaa-master-specification-v5.6.3.pdf#page=840) · section key `v561_738a`</sub>

### DEC-229 and DEC-230 / CLS-019 through CLS-024

Authenticate the evidence and establish that the reports genuinely concern the same scope. A versioned transition from capture to its linked compensation can be consistent. A reported capture after an enforced refusal on the same covered slot requires investigation.

![Response depends on what can still be prevented](https://github.com/worldwideagent/wwaa-spec/raw/883172921d555d7c9c12002237cd92ab3a8e4e06/docs/v5.6.1/figures/conflict.svg)

**Response depends on what can still be prevented**

- Before admission → Freeze the affected right → Preserve A and review
- B queued locally → Fence unsent work → Recheck A and B
- B may have escaped → Retain both exposures → Reconcile both writers
- Later generation → Follow the affected line → Review live descendants

### At the first accepted contradiction

The relying authority MUST retain both records and their receipt order, identify the implicated choice, predecessor, descendants, resource rights and exposure, and durably suspend affected automatic transitions. Block a queued successor before dispatch. If it may already have escaped, preserve its own exposure and query every affected owner. Do not erase or silently reverse the successor.

Reopen review even if the original claim was closed several generations earlier. Account for newly discovered risk independently of whether the budget now suffices. Keep unaffected operations and independent protected claims available. Unauthenticated data may require investigation but cannot itself assert a terminal disposition.

### Resume under authority

Show the contradictory facts, outstanding amount, affected service, last reliable state, named reviewer, permitted action and next check. Retain escalation through outage and restart. Resume only after the controlling authority resolves the conflict, repairs any exposure and supplies current authority for the next action. An adjudicator's power is limited to the agreed scope.

Related folios · [385](32-continuous-mesh-and-streets.md#page-385) · [386](32-continuous-mesh-and-streets.md#page-386) · [737](#page-737) · [738](#page-738) · [739](#page-739) · [740](#page-740) · [742a](#page-742a) · [745b](#page-745b)

<a id="page-739"></a>

## The owner receipt

<sub>[PDF page 739](../wwaa-master-specification-v5.6.3.pdf#page=841) · section key `close_records`</sub>

**Proposed v5.6.1 application** · [738a / A contradiction can arrive after replacement](#page-738a) · [740a / Decide from enforceable history](#page-740a)

Each receipt describes one original owner operation, one role and one independently decidable slice. The signer assembles a verified set of these records.

| Scope | Required behavior |
| --- | --- |
| CLS-025 / Binding | A receipt MUST bind the fields below to the authorized original bytes and the declared owner set. Do not require an invented booking or authorization number to fence a request before its first arrival. |
| CLS-026 / Verification | Validate the negotiated version, canonical encoding, issuer role and signature over every member except signature with the agreed domain separation. Recompute original bindings from retained evidence. A string or structurally valid document does not prove these checks. |
| CLS-027 / Closure set | A complete bundle MUST contain final evidence or a justified exclusion for every required role and child, plus proof that no further child can be initiated. Count each scope once. Never accept the client’s chosen subset as the coverage definition. |

| Fields | Meaning |
| --- | --- |
| schema, issuer_id, provider_id, principal_scope, role | Pin WWAP-COMMERCE-CLOSE/1.0, issuing authority, merchant, authorized principal scope and ORDER, INVENTORY, PAYMENT or OTHER. |
| original_operation_id, owner_operation_id, slice_id | Root operation and stable local command key, assigned before usable delegation. Map aliases and dispute references to this scope. |
| action_intent_digest, quote_digest, term_cid, owner_set_digest | Bind exact intent, accepted offer, terms and initial owner plan. SDK intent_cid needs a verified mapping to the signed bytes. |
| disposition, reason, owner_epoch, fence_version, effective_at | Use the closed vocabulary on p. [740](#page-740). Encode epoch and version as canonical unsigned decimal strings. Time is for audit. |
| effect_refs, evidence_digests, child_refs, signature | Provide retrievable authorized evidence and child links. Bind any close_request_id, reservation_id and payment_operation_id that apply. |

The private choice identifier never travels in this receipt. Bind branch, tenant, accepted suite and policy through the original authenticated context.

<a id="page-740"></a>

## Read the disposition before the reason

<sub>[PDF page 740](../wwaa-master-specification-v5.6.3.pdf#page=842) · section key `close_effects`</sub>

**Proposed v5.6.1 application** · [735a / Which payment instruction can still settle?](#page-735a) · [738a / A contradiction can arrive after replacement](#page-738a) · [740a / Decide from enforceable history](#page-740a)

Only the issuer’s established effect and the controls behind it determine what the broker may do. A string such as rejected or cancelled is insufficient on its own.

| Disposition | Interpretation for the covered operation |
| --- | --- |
| PENDING | An observation or unresolved handoff. May include an empty lookup, accepted request for review or an unconfirmed void. Retain all unproved exposure. |
| FENCED_UNUSED | The issuer established that the scoped effect did not occur and durably barred it. Explicit reasons can include rejection, closure before use or expiry after authoritative review. Require evidence and a positive fence version. |
| EFFECT_REVERSED | The original effect occurred. The issuer proves the applicable remedy is final and the original authorization cannot execute again. Keep the original and remedy records. Fees or other duties can survive. |
| EFFECT_FINAL | A known effect has a recorded result under that owner’s rules. A confirmed stay bars replacement. A fixed closing fee may be a final debit. The issuer cannot decide a separate owner’s state. |

| Scope | Required behavior |
| --- | --- |
| CLS-028 / No ambiguity | Interpret status by role and disposition. An unfamiliar reason, unsupported effect or missing condition MUST block automatic use. A final record is immutable history. A remedy appends a linked decision. |
| CLS-029 / Response integrity | Keep the exact signed record and verify correspondence to its journal decision. Suppress duplicate credits. An inconsistent record for the same slot and version enters review. |
| CLS-030 / Meaning of proof | Implementations MUST disclose assumptions about writer control, finality and recovery. A verified signature attributes a statement. The issuer’s enforcement and the evidence available to the verifier determine reliance. |

A terminal payment report can still describe a real charge. Require both evidence completeness and semantic eligibility before releasing a choice.

---

<a id="page-740a"></a>

## Decide from enforceable history

<sub>Proposed v5.6.1 · Chapter 40 / Verification · [Folio 740a](../wwaa-master-specification-v5.6.3.pdf#page=843) · section key `v561_740a`</sub>

<a id="dec-229-application"></a>

### DEC-229 / CLS-025 through CLS-030

The relying broker MUST verify the negotiated evidence version, original signed bytes, role and issuer, accepted trust policy, authority epoch, principal, provider, owner and original operation keys, effect references, slice, intent, quote, terms and initial owner set. Resolve evidence and decision references under authorized access. Validate signature and semantic correspondence to the actual decision. Reject a structurally valid record for a different effect.

### Reconstruct before release

Order the history using its authenticated versions and linkage. Deduplicate repeated evidence for the same fact. Preserve a late, older record for history without letting it overwrite current disposition. Resolve gaps and contradictions before reliance. Use the sealed delegation rule on 734a. Check that every relied-on fence will continue through admission and execution, including all permitted restores.

### Test the end-to-end predicate

Independently determine whether the original service is still due or already met, capacity and access are released, payment exposure is settled or retained, remedies are complete as required, and every continuing duty has enforceable cover. Require a remaining authorized need. A terminal fee may survive. An outstanding right or uncertain charge that can invalidate the substitution blocks it.

The broker MUST record which evidence set and versions supported the decision. A proof of local release cannot supply another issuer's facts. Where full verification requires a live claim, obtain an enforceable owner reservation or withhold that action.

> WWAP-COMMERCE-CLOSE/1.0 remains the published receipt profile. This proposal adds a relying-party review and joint case. A receipt schema checks structure. The agreed evidence packages and verified authority supply the meaning.

Related folios · [38a](00-shared-contracts.md#page-38a) · [734a](#page-734a) · [735a](#page-735a) · [739](#page-739) · [740](#page-740) · [741](#page-741) · [742](#page-742) · [742a](#page-742a)

<a id="page-741"></a>

## Example / no booking number exists

<sub>[PDF page 741](../wwaa-master-specification-v5.6.3.pdf#page=844) · section key `close_example`</sub>

**Proposed v5.6.1 application** · [740a / Decide from enforceable history](#page-740a)

The order authority has committed a refusal before accepting the purchase. This synthetic example contains no customer data and carries no usable signature.

**STRUCTURAL FIXTURE   /   ORDER OWNER ONLY**

```
{
  "schema": "WWAP-COMMERCE-CLOSE/1.0",
  "issuer_id": "example-1-owner-1",
  "provider_id": "example-1-host-1",
  "principal_scope": "example-1-tenant-9/buyer-3",
  "role": "ORDER",
  "original_operation_id": "example-1-order-op-1",
  "owner_operation_id": "example-1-owner-op-1",
  "action_intent_digest": "example-1-intent-1",
  "quote_digest": "example-1-quote-1",
  "term_cid": "example-1-terms-1",
  "owner_set_digest": "example-1-manifest-1",
  "slice_id": "example-1-line-1",
  "disposition": "FENCED_UNUSED",
  "reason": "REJECTED_BEFORE_ACCEPTANCE",
  "owner_epoch": "0",
  "fence_version": "1",
  "effective_at": "2026-12-20T18:05:03Z",
  "effect_refs": [],
  "evidence_digests": [
    "example-1-commit-1"
  ],
  "child_refs": [],
  "signature": "SYNTHETIC-PLACEHOLDER-NO-SIGNATURE"
}
```

Every terminal record requires evidence and a positive fence version. This order has no effect reference. A reversal or final effect requires an explicit reference. A close request identifier is optional when the owner rejects autonomously. Use a unique authenticated close command for a guest-initiated request.

The public schema rejects unknown members, duplicate references, empty identity fields and noncanonical versions. The test reader also rejects duplicate JSON members and checks calendar dates. Opaque fixture IDs stand in for real profile-bound commitments. \[[380](#ref-380)\]

> **WHAT THE GUEST STILL NEEDS**
>
> The order receipt alone cannot release an independent room allocation or payment. Verify every role, even if this issuer reports no children. A receipt template with a placeholder signature must fail live admission.

<a id="page-742"></a>

## From receipts to a new authorization

<sub>[PDF page 742](../wwaa-master-specification-v5.6.3.pdf#page=845) · section key `close_algorithm`</sub>

**Proposed v5.6.1 application** · [740a / Decide from enforceable history](#page-740a) · [742a / Admit once, then deliver the same intent](#page-742a)

The local decision is a repeatable computation over a fixed body of evidence and the latest authorized state. It cannot make independent services commit atomically.

**RECONCILIATION AND REPLACEMENT   /   ILLUSTRATIVE CONTROL FLOW**

```
reconcile(original, slice):
    read sealed original bytes, terms, owner plan and known operations
    validate issuer powers, record signatures, slot and digest bindings
    expand required operations through all verified and observed children
    if a path is unknown or inconsistent: preserve exposure and review
    verify no additional child can arise from covered authority
    classify service, capacity, rights, money and remedies separately
    record verified postings at each owner under unique posting keys
    return evidence digest, outcomes, remaining need and unresolved duties

replace(choice, expected_generation, successor):
    lock choice and relevant local budget in a serializable transaction
    require current writer, generation and predecessor match
    revalidate evidence snapshot, all required terminal states and scope
    require no remaining old uncertainty or conflicting live commitment
    require service still needed and authorized successor under current terms
    apply any outstanding local adjustments once, by original posting
    require budget for new all-in cost after adjustments
    reserve successor, advance choice and persist its one dispatch intent
    commit before sending, then reconcile successor using its own key
```

### Avoid two accounting errors

If an issuer already released a local authorization, applying the bundle must not credit it again. If the service ended with an agreed fee, keep the fee charged even when the stay can be replaced. Reuse the accounting owner’s posting identity across every retry.

Final decisions used for substitution must remain enforceable while the new purchase is admitted. A freshness deadline or a reusable remote permission may require a live owner claim. Without a stable barrier, defer automatic dispatch.

Separate authorities use their existing reservation and confirmation protocols. Never hold a local database transaction open while waiting for a remote finality decision.

---

<a id="page-742a"></a>

## Admit once, then deliver the same intent

<sub>Proposed v5.6.1 · Chapter 40 / Commit boundary · [Folio 742a](../wwaa-master-specification-v5.6.3.pdf#page=846) · section key `v561_742a`</sub>

### CLS-017 and CLS-018 / one local decision

Gather and verify remote evidence before entering the local transaction. Pin the enforceable facts, their versions and the current review frontier. Do not wait for network calls while holding the choice or budget transaction. A preliminary successful check remains subject to commit-time validation.

### Inside the serializable boundary

Recheck the current writer lease and fence, choice, slice, expected predecessor and generation. Require no applicable freeze, evidence gap, outstanding conflicting effect or authority change. Revalidate scope, epoch, continued enforceability, remaining need, current mandate, recipient, terms and cost. Establish that every affected resource and budget limit still allows the decision.

Reconcile any outstanding local adjustments once by economic event. The authority MUST commit the exact successor, new generation, reservation and one durable dispatch intent atomically. Uniqueness applies to the predecessor right even for a zero reservation. An aborted transaction leaves no sendable work. Recover an ambiguous commit by querying that key.

### At dispatch and at effect

Claim the committed intent under the current dispatch fence. Recheck authority, terms, freeze, evidence, predecessor lineage, budget reservation and eligibility before sending. Persist possible delivery before handing over usable bytes. If a check fails, suppress dispatch and retain any existing exposure until reconciled.

The actual effect writer MUST independently enforce current scope and fencing with its effect. Work already in transit remains outstanding until that check and its result are established. Reconcile a lost reply using read-only status. Any authorized retry carries the same operation, exact bytes and economic identity. A new dispatch ID cannot create a second permitted effect.

> Separate owners need no global transaction. They need local enforcement, durable evidence, an agreed recovery path and one current authority for each shared exclusive right.

Related folios · [51a](00-shared-contracts.md#page-51a) · [736a](#page-736a) · [738a](#page-738a) · [740a](#page-740a) · [742](#page-742) · [745a](#page-745a) · [745b](#page-745b)

<a id="page-743"></a>

## A ten-unit budget, four outcomes

<sub>[PDF page 743](../wwaa-master-specification-v5.6.3.pdf#page=847) · section key `close_worked`</sub>

**Proposed v5.6.1 application** · [743a / A refund of six leaves a fee of two](#page-743a)

Assume one exclusive stay, an approved ceiling of 10 and an initial all-in reservation of 8. The example uses test units with no carry, fees or currency conversion unless stated.

| Outcome for A | Budget treatment | May the broker book B? |
| --- | --- | --- |
| Host sees no record. Payment lookup is empty. | 8 uncertain, 2 available. | No. Both observations can be true before A arrives. Even a 1-unit replacement would duplicate the need. |
| Host refuses A durably. Inventory closes. Payment void pending. | Keep the unresolved 8 reserved. Only 2 are free. | No. A delayed capture may still settle. Show the payment owner as outstanding. |
| All three owners fence unused instructions. | Release 8 once. With no other charges, 10 are available. | Eligible if B is authorized. An approved reservation of 7 leaves 3. A second client cannot spend the same choice. |
| A booked, then cancellation completed. The rail confirms 6 refunded and 2 retained. | If the mandate restores final refunds, net spend is 2 and 8 are available. Otherwise gross spend can still leave only 2. | Only with final service and capacity release, no unresolved residual and enough current budget. Preserve the original booking and both payment records. |

### Partial stays and cumulative allocations

A three-night order may be indivisible. If only two nights are released, keep the entire substitution pending unless the accepted terms permit independent nights. When separable, preserve the third night and all shared constraints, including cleaning buffers and minimum-stay rules.

The same principle applies to a ride, compute job or limited dataset. A cancelled driver assignment can incur a fee. A compute job can have metered work. A delivered dataset cannot be made unseen by refunding its price.

With a demurrage-bearing asset use the owner’s exact indexed amounts and funded horizon. The constant 8 in this example does not stand in for a protected principal calculation.

---

<a id="page-743a"></a>

## A refund of six leaves a fee of two

<sub>Proposed v5.6.1 · Chapter 40 / Money example · [Folio 743a](../wwaa-master-specification-v5.6.3.pdf#page=848) · section key `v561_743a`</sub>

### Example / CMP-COMMERCE-001

One exclusive stay reserves 8. A capture posts 8. The service is then cancelled, its capacity and dependent rights close, and a final linked reversal returns 6. An agreed fee of 2 survives. A replacement costs 7. No carry, index change, conversion or other spend occurs in this fixed-unit example.

![Available authority after each event](https://github.com/worldwideagent/wwaa-spec/raw/883172921d555d7c9c12002237cd92ab3a8e4e06/docs/v5.6.1/figures/refund.svg)

**Available authority after each event**

- Ceiling and policy → Charge 8, then return 6 → Reserve successor 7
- 100 / net → 92 becomes 98 → 91 available
- 100 / gross → 92 stays 92 → 85 available
- 10 / net → 2 becomes 8 → 1 available
- 10 / gross → 2 stays 2 → Decline successor

### Mandate balances

A net mandate restores the confirmed refund once. With a ceiling of 100, available authority moves from 92 after capture to 98 after reversal, then to 91 after one replacement reservation. A gross mandate counts all 8 toward the window even after the refund. It moves from 92 to 92, then to 85. The actual cash return is 6 under either policy.

With the original ceiling of 10, net availability moves from 2 to 8 and then 1. Gross availability stays at 2 and cannot admit a replacement costing 7. In the separate unused path a definitive void releases the original 8 once, leaving 10 available and then 3 after the replacement.

### Posting identity

The accounting owner MUST deduplicate by original reservation, slice, posting kind and authoritative economic effect. Bind each local adjustment to the event already recognized, including releases at another stage. Reordered or newly signed reports of that event cannot create a second refund or release. Preserve a separate audit trail for cash, reservations, mandate consumption and liabilities.

> None of these arithmetic results decides whether the accommodation remains booked. The order, inventory, access, delegated effects and remaining need must also satisfy 740a.

Related folios · [139](07-value-and-royalty-clearing.md#page-139) · [505a](39-conserved-decay-and-protected-commitments.md#page-505a) · [735a](#page-735a) · [736a](#page-736a) · [742a](#page-742a) · [743](#page-743) · [745b](#page-745b)

<a id="page-744"></a>

## Acceptance tests / ordering and timing

<sub>[PDF page 744](../wwaa-master-specification-v5.6.3.pdf#page=849) · section key `close_tests_a`</sub>

**Proposed v5.6.1 application** · [745a / CLS-T17 / Independent clocks and writers](#page-745a) · [747a / What a recovery demonstration establishes](#page-747a)

Run each trace with a durable owner and a real adapter test environment before enabling the corresponding guarantee. These are qualification requirements, separate from the finite model.

| Fixture | Required result |
| --- | --- |
| CLS-T01 / delayed first arrival | Sign A, delay all copies, observe signed absence at all roles. Keep the reservation and deny replacement. Close first, then deliver A. Every old execution path must refuse it. |
| CLS-T02 / late reply | Commit one instant before expiry and lose the reply. Reconcile after expiry. Recover the booking and its charge history. Do not label it unused. |
| CLS-T03 / both race orders | Serialize close against accept in both orders. A winning close refuses execution. A winning accept requires the real remedy. Simulate a crash immediately before and after durable commit. |
| CLS-T04 / lookup and execute | Drop the original send. STATUS must never create a booking. An authorized EXECUTE can create it once. After withdrawal, suppress execution retry and reconcile any previously leased work. |
| CLS-T05 / alias and key lifetime | Repeat on another listing and via a stale queue. Change the digest on the same scoped key. Require the same barrier or a conflict. Once key retention lapses, block blind resubmission. |
| CLS-T06 / owner completeness | Omit inventory, a payment alias or a child allocation. Add a late authorized child during closure. No complete certificate until the child set is sealed and all scopes agree. |
| CLS-T07 / restore and branch | Restore a pre-cancel replica and reconnect an offline agent. Require recovery of the current fence and reconciliation of old rights before writes resume. |
| CLS-T08 / lost receipt | Commit closure, lose the signed reply and restart the issuer. Query the original identity and repeat the same close request. The decision survives, with no second release or refund. |

Retain the serialized command journal, authenticated acknowledgements, outbox attempts, final resource states and reconciliation ledger for each run.

<a id="page-745"></a>

## Acceptance tests / money and custody

<sub>[PDF page 745](../wwaa-master-specification-v5.6.3.pdf#page=850) · section key `close_tests_b`</sub>

**Proposed v5.6.1 application** · [745a / CLS-T17 / Independent clocks and writers](#page-745a) · [747a / What a recovery demonstration establishes](#page-747a)

Verify independent operations, conflicting evidence and residual obligations. A final status label alone cannot pass a test.

| Fixture | Required result |
| --- | --- |
| CLS-T09 / void race | Race a delayed capture with a void. If capture wins, require final accounting or compensation. If a definitive void wins, reject the late capture. Preserve one original payment identity. |
| CLS-T10 / partial reversal | Charge 8 and refund 6 with an agreed fee of 2. Apply duplicate and reordered events. Test both gross and net mandate policies. Confirm that no asset is credited twice. |
| CLS-T11 / substitutions | Use two brokers with adequate funds and two alternative hosts for one exclusive need. Only one can claim the successor generation. Repeat with a free booking and a disconnected writer. |
| CLS-T12 / binding | Change each issuer, role, scope, digest, operation, line and epoch in turn. Reject a record from another slice, a placeholder signature or an unrecognized issuer transition. |
| CLS-T13 / migration | Switch client with a missing attachment and an old choice snapshot. The importer stays read-only until state and writer control are current. Restore the missing evidence and resume once. |
| CLS-T14 / conflict | After an enforced refusal, present contradictory authenticated execution evidence. Preserve both, identify the scope, suspend affected automation and initiate review. Never auto-charge a second time. |
| CLS-T15 / funding | Exhaust a funded recovery window while a rail remains unknown. Apply funded continuation or COVERAGE_BREACH. Verify prior claims, lien exclusivity, exact share accounting and unused credits. |
| CLS-T16 / outage | Keep one required owner silent past every timer. Show unresolved exposure, review path and next check. No automatic release or unsupported service guarantee. |

For each supported profile, publish the pinned version, executed cases, skipped cases, failures and precise integration boundaries.

---

<a id="page-745a"></a>
<a id="cls-t17"></a>

## CLS-T17 / Independent clocks and writers

<sub>Proposed v5.6.1 · Chapter 40 / Acceptance tests · [Folio 745a](../wwaa-master-specification-v5.6.3.pdf#page=851) · section key `v561_745a`</sub>

### Joint case / retain CLS-T01 through CLS-T16

Use independent durable journals for order, inventory, payment and the shared private choice. Give each worker independent commit, pause, crash and restart controls. Two agents request B and C for the same slice, generation and predecessor A. Set authority to 100, A to 8 and each candidate to 7. Repeat with both candidates free. Preserve each owner's event trace and the broker's reservation and outbox history.

<a id="cls-t17-a"></a>

### CLS-T17-A / Void wins

Delay the first capture. Close service and inventory. Withhold the decisive payment evidence even after the payment owner has committed non-use. Deny both successors while the evidence is missing. Deliver the enforced void, then the original capture. Require durable refusal of capture and exactly one local adjustment.

<a id="cls-t17-b"></a>

### CLS-T17-B / Capture wins

Commit capture before the void. Delay its reply. A pending void or reversal cannot authorize either successor. Reveal actual consumption. Require a linked, final reversal under agreed terms, independent service closure and residual accounting before eligibility. Preserve original charge and remedy through replay.

<a id="cls-t17-c"></a>

### CLS-T17-C / Race the first decisive receipt

Overlap the first receipt completing the set with both candidates. Force all six orders of the three events, including both contenders evaluating an earlier snapshot. Exercise each owner's receipt as the last one. If both contenders arrived too soon, allow a deliberate fresh attempt. Before eligibility require zero successors. After eligible contenders complete, require one winner, one reservation record, one generation advance and one durable intent. Replay the loser and verify no alternative dispatch.

<a id="cls-t17-d"></a>

### CLS-T17-D / Delayed aliases

Deliver duplicate requests, altered scope, old queues, delayed captures and re-signed copies of the same disposition through every admitted alias. Reject mismatches and preserve original economic posting counts. A missing effective alias or child blocks automation.

Related folios · [734a](#page-734a) · [735a](#page-735a) · [736a](#page-736a) · [740a](#page-740a) · [742a](#page-742a) · [743a](#page-743a) · [744](#page-744) · [745](#page-745) · [745b](#page-745b)


---

<a id="page-745b"></a>

## CLS-T17 / Failure and recovery

<sub>Proposed v5.6.1 · Chapter 40 / Acceptance tests · [Folio 745b](../wwaa-master-specification-v5.6.3.pdf#page=852) · section key `v561_745b`</sub>

<a id="cls-t17-e"></a>

### CLS-T17-E / Authenticated contradiction

Inject conflicting evidence for A before admission, after successor commit but before dispatch, after possible dispatch and during a later generation. Keep both records, suspend affected descendants and account for old and new exposure. Suppress unsent work and reconcile escaped work. Verify unrelated operations continue. Require authoritative repair and reauthorization before resumption.

<a id="cls-t17-f"></a>

### CLS-T17-F / Fee and mandate

Replay the 8 charge, 6 refund and 2 fee out of order, including differently signed receipts for the same event. Under ceiling 100 require net 98 then 91 and gross 92 then 85. Under ceiling 10 only net can fund the 7 replacement. Check both mandate policy and cash postings. Keep pending refunds unresolved.

<a id="cls-t17-g"></a>

### CLS-T17-G / Writer loss

Return an offline delegate with an old generation. Restore a pre-close snapshot and queued work. Require current independent writer authority and all outstanding commitments before mutation. Refuse stale delivery at the actual effect boundary. Fail closed on missing recovery evidence.

<a id="cls-t17-h"></a>

### CLS-T17-H / Interruption

Crash on both sides of owner commit, receipt issuance, local adjustment, choice commit, outbox claim, possible delivery and effect commit. Restart from durable records. Compare charges, fees, refunds, held resources, generation and successor identities to uninterrupted execution. Reconciliation can repeat. The economic effect cannot.

<a id="cls-t17-i"></a>

### CLS-T17-I / Silence

Keep one required owner silent through every deadline and restart. Retain exposure, show overdue review, identify the missing authority and schedule the next check. Exercise funded continuation or coverage breach when adopted. Time alone supplies no release. After verified recovery repeat eligibility checks.

> These cases define acceptance work. Record unsupported schedules, unimplemented recovery paths and missing independent evidence as gaps. A local transaction shared by every role does not exercise this boundary.

Related folios · [735a](#page-735a) · [738a](#page-738a) · [742a](#page-742a) · [743a](#page-743a) · [745a](#page-745a) · [746](#page-746) · [747a](#page-747a)

<a id="page-745c"></a>

## Acceptance at the boundary

**Chapter 40  /  Cross-profile acceptance** · [Folio 745c](../wwaa-master-specification-v5.6.3.pdf#page=853) · v5.6.2 review

**These proposed LIQ-T tests extend the existing closure and composition cases. They are release requirements for a future implementation. The supplied numerical checks cover a subset of the behavior.**

| Test | Required evidence and outcome |
| --- | --- |
| 01  Cold start | The fixed snapshot has 10 trillion micro-shares. No independent trades gives UNKNOWN and no executable instruction. |
| 02  Same activity | Reorder a parent sale, two compute children, a rights credit and a retry. Count the root delivered quantity once. |
| 03  Subsidy lineage | Re-route sponsor value through a child or related payer. It remains excluded. Never count builtin slots as independent operators. |
| 04  Reversal | A partial refund updates one item and one vintage. Capture racing void leaves the affected work pending until the owners resolve it. |
| 05  Stock overlap | Move a bond lien through an offline partition. Escrow, mirror and bond views must reconcile to one restricted position. |
| 06  Horizon | Dispute beyond funded coverage cannot free principal, make HCE available or unlock a replacement. |
| 07  Fixed arithmetic | Run 495a and 496a vectors, a reversed timestamp, a skipped tick, a zero index and a near-overflow product. |
| 08  Competing writers | Two requests consume the same authorized amount or retirement lot. Only one commits. Crash before and after commit, then retry. |
| 09  Policy conflict | High need and high price, or contradictory control groups, cannot produce simultaneous recommendations. |
| 10  Market shock | Cheaper compute, worker outage, one-way depletion and settlement delay must remain distinguishable in the trace. |
| 11  Incentive stress | A 60% recapture of a 2× grant fails the loss assumption. Fee offsets and related rights cannot refill the cost budget. |
| 12  Recovery | Restore a checkpoint and replay missing owner evidence. No historical budget resets, duplicate awards or retroactive repricing. |

> Retain the existing CLS-T01–T17 expectations wherever applicable. A numerical model cannot certify a broker, a rail adapter or independent committee behavior.

[Economic review index](README.md#liquidity) · [Next insert 747b](#page-747b)

---

<a id="page-746"></a>

## Checking the decision under reordering

<sub>[PDF page 746](../wwaa-master-specification-v5.6.3.pdf#page=854) · section key `close_model`</sub>

**Proposed v5.6.1 application** · [745b / CLS-T17 / Failure and recovery](#page-745b) · [747a / What a recovery demonstration establishes](#page-747a)

A finite model explores message order for one original purchase, one possible replacement, three authorities and a broker. Every reachable state in the defined model was examined. \[[381](#ref-381)\]

| Rule tested | States | Transitions | Selected outcome | Affected states |
| --- | --- | --- | --- | --- |
| All owners fenced | 536 | 3,296 | Any of six violations | 0 |
| Accept signed absence | 1,600 | 11,520 | Two live bookings | 40 |
| Release on expiry | 1,008 | 6,804 | Two live bookings | 42 |
| Ignore inventory | 600 | 3,840 | Premature release | 32 |
| Ignore payment | 616 | 3,976 | Old financial exposure after replacement | 16 |
| Allow stale writer | 636 | 3,936 | Two live bookings | 8 |
| Credit release twice | 568 | 3,552 | Duplicate credit | 32 |

The six checks cover premature release, premature replacement, two concurrent bookings, old monetary exposure after replacement, duplicate credit and a live effect incompatible with accepted closure evidence. Sixteen states in the full model contain a replacement. Closure by non-use and by final cost-free reversal can both make progress.

Counts describe states in different transition systems. They carry no probability or performance meaning. The full run includes 1,766 transitions back to the same state. A captured payment remains blocking because the model has no post-capture refund transition.

> **ASSUMPTIONS AND LIMITS**
>
> The model assumes authenticated records, a complete owner set and serialized enforcement. It omits multiple brokers, partial refunds, storage recovery, rail behavior and malicious issuers. A silent owner can block progress indefinitely.

Reproduce the search using booking_model.py in the public conformance directory. The model and the broker exercise test distinct claims. Neither certifies an adapter.

<a id="page-747"></a>

## Adoption and release criteria

<sub>[PDF page 747](../wwaa-master-specification-v5.6.3.pdf#page=855) · section key `close_release`</sub>

**Proposed v5.6.1 application** · [747a / What a recovery demonstration establishes](#page-747a)

A deployment should advertise the strongest level it can demonstrate per operation. Limited support for one provider cannot establish support for an entire marketplace.

| Capability | Evidence needed |
| --- | --- |
| Read-only status | Query a stable original identity. Show separate service, inventory and money outcomes and the time and source of the last observation. Keep uncertain exposure visible. |
| Owner closure | Implement cancellation before arrival, durable rejection, child sealing and evidence retrieval through restart. Declare exact limits for remote workers, timeouts and backups. |
| Financial reconciliation | Check authorization, capture, void and refund against actual rail evidence. Demonstrate duplicate-safe postings, residual accounting and coverage of unresolved obligations. |
| Automatic replacement | Require all preceding capabilities. Prove a single writer for each choice or disjoint rights, current authority, complete closure and all-in admission. Run CLS-T01–16 in scope. |
| Downgrade | When any owner loses support, disable new automatic substitutions for that path. Preserve existing operations and evidence. Continue status checks and authorized recovery. |

### What has been exercised in this edition

Seven SDK outcome cases and three mismatched bindings were reproduced in isolation. Eight positive receipt fixtures passed structural checks and 45 malformed fixtures failed as expected. The finite model completed seven variants. All three exercises are reproducible from the public examples.

Provider storage, live payments, multi-device writers, replicas and contracts still require integration qualification. No website or SDK acquires support merely because this text is published.

Read the versioned README for the Markdown index, PDF digest and reproducer paths. Older public artifacts retain their original semantics.

---

<a id="page-747a"></a>

## What a recovery demonstration establishes

<sub>Proposed v5.6.1 · Chapter 40 / Release · [Folio 747a](../wwaa-master-specification-v5.6.3.pdf#page=856) · section key `v561_747a`</sub>

### CORE-101 application / claim by capability

A status-only client can claim observed status behavior on its tested paths. A receipt validator can claim tested structure and bindings. Each owner claiming closure MUST demonstrate serialization and durable enforcement across its actual writers. A broker claiming automatic replacement MUST also demonstrate a complete closure set, one successor and correct accounting through the combined failure model.

### Release evidence

Keep the earlier 16 acceptance cases. Run CLS-T17 and the applicable composition register checks against the declared implementation. Retain test versions, inputs, schedules, effective worker boundaries, raw outcomes and recovery comparisons. Demonstrate that removing each decisive guard exposes the expected fault in an isolated test model. Record absent coverage explicitly.

The historical broker results on 727, the receipt checks on 739 and the constrained model on 746 retain their original scope. They cannot qualify a new broker, rail or deployment. A component can pass its own checks while another owner remains unreachable.

### If a required fact is missing

Keep the original operation addressable. Withhold the affected substitution, preserve charges and sufficient exposure, and present the reason, accountable owner, last verified decision, review route and next check. Continue authorized independent work. Apply the release decision on 558a before expanding the advertised scope.

### Discussion and provenance

Scott Benson raised the motivating question of what happens when the original booking reply disappears. The edition notes link the public discussion. The acknowledgement concerns the question alone. It implies no endorsement or implementation review. The engineering decisions and acceptance criteria above stand on the specified authorities and evidence.

Related folios · [37a](00-shared-contracts.md#page-37a) · [553a](appendix-p-implementation-audit.md#page-553a) · [558a](appendix-p-implementation-audit.md#page-558a) · [727](#page-727) · [744](#page-744) · [745](#page-745) · [745a](#page-745a) · [745b](#page-745b) · [746](#page-746) · [747](#page-747) · [748](#page-748)

[Release notes](https://github.com/worldwideagent/wwaa-spec/blob/883172921d555d7c9c12002237cd92ab3a8e4e06/docs/v5.6.1/RELEASE.md) · [Rebuild and check](https://github.com/worldwideagent/wwaa-spec/blob/883172921d555d7c9c12002237cd92ab3a8e4e06/docs/v5.6.1/BUILD.md) · [Public input audit](https://github.com/worldwideagent/wwaa-spec/blob/883172921d555d7c9c12002237cd92ab3a8e4e06/docs/v5.6.1/BASELINE.md) · [Interaction register](https://github.com/worldwideagent/wwaa-spec/blob/883172921d555d7c9c12002237cd92ab3a8e4e06/composition/README.md)

<a id="page-747b"></a>

## What is ready to ship

**Chapter 40  /  Release decision** · [Folio 747b](../wwaa-master-specification-v5.6.3.pdf#page=857) · v5.6.2 review

**Publish the measurement proposal for technical review. Keep every monetary intervention disabled. The next meaningful evidence is a reproducible series of owner-approved cuts from an actual market.**

| Gate | Admission | Fail-closed response |
| --- | --- | --- |
| 0   Preserve | Pinned SDK snapshot, observed tariff and original rule digest | Continue the existing rule. No migration on startup. |
| 1   Observe | Read-only adapter, reconciled balances, tagged work and private evidence retention | Report missing data and pause the affected estimate. |
| 2   Compare | Independent cohorts, matched prices, holdout, cost bound and scenario replay | Return to observation and publish the disagreement. |
| 3   Pilot | Separate appropriation and opt-in cohort, hard sunset, safeguards and funding owner | Stop new grants while honoring accepted claims. |
| 4   New series | Issuer authority, explicit asset terms, migration rights, external coverage and release evidence | Leave original holders on their accepted terms. |

### Implementation sequence

LIQ-025   Begin with a separate reader, frozen event fixtures and a journal of observations. Avoid adding mutable supply columns to the existing fixed-supply authority. Test import, restore and file migration without changing existing digests or account results. Unknown historic dust or payout attribution must be resolved before conversion.

Any future activation needs its own version, signed terms, independent review of budget and model, exact capacity limit, effective epoch, stop authority and expiration. A stop disables new decisions, preserves accepted grants and reports outstanding obligations until settlement. Never rewind an external effect.

### What the package establishes

The offline kit checks arithmetic, selected diagnostics and queue behavior under controlled assumptions. It provides no live worker census, executable depth, demand elasticity, exchange value, deployment readiness or empirical proof of price stabilization.

> Recommended Lane C disposition   /   Review measurement now. Require new evidence and a separate authorization for any change to supply or protected allocations.

[Economic review index](README.md#liquidity) · [Next insert 748a](#page-748a)

---

<a id="page-748"></a>

## Sources / recovery and implementation

<sub>[PDF page 748](../wwaa-master-specification-v5.6.3.pdf#page=858) · section key `close_sources`</sub>

**Proposed v5.6.1 application** · [0a / World Wide Agent Architecture](00-opening-and-orientation.md#page-0a) · [747a / What a recovery demonstration establishes](#page-747a)

Primary documents and repeatable checks for Chapter 40. The earlier source register retains identifiers \[[1](references.md#ref-1)–[373](references.md#ref-373)\].

<a id="ref-374"></a>

**\[374\] Worldwideagent.ai / WWAA v5.3 protocol node**<br>
<https://worldwideagent.ai/><br>
Local Dropped ACK result observed 20 December 2026. The displayed answer linked v5.3 pp. 263, 370 and 555–556. No ledger transfer was requested.

<a id="ref-375"></a>

**\[375\] WWAA Master Specification v5.3 / public edition**<br>
<https://github.com/worldwideagent/wwaa-spec/tree/64e9c98118e37217e1bfe743b66c006caf41ffce/docs/v5.3><br>
Primary historical text, page-indexed chapters and PDF. See the audit crosswalk on p. 726.

<a id="ref-376"></a>

**\[376\] WWAA broker / reconciliation decision**<br>
<https://github.com/worldwideagent/wwaa/blob/6b04d58e90952506ad4ea8fb17ae5ea7e23a5b5d/wwaa_core/broker.py#L116-L142><br>
Pinned source for local reserve, dropped acknowledgement and reconciliation behavior. The caller supplies the verification function.

<a id="ref-377"></a>

**\[377\] WWAA SDK / protocol invariant tests**<br>
<https://github.com/worldwideagent/wwaa/blob/6b04d58e90952506ad4ea8fb17ae5ea7e23a5b5d/tests/test_protocol_invariants.py#L61-L110><br>
The upstream test uses a shared budget. The isolated cases on p. 727 reset it for each row.

<a id="ref-378"></a>

**\[378\] OpenStay / implementation example**<br>
<https://github.com/worldwideagent/wwaa-poc><br>
Illustrative hospitality application with its own documented limits. Consulted for scope. No end-to-end booking was executed.

<a id="ref-379"></a>

**\[379\] Reproduction / broker outcomes**<br>
<https://github.com/worldwideagent/wwaa-spec/tree/main/docs/v5.6/conformance/broker><br>
Pinned input file digests, disposable test signer, Python runner and local results. Seven outcomes and three binding checks.

<a id="ref-380"></a>

**\[380\] Draft receipt structure and fixtures**<br>
<https://github.com/worldwideagent/wwaa-spec/tree/main/docs/v5.6/conformance/receipts><br>
JSON Schema 2020-12 and 53 synthetic cases, including calendar and version checks. Placeholder signatures are not valid credentials.

<a id="ref-381"></a>

**\[381\] Finite booking model and ordered traces**<br>
<https://github.com/worldwideagent/wwaa-spec/tree/main/docs/v5.6/conformance/model><br>
Python state exploration and machine-readable reports. See p. 746 for the exact boundary of the claim.

[← Reference register](references.md#page-669) · [Contents](README.md#contents)

<a id="page-748a"></a>

## Protocol and implementation

**Evidence  /  1 of 4** · [Folio 748a](../wwaa-master-specification-v5.6.3.pdf#page=859) · v5.6.2 review

**These sources identify what the review builds on. The release, review branch and SDK are distinct artifacts. Select a title to open the pinned source.**

**[R1 · WWAA master specification, published v5.6](https://github.com/worldwideagent/wwaa-spec/tree/af4baeabf8513842edb4bbfb9ea3acb21a863a7b/docs/v5.6)**  
Published base. See Chapters 9, 10, 16, 21, 39 and 40, plus Appendices J and P. Keep prior accepted terms and version labels.

**[R2 · WWAA v5.6.1 proposal, commit 8831729](https://github.com/worldwideagent/wwaa-spec/tree/883172921d555d7c9c12002237cd92ab3a8e4e06/docs/v5.6.1)**  
Review base with 781 leaves. CORE-101, DEC-227 through DEC-230, 178a, 505a, 745a–b and 747a describe interacting decisions and their tests.

**[R3 · WWAA SDK, node operation and sponsored service](https://github.com/worldwideagent/wwaa/blob/eb05b1bf97fe6c431b3b8aed33f111bb1fcc11f8/README.md#L59-L87)**  
Read the implementation scope, sponsor price, worker participation, committee and fallback descriptions at commit eb05b1b. These are configuration facts, not a live market sample.

**[R4 · WWAA SDK, wwaa_core/vouch.py](https://github.com/worldwideagent/wwaa/blob/eb05b1bf97fe6c431b3b8aed33f111bb1fcc11f8/wwaa_core/vouch.py)**  
See lines 14–65, 123–168, 346–351 and 404–444 for genesis, rounded powers, supply checks, allocations and the fixed-supply endowment display.

**[R5 · Register 0 client, SalonBody and draft schema](https://github.com/worldwideagent/wwaa/blob/eb05b1bf97fe6c431b3b8aed33f111bb1fcc11f8/register_0_client/schemas.py#L140-L194)**  
Lane C draft transport is separate from a ratified procedure. Revalidate field limits, signer and receiving node version before submission.

### Attribution and change notice

Base text © 2026 ryade76, publishing as The Higher Intelligence Agency. Reused under CC BY 4.0. This review adds the economic research, LIQ rules, calculations, references and tests, preserving historical leaves. No endorsement or adoption is implied.

**[CC · Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/)**  
License for the adapted specification text. Third-party references retain their own terms.

[Economic review index](README.md#liquidity) · [Next insert 748b](#page-748b)

---

<a id="page-748b"></a>

## Money demand and settlement

**Evidence  /  2 of 4** · [Folio 748b](../wwaa-master-specification-v5.6.3.pdf#page=860) · v5.6.2 review

**Each source addresses one mechanism. No external experiment directly estimates demand, efficiency or price stability on WWAA.**

**[R6 · W. J. Baumol, The Transactions Demand for Cash (1952)](https://doi.org/10.2307/1882104)**  
The inventory approach links balance demand to replenishment costs, spending and the opportunity cost of holding cash. The square-root case relies on restrictive assumptions.

**[R7 · Judson, Schlusche and Wong, Demand for M2 (2014)](https://www.federalreserve.gov/econres/feds/demand-for-m2-at-the-zero-lower-bound-the-recent-us-experience.htm)**  
The Federal Reserve study of M2 around the zero lower bound motivates regime-sensitive velocity estimates. It gives no token-specific target.

**[R8 · J. D. C. Little, A Proof for the Queuing Formula (1961)](https://doi.org/10.1287/opre.9.3.383)**  
The stable-flow relation between arrivals, occupancy and residence time informs the hold estimate. Direct integration is preferable for variable amounts and unfinished claims.

**[R9 · C. Prendergast, The Allocation of Food to Food Banks (2016)](https://bfi.uchicago.edu/wp-content/uploads/11.1-Prendergast-food4-model.pdf#page=41)**  
Section 7, especially printed pages 39–41. Annual money supply changes, quality variation, turnover and daily reallocation in Feeding America’s Choice System.

**[R10 · Davey and Gray, Bank of England, CHAPS (2014)](https://www.bankofengland.co.uk/quarterly-bulletin/2014/q2/how-has-the-liquidity-saving-mechanism-reduced-banks-intraday-liquidity-costs-in-chaps)**  
The liquidity-saving study estimates a reduction in intraday funding against a modeled counterfactual. Interbank payment arrangements differ from KNC service settlement.

**[R11 · BIS Working Paper 1089, Intraday liquidity around the world](https://www.bis.org/publications/working-paper-1089-intraday-liquidity-around-world)**  
Cross-system comparison of intraday liquidity, design and participant behavior. Use to select operational metrics and the observation horizon.

> Reading sequence   /   Start with R9 for a closed allocation market. Pair R8 and R10 with the settlement replay before interpreting an apparent money shortage.

[Economic review index](README.md#liquidity) · [Next insert 748c](#page-748c)

---

<a id="page-748c"></a>

## Circulation and incentives

**Evidence  /  3 of 4** · [Folio 748c](../wwaa-master-specification-v5.6.3.pdf#page=861) · v5.6.2 review

**Closed-loop systems show how balances return to users. They also illustrate the importance of membership, acceptance and participant incentives.**

**[R12 · Fleischman, Dini and Littera, Sardex replay (2020)](https://www.mdpi.com/1911-8074/13/12/295)**  
Liquidity-Saving through Obligation-Clearing and Mutual Credit. Table 1 reports mean monthly cycle share. Participation assumptions bound the achievable result.

**[R13 · Mattsson et al., Circulation of a digital community currency (2023)](https://www.nature.com/articles/s41598-023-33184-1)**  
Observed Sarafu flows motivate analysis of local cycles and disconnected pockets of liquidity. A recurrent edge by itself does not establish organic demand.

**[R14 · Kash, Friedman and Halpern, Optimizing Scrip Systems](https://arxiv.org/abs/1204.3494)**  
This theoretical model examines participation, strategic identities and monetary crashes. An excessive balance can undermine the incentive to provide services.

**[R15 · Cong, Li and Wang, Tokenomics (2020)](https://www.nber.org/papers/w27222)**  
Dynamic Adoption and Valuation, NBER working paper 27222. Theoretical link between participation, expectations and demand. Avoid exogenous adoption assumptions.

**[R16 · Chiemgauer, Beitragsordnung](https://www.chiemgauer.info/verein/mitglied-im-verein-werden/beitragsordnung)**  
The association’s published schedule describes extension charges. Check the precise instrument and interval before comparing its cost with continuous index decay.

**[R17 · H. Godschalk, Does Demurrage Matter? (2012)](https://www.ijccr.net/article/download/9173/8923/25147)**  
Historical and complementary-currency comparison. Useful for its discussion of limited evidence and the difficulty of attributing turnover to demurrage.

> Evidence boundary   /   Results from membership systems and strategic models motivate tests of KNC. They do not justify a fixed turnover, universal identity test or mandatory fee.

[Economic review index](README.md#liquidity) · [Next insert 748d](#page-748d)

---

<a id="page-748d"></a>

## Price quality and supply controls

**Evidence  /  4 of 4** · [Folio 748d](../wwaa-master-specification-v5.6.3.pdf#page=862) · v5.6.2 review

**Service markets, index construction and reward experiments supply design comparisons. The proposed thresholds remain uncalibrated.**

**[R18 · US Bureau of Labor Statistics, CPI quality adjustment](https://www.bls.gov/cpi/quality-adjustment/home.htm)**  
Matched quality and product replacement inform benchmark versioning. A changing workload can create apparent inflation without any change in currency conditions.

**[R19 · Amazon EC2, Spot Instances](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/using-spot-instances.html)**  
Capacity and availability conditions affect compute prices. Record the resource class and location before comparing independent transactions.

**[R20 · A. Shapiro, Supply- and Demand-Driven Inflation](https://www.frbsf.org/research-and-insights/publications/working-papers/2022/10/decomposing-supply-and-demand-driven-inflation/)**  
Federal Reserve Bank of San Francisco. The price/quantity diagnostic and ambiguous category motivate explicit uncertainty. This profile does not import the PCE estimation method.

**[R21 · Helium documentation, The Helium Network Token](https://docs.helium.com/tokens/hnt-token/)**  
Review the net-emissions mechanism, cap and smoothing of prior burns. The comparison concerns a rule structure and leaves the economic outcome open.

**[R22 · Filecoin specification, Minting Model](https://spec.filecoin.io/systems/filecoin_token/minting_model/)**  
Documents separate baseline and time components. Network capacity can be an input to issuance without establishing prices for heterogeneous knowledge services.

**[R23 · La Morgia et al., A Game of NFTs](https://arxiv.org/abs/2212.01225)**  
Empirical work on wash trading and market incentives. Its historical results cannot establish a manipulation rate for WWAA.

**[R24 · Akash Network, Core Concepts](https://akash.network/docs/getting-started/core-concepts/)**  
Provider bidding, lease selection and escrow provide a compute procurement comparison. A lease payment proves neither independence nor comparability of services.

[Economic review index](README.md#liquidity) · [Next insert 0c](README.md#page-0c)

---


---


<a id="page-748e"></a>

[Folio 748e](../wwaa-master-specification-v5.6.3.pdf#page=863) · [Insert index](README.md#review-index)

# What a participant can establish

**Design rationale for the CORE-103 proposal · 23 December 2026.** This note explains the choices behind the proposal. The papers and standards below address narrower problems. None certifies a WWAA implementation.

A guest has an authentic receipt for a room allocation. An inventory clerk can see the allocation. An auditor can also see that the room closed before the allocation. All three can agree about the receipt and the clerk's record. Only the auditor has the additional observation needed here to demonstrate the violation.

This example comes from the [deliberately faulty receiver in TS-Q12](../../../composition/DOWNSTREAM.md). The test operator controlled both the receiver and the observer. A second read caught a defect within that setup. It did not establish independence from an operator able to change both records.

<a id="748e-a-test-for-overstated-claims"></a>

## A test for overstated claims

[Halpern and Moses, *Knowledge and Common Knowledge in a Distributed Environment*, PDF p. 13](https://arxiv.org/pdf/cs/0006009#page=13) describe knowledge relative to the situations a participant can distinguish from its view. Apply that idea to the precise claim and the failures the parties admit.

1. Construct two histories allowed by the fault model. In both, the owner allocates the same room and issues the same receipt. In one, the room was open. In the other, it had closed and the owner ignored the change.
2. Give the reviewer exactly the evidence it may see in each history. Keep the signed outcome, policy and every visible input identical. The reviewer can establish the same attribution in both. It cannot independently distinguish authorized from unauthorized allocation.
3. Add an authorized observation of the room's state and its order relative to the allocation. Check who could alter that observation. If both events depend on the same disputed writer, repeat the test under that failure assumption.
4. If the histories remain indistinguishable, narrow the claim, obtain another admissible observation or withhold the dependent decision. A choice to trust the writer can support an action where the profile permits it. Preserve that assumption when another party receives the result.

This is a way to **disprove** an assurance claim. Passing selected pairs cannot prove that all relevant histories have been considered. A useful second pair compares a transfer never sent with a transfer committed before its reply was lost. The sender's identical timeout cannot justify spending the money again.

<a id="748e-foundations-and-limits"></a>

## Foundations and limits

The second column is what the source itself establishes. The third is a choice of WWAA, and no source demands it. The fourth names assumptions and gaps.

| Source | Established there | Taken from it here | Limit |
| --- | --- | --- | --- |
| [Halpern and Moses, *Knowledge and Common Knowledge in a Distributed Environment*](https://arxiv.org/pdf/cs/0006009#page=13), section 6 | What a participant knows depends on the situations that its view cannot tell apart. | The paired histories and the steps when they stay equal | It is a theory of knowledge. It prescribes no action. |
| [W3C Verifiable Credentials 2.0](https://www.w3.org/TR/vc-data-model-2.0/), sections 1.2 and 2 | Verifying a credential does not judge whether its claims are true. | A signature supports only "the issuer said this" | An issuer may be mistaken, outside its competence or dishonest. |

<a id="page-748f"></a>

[Folio 748f](../wwaa-master-specification-v5.6.3.pdf#page=864) · [Insert index](README.md#review-index)

| Source | Established there | Taken from it here | Limit |
| --- | --- | --- | --- |
| [IETF RFC 9334](https://www.rfc-editor.org/rfc/rfc9334.html), sections 3, [5.1](https://www.rfc-editor.org/rfc/rfc9334.html#section-5.1) and [10](https://www.rfc-editor.org/rfc/rfc9334.html#section-10) | A verifier appraises evidence. The relying party applies its own policy to the result. Freshness needs its own check. | Record the policy and the reason for relying on each party | Even fresh evidence can precede a change. An appraisal cannot keep a condition true until execution. |
| [W3C PROV-DM](https://www.w3.org/TR/prov-dm/), sections 2.1.2 and 2.1.3 | A model for derivation and responsibility | Three summaries of one measurement count as one measurement | A recorded dependency can expose duplication. Missing lineage does not show independence. |
| [Kim et al., ICML 2025](https://proceedings.mlr.press/v267/kim25e.html), abstract and experiments | An experiment. Language models often make the same error, also when they come from different providers. | Test panels on answers that all members get wrong, and on shared sources | It gives no error rate for WWAA, no best panel size and no safe voting threshold. |
| [Lamport, *Time, Clocks, and the Ordering of Events*](https://lamport.azurewebsites.net/pubs/time-clocks.pdf#page=1), pages 558 to 561 | Events have a partial causal order. A total order needs a further rule. | Keep the causal order, and declare how each owner orders competing actions | Sorted timestamps after a partition do not show what a receiver had seen when it acted. |
| [Chandy and Lamport, *Distributed Snapshots*](https://lamport.azurewebsites.net/pubs/chandy.pdf#page=3), sections 2 and 3 | A consistent snapshot includes messages in transit, for ordered channels without loss. | A claim about a whole operation accounts for work in transit | Real queues can lose, repeat and reorder. An empty local queue does not exclude a copy already handed off. |
| [Hellerstein and Alvaro, *Keeping CALM*](https://arxiv.org/pdf/1901.01930#page=3), Definition 1 and Theorem 1, also in Communications of the ACM 63(9), 2020 | A program has a consistent distributed form without coordination exactly when it is monotonic. | Name the complete scope before relying on a negative | The theorem holds in one model of computation. It does not say who may close a booking. |
| [Lee et al., RIFL](https://web.stanford.edu/~ouster/cgi-bin/papers/rifl.pdf#page=3), section 3 | A completion record that is made atomically with the change prevents repeated execution at that store. | Tie the local result to the local record | It needs durable storage, unique request numbers and leases. It says nothing about another provider. |
| [Burrows, *The Chubby lock service*](https://www.usenix.org/legacy/event/osdi06/tech/full_papers/burrows/burrows.pdf), section 2.4 | A server can check a sequencer to refuse requests of a former lock holder. A delay before the lock is given again is the weaker help for servers that cannot check. | The last owner checks its own fence at commit (TS-03, CLS-010) | A lease at a coordinator alone does not stop a paused writer. |
| [Richardson, *Transactional outbox*](https://microservices.io/patterns/data/transactional-outbox.html) | A pattern. The change and the message are stored in one local transaction. The relay can send the message more than once. | A queued instruction is delivered with its original number, and the receiver checks again | It does not show that a receiver acted. |
| [RabbitMQ, *Consumer Acknowledgements and Publisher Confirms*](https://www.rabbitmq.com/docs/confirms) and [RFC 9110, section 15.3.3](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.3.3) | A confirmation covers only its own step. Status 202 accepts a request without promising a result. | An acknowledgement never closes the exposure behind it (TS-06, TS-07) | Other products define their confirmations differently. |
| [Shapiro et al., *Conflict-free Replicated Data Types*](https://inria.hal.science/inria-00609399) and [Terry et al., Bayou](https://dl.acm.org/doi/10.1145/224056.224070) | Replicas with the same updates reach the same state. Bayou lets each write bring its own check and merge step. | History can converge while local decisions stay apart (UNC-10, REC-01 to REC-10) | Equal state does not settle two exclusive claims and gives nobody authority to spend. |
| [RFC 9901, Selective Disclosure for JWTs](https://www.rfc-editor.org/rfc/rfc9901.html), section 10 | An issuer can let a holder show chosen claims. Unlinkability needs extra measures. | A private review sees only the agreed fields (RV-01 to RV-03) | It does not reveal an omitted event, and a reader can keep what it saw. |

<a id="page-748g"></a>

[Folio 748g](../wwaa-master-specification-v5.6.3.pdf#page=865) · [Insert index](README.md#review-index)

| Source | Established there | Taken from it here | Limit |
| --- | --- | --- | --- |
| [Bloomfield and Rushby, *Assurance 2.0 in a Nutshell*](https://csl.sri.com/~rushby/papers/a2nutshell.pdf), October 2024 | A method. An argument names its claims, its evidence and what could defeat it. | Explain why observations support a claim and who accepts the remaining risk | An argument can miss a kind of failure. It guarantees nothing about a deployment. |

[DOWNSTREAM.md](../../../composition/DOWNSTREAM.md) lists the sources on isolation, two-phase commit and transparency logs. [REVIEW.md](32-continuous-mesh-and-streets.md#page-395a) lists those on private review.

<a id="748e-practical-choices"></a>

## Practical choices

A participant deciding whether to show a provisional status may reasonably rely on a provider statement. Releasing an encumbered payment can demand additional evidence from every relevant owner. Requiring independent audits for every status display would add latency and expose more private data. Reusing the display's weaker rule for settlement would put another party's funds at risk.

[W3C VC 2.0 §8.9](https://www.w3.org/TR/vc-data-model-2.0/#the-principle-of-data-minimization) recommends minimizing what issuers supply and verifiers request. In the room example, an authorized auditor might return only the applicable room revision, ordering result and decision for the disputed operation. The recipient still depends on the auditor's coverage. A reviewer who can read a guest record can also copy it. If no permissible view provides enough evidence, the parties need a narrower decision or an agreed fallback.

[CORE-101](00-shared-contracts.md#page-37a) already requires compatible guarantees. [CORE-102](00-shared-contracts.md#page-37d) tests current standing at the receiver. CORE-103 makes the reasoning from observation to claim to permitted use explicit across those boundaries. The [uncertainty clauses](00-shared-contracts.md#page-39b) preserve exposure and fallback choices. The [review clauses](32-continuous-mesh-and-streets.md#page-395a) constrain disclosure and adjudication. A new reviewer can reassess the evidence without inheriting another party's authority.

---

