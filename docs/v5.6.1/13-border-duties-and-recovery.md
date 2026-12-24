# Chapter 13 — Border duties and recovery

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Chapter 12 — Sovereign enterprise enclaves](12-sovereign-enterprise-enclaves.md) · [Contents](README.md) · [Chapter 14 — Portable execution evidence →](14-portable-execution-evidence.md)

<a id="page-189"></a>

## WWAP-BORDER / preserve accepted external duties

<sub>[PDF page 189](wwaa-master-specification-v5.6.1.pdf#page=201) · section key `border_scope`</sub>

A sovereign compensation policy ends where it would rewrite another party's accepted rights or obligations.

WWAP-BORDER/1.0 is a composition profile for an enclave's external knowledge, compute, commerce and physical-service relationships. It adds no ledger, universal court or mandatory consensus network. WWAA-ECONOMICS/1.1 and the exact negotiated service, rights and settlement profiles remain versioned inputs.

| Owner | Boundary responsibility | Cannot infer |
| --- | --- | --- |
| WWAP / RIGHTS | Validate issuer, grant, intended action, permitted dependency closure and disclosure scope. | A signed manifest proves complete provenance or permits every later use. |
| COMMERCE / COMPUTE / LOGISTICS | Accept the actual service, capacity, delivery and evidence conditions; identify responsible parties. | A financial hold proves a shipment arrived, code is correct or physical work is safe. |
| VOUCH | Reserve finite funds/exposure, record admitted obligations, allocate once and reconcile the selected rail. | Internal points are external money or a receipt creates missing collateral. |
| SPINE / review authority | Retain evidence, decisions, source corrections and the permitted review record. | A boundary admission promotes knowledge or adjudicates every future loss. |

**BDR-001:** external admission MUST identify the contract owner, responsible principal and qualified dependency profiles. **BDR-002:** a local compensation revision MUST NOT rewrite accepted external duties, earned payables or surviving rights. **BDR-003:** authentication, authorization and evidence checks MUST remain active inside and outside the enclave; gateway location is no substitute for them.

NIST SP 800-207 rejects implicit trust based solely on network location or ownership. Here the gateway is a logical policy and obligation boundary, which may be distributed across sites and services; it is not a claim that a firewall makes the interior trustworthy. \[[296](references.md#ref-296)\]

<a id="page-190"></a>

## External obligations / follow the licensed action

<sub>[PDF page 190](wwaa-master-specification-v5.6.1.pdf#page=202) · section key `border_obligations`</sub>

An import can create duties during internal use, before any answer, shipment or service leaves the enterprise.

| Situation | Required treatment |
| --- | --- |
| Imported algorithm or dataset | Evaluate the accepted license for execution, copying, training, retention, derivative outputs and publication. Record qualifying uses where the grant requires them; an internal label does not make an external input free. |
| Material, custody or resource input | Preserve accepted ownership/custody, recovery bonds and adopted stewardship duties for the actual batch and operation. A physical border crossing alone creates no universal Commons charge. |
| Public knowledge dependence | Retain the supported contribution and applicable usage/royalty terms. Provenance supplies evidence; it does not invent a universal intellectual-property entitlement. |
| Zero-cost or prepaid grant | Honor its actual terms. Do not invent a new royalty because a packet crossed a gateway, or charge a prepaid eligible use twice. |
| Internal department transfer | Keep chargeback and compensation policies local while preserving any external obligations embedded in the transferred work. Renaming the department or asset does not reset the obligation. |

**BDR-004:** admission MUST bind the relevant external grants, accepted terms and their use triggers, including permitted offline use. **BDR-005:** the gateway MUST carry forward external earned obligations and reserve required funding before exposing their value as distributable internal margin. Discharge follows the accepted due date and rail; priority protection does not mean every beneficiary is paid instantly.

**BDR-006:** allocation MUST conserve the accepted finite price and supported beneficiary set. A growing SPINE-BOM cannot repeatedly levy a fresh upstream percentage against the same gross amount. “Uncapped royalties” can mean continuing eligibility for genuinely qualifying future uses under agreed terms; it cannot mean an unbounded charge on one accepted service.

> **NO POLICY LAUNDERING**
>
> A 10x R&amp;D multiplier, salary floor, corporate treasury share or zero local carrying rate changes only its authorized internal policy base. It cannot discount an external creator's accepted fee or spend a customer, worker, care program or reserve beneficiary's protected balance.

<a id="page-191"></a>

## Admission / reserve before making the promise

<sub>[PDF page 191](wwaa-master-specification-v5.6.1.pdf#page=203) · section key `border_admission`</sub>

Bind proposed external terms first, obtain owner acknowledgements, then admit the funded service.

| Stage | Required record and transition |
| --- | --- |
| INTENT_RECORDED | Pin original operation, service/unit/window, parties, quote/terms, grant and dependency snapshots, usage and allocation rules, disclosure scope, responsibility and required exposure. No future admission hash enters this intent. |
| VALIDATED / RESERVING | Check authority, profiles, rights, status and finite amounts. Reserve all-in buyer exposure, distinct seller carry/SLA slices and service capacity from their actual owners; one slice cannot cover two promises. |
| RESERVED / ADMITTED | Require durable acknowledgements of exclusive reservations, or an accepted bounded partition with equivalent fences. Recheck required conditions at dispatch and record border_admission_id/digest. |
| ACCEPTED / EXECUTING | The service owner accepts the pinned terms and references the prior admission. Admit only covered scope; record any later amendment with fresh authority and incremental reserves. |
| USE_ADMITTED / OBLIGATION_POSTED | Evaluate the actual contracted delivery or use, create the eligible event and book the finite allocation. Funding, service and evidence states remain separate. |

**BDR-007:** unsupported required rights, proof, funding or exposure semantics MUST fail before a funded service promise. **BDR-008:** all active gateways MUST share an authoritative reservation book or disjoint, exclusively controlled allowances; observing the same available balance is not reservation authority. Monetary funds, operational capacity and liability cover are separate resources.

**BDR-009:** acknowledged reservations MUST bind this intent, exact asset/amount or capacity, scope, owner, fence and release rules. Child allocations partition the parent allowance without creating another asset. An unknown acknowledgement keeps admission pending and preserves the original reservation operation; it cannot justify a second request against another gateway.

A database can serialize the transactions it governs when the application follows its isolation and retry rules. It cannot atomically commit a separate enterprise, payment network or physical delivery. Each remote owner needs its own durable acknowledgement and recovery contract. \[[220](references.md#ref-220), [269](references.md#ref-269)\]

<a id="page-192"></a>

## Recovery / retain the original effect

<sub>[PDF page 192](wwaa-master-specification-v5.6.1.pdf#page=204) · section key `border_recovery`</sub>

**Proposed v5.6.1 application** · [233a / Bound evidence, budgets and price](16-pricing-and-abuse-controls.md#page-233a) · [735a / Which payment instruction can still settle?](40-commerce-closure-and-replacement.md#page-735a)

A transport retry, lost response or disconnected site must not become a new economic obligation.

| Condition | Required recovery behavior |
| --- | --- |
| Reservation ACK lost | Keep FUNDING_PENDING or the corresponding exposure state; query/reconcile the original owner operation. Retain its encumbrance until the outcome is resolved. |
| Crash after service admission | Replay the durable admission and the same service operation. Do not execute a second job, shipment or purchase because a worker lease changed. |
| External payout uncertain | Preserve PAYMENT_UNKNOWN, original provider key, asset and beneficiary. Reconcile before replacement payout; an available HTTP connection is not proof that the earlier effect failed. |
| Retraction or grant-status change | Apply the agreed prospective suspension and review rules to affected uses. Preserve prior evidence and payables; do not silently rewrite historical accepted terms. |
| Partition or stale external state | Use only the expressly accepted offline scope, finite allowance and freshness policy. If current authorization is required but unavailable, defer the affected action. |
| Partial service, refund or dispute | Retain admitted quantities, contested amounts, source rights, allocated duties and named holds. Append an authorized adjustment or compensation event instead of erasing history. |

**BDR-010:** every phase MUST retain a scoped original-operation key and canonical request digest; changed requests conflict, while identical retries return the recorded outcome. **BDR-011:** uncertain effects MUST NOT release holds merely because a lease or quote expired. After a definitive rejection, release only reservations proven unused under their owner's recovery rules.

**BDR-012:** air-gapped or delayed synchronization MUST disclose external-state uncertainty. Local evidence can be recorded during a partition; fresh public revocation, external finality and available remote collateral cannot be inferred from the local clock.

RFC 9110 defines HTTP method idempotence and restricts unsafe automatic retries. Application operation journals are still needed for service and money effects; transport semantics alone do not supply exactly-once business execution. \[[10](references.md#ref-10)\]

Under the Chapter 40 profile, an owner may receive a close request before it sees the purchase. It MUST serialize both decisions on the same durable command. Keep an unverified provider response as evidence only. See CLS-007–012.

<a id="page-193"></a>

## Corporate responsibility / bind the covered exposure

<sub>[PDF page 193](wwaa-master-specification-v5.6.1.pdf#page=205) · section key `border_liability`</sub>

One external accountable counterparty can simplify a contract without turning every related wallet into seizable property.

| Layer | Required distinction |
| --- | --- |
| Contracting principal | Identify the enterprise or other actual party accepting the duty, plus signing/delegation authority. Internal teams do not erase its accepted responsibility. |
| Explicit guarantor / insurance | Bind covered obligations, beneficiary, exclusions, priority, term, aggregate limit and authorized claim procedure. An affiliate becomes a guarantor only through applicable authority. |
| Risk group | Supported common control and shared failure modes inform correlated exposure. Shared firmware, treasury or insurance can matter; a graph cluster is evidence with uncertainty. |
| Remedy authority | Establish breach, causal attribution, responsible duties and finite award through the accepted review/appeal process. Immediate operational containment is a separate authority. |

**BDR-013:** admission MUST bind responsibility and coverage for the exposed obligations; an org chart cannot reassign them after acceptance. **BDR-014:** shared-control or common-failure analysis MUST retain evidence, scope and uncertainty. It cannot by itself establish joint liability, permission to seize affiliates' assets or personal liability for an employee.

**BDR-015:** funded guarantees MUST respect actual usable collateral and aggregate limits. A Chapter 39 carry lien consumes an exclusive slice, even if its shares already sat in a decaying Border bond; it cannot also cover SLA or other claims. Reduce scope, obtain funding or reject unsupported promises. Any unpaid admitted loss remains a claim; a coverage limit does not erase underlying liability.

> **BOUNDED ASYMMETRY**
>
> A large fleet can require more collateral because it exposes more contracts to the same failure. SYS-018-022 govern that analysis. Wealth, PageRank or a “trillionaire” label does not authorize exponential seizure, and a failed audit is not a universal final liability finding.

Preserve unrelated wages, upstream creator payables, customer property, HCE funds and KNC reserve backing. The term “atomic border liability” means one clearly bound accountability record; it is not an atomic transaction across all corporate entities, courts, assets or payment rails.

<a id="page-194"></a>

## Boundary evidence / verify without publishing the firm

<sub>[PDF page 194](wwaa-master-specification-v5.6.1.pdf#page=206) · section key `border_disclosure`</sub>

Interoperable verification requires authorized evidence and precise predicates; it need not expose the private DAG.

| Surface | Permitted minimum and retained limitation |
| --- | --- |
| Counterparty admission package | Scoped party and authority assertions, service/terms digest, required grant results, profile versions, status basis and owner acknowledgements. Give the counterparty the evidence its accepted assurance requires. |
| Restricted audit package | Dependency and provenance material, internal observations, allocation evidence and supported responsibility links under purpose-specific access. Keep access/review logs and retention rules. |
| Public accountability | Publish only approved aggregates, commitments or attestations with stated population, freshness and disclosure limits. Public verifiability does not make all source data, invoices or identities public. |
| Portable worker evidence | Use the separately qualified execution-attestation/export profile. Boundary settlement may corroborate a public service result but does not attribute every private team contribution or transfer corporate IP. |

**BDR-016:** disclosures MUST satisfy the intersected rights and intended audience of the referenced inputs; company export authority cannot grant another owner's missing permission. A commitment to a predictable salary, client ID or small fact can leak it through guessing. Use the chosen hiding, access-control or selective-disclosure profile and state its limits.

**BDR-017:** a verifier MUST distinguish issuer authenticity, authorized assertion, observed execution, accepted quality and settled payment. Unknown or unsupported assurance fails the required profile; a signed “all paid” field is not independent proof of completeness.

**BDR-018:** retractions, corrections and key/status changes MUST propagate through authorized dependency views without publishing otherwise protected topology. A private branch may disclose a scoped invalidation or replacement attestation while preserving the evidence required for a permitted review.

The initial deployment can use signed bounded attestations, authorized audits and conventional restricted evidence stores. It does not require custom zero-knowledge circuits, public transaction graphs or publication of internal SPINE-BOMs. Optional proofs must be qualified for their actual statement and leakage.

<a id="page-195"></a>

## One receipt / protected duties before internal surplus

<sub>[PDF page 195](wwaa-master-specification-v5.6.1.pdf#page=207) · section key `border_example`</sub>

This invented whole-USD example uses the enclave waterfall; it is a policy illustration, not a required tariff.

| Disposition of USD 1,000 realized receipt | USD | Meaning |
| --- | --- | --- |
| External dependency payables | 200 | Already owed under the accepted service/license terms. |
| Adopted Commons obligation | 20 | Only the actually adopted, applicable obligation. |
| Accepted operating/delivery cost | 300 | Required cost/payable under the worked service. |
| Earned wages | 200 | Existing wage obligation; no reassignment by a new telemetry score. |
| Restricted risk reserve | 80 | Encumbered cash, not an expense or distributable surplus. |
| Available internal margin | 200 | May be allocated under the accepted internal policy. |
| Conserved receipt | 1,000 | 200 + 20 + 300 + 200 + 80 + 200. |

An 85% treasury / 15% incentive policy acts on the USD 200 available margin: USD 170 and USD 30. It does not turn the external creator's USD 200 into USD 30. The held USD 80 remains an asset with a restriction. Payment timing, tax treatment and accounting recognition require the actual deployment terms; this cash allocation alone is not a financial statement.

**BDR-019:** the receipt waterfall MUST identify every accepted obligation, restriction and distributable base without double counting. **BDR-020:** reserve and payout records MUST preserve exact asset identity; internal points cannot cover these dollar obligations absent a separate accepted funded conversion or credit arrangement.

| Failure exercise | Exact result |
| --- | --- |
| Concurrent admission | Two gateways each request USD 220 from one USD 300 unreserved allowance. At most one succeeds; the other remains pending/rejected. A copied balance must not create USD 440 of promises. |
| Correlated loss | A USD 100,000 realizable corporate bond has USD 40,000 already encumbered. A new final USD 120,000 covered award can recover at most USD 60,000 from that remaining bond, subject to its terms; USD 60,000 remains unpaid absent other valid recovery. |

**BDR-021:** preserve liability, recovery and payment status separately. The example's bond is independently funded and is not the USD 80 receipt reserve. The same asset cannot back both promises merely because they share a corporate label.

<a id="page-196"></a>

## Release the gateway / test the contractual boundary

<sub>[PDF page 196](wwaa-master-specification-v5.6.1.pdf#page=208) · section key `border_release`</sub>

Start with one organization, a small set of external dependencies and observable recovery paths.

| Stage | Concrete release evidence |
| --- | --- |
| Shadow inventory | Trace imported grants, admitted uses, service commitments and obligations to their owners. Compare the measured population with actual procurement/execution records; record missing coverage. |
| Bounded paid pilot | Enable one qualified asset and rail, finite concurrency, immutable terms, exclusive reservations and protected source books. Show the same original operation surviving restart and duplicate delivery. |
| Multiple gateways | Race the same budget/capacity/pledge across processes and sites. Demonstrate authoritative fencing or independently bounded partitions; unavailable capacity cannot be borrowed by inference. |
| Private and disconnected operation | Check restricted export, branch status, offline allowances, source withdrawal, delayed synchronization and the inability to claim fresh remote state. |
| Consequential exposure | Qualify the actual duty, coverage, review and compensation path before admitting affected work. Exercise partial claims, insurer limits and protected-balance exclusions. |

**BDR-022:** deployment MUST define which imports, execution paths, exports and physical handoffs it can observe or control. A compliant gateway cannot prove that no off-protocol use occurred. Use independent reconciliation or audit where a material completeness claim requires it.

**BDR-023:** prospective profile or internal-policy changes MUST preserve earlier accepted external contracts, original operation identity and unresolved states. A counterparty negotiates required semantics; one enterprise cannot unilaterally redefine them. Deterministic verification applies to specified records, not a universal automatic law for every public interaction.

**BDR-024:** qualification MUST include the Appendix AB fixtures, retained evidence and measured recovery behavior. Pin schemas, canonical bytes, bounds, identities, status methods and adapter versions before interoperable release. Unknown critical terms fail before acceptance; a negotiated fallback requires new consent if cost, rights or assurance changes.

> **ADOPTION CLAIM TO TEST**
>
> An enterprise may value better evidence, procurement and accountable external settlement while keeping its compensation model. Whether this drives liquidity, fairer splits or worker mobility is a measurable adoption hypothesis. The protocol neither guarantees talent arbitrage nor forces every enterprise to expose a public API.

[← Chapter 12 — Sovereign enterprise enclaves](12-sovereign-enterprise-enclaves.md) · [Contents](README.md) · [Chapter 14 — Portable execution evidence →](14-portable-execution-evidence.md)
