# Chapter 6 — Information scarcity and supply

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Chapter 5 — Publisher rights and use](05-publisher-rights-and-use.md) · [Contents](README.md) · [Chapter 7 — Value and royalty clearing →](07-value-and-royalty-clearing.md)

<a id="page-129"></a>

## Scarcity / specify the constrained resource

<sub>[PDF page 129](wwaa-master-specification-v5.6.1.pdf#page=139) · section key `scarcity_scope`</sub>

An access protocol can limit authorized grants within a declared system. It cannot make already disclosed information physically uncopyable.

WWAP-SCARCITY/1.0 is a proposed WWAP profile for finite disclosure editions and contractual access rights. Some information loses economic utility as more actors learn or act on it; that is different from consuming a physical object. A shared mechanism is useful only after the constrained resource and enforcement coverage are explicit. \[[203](references.md#ref-203)\]

| SCA-001 / regime | What is counted and what remains separate |
| --- | --- |
| OPEN / public | No finite edition counter. An ordinary quote may still charge for service, verification or a licensed delivery. Public availability does not automatically erase upstream rights. |
| CUMULATIVE_DISCLOSURES | Count accepted recipient grants during the protected period. Committed issuance never becomes a fresh slot after refund, revocation or deletion. |
| CONCURRENT_RIGHTS | Count simultaneously active rights under explicit revocation/transfer rules. This is not a promise that only K recipients have ever learned the material. |
| Exclusive field of use | Count licensed legal entities and mutually compatible scopes. Verify the issuer's grant authority; a slot does not establish patent priority or eliminate competing research. |
| Physical / service capacity | Reference Commerce inventory, stay/ride intervals or Compute leases. Those owners reserve actual capacity; a knowledge edition does not reserve a room, vehicle, GPU or grid connection. |

WWAP owns pool allocation state and request admission. SPINE owns approved policy, provenance and checkpoint evidence. VOUCH owns monetary holds, capture, allocations and reconciliation. Routing can advertise availability hints; its EFIB and PCT cannot create a seat or widen a license.

> **REFERENCE RELEASE**
>
> Start with an online, single-authority pool of cumulative disclosure editions. Concurrent licenses, auctions and offline grants are separately enabled profiles. The chapter specifies behavior and qualification tests; no deployed throughput, no-leak or global no-oversale guarantee is claimed.

<a id="page-130"></a>

## One pool / one declared cap and coverage

<sub>[PDF page 130](wwaa-master-specification-v5.6.1.pdf#page=140) · section key `scarcity_policy`</sub>

A buyer tenant, branch, reseller endpoint or revised document name must not silently create another copy of the same promised supply.

| Requirement | Immutable agreement before the first offer |
| --- | --- |
| SCA-002 / global identity | Use (issuer_authority_id, pool_id) as the allocation key across tenants and channels. Bind family_id, target revision, subject scope, approved channels, issuing entities and audit coverage. Tenant identifiers scope access and journals, not independent copies of the cap. |
| SCA-003 / frozen rights | Bind cap kind, finite max_slots, protected interval, audience, purpose, field of use, issuer self-use, operator/auditor access, transfer/reuse rules, remedies and license digest. A sales cap is not automatically a cap on every person who saw the data. |
| SCA-004 / scheduled phases | HARD_FROZEN cannot enlarge supply. A preaccepted schedule may raise the cumulative phase cap or become OPEN at a declared time, subject to the original disclosure rights. Existing grants and unknown commitments remain counted. |

For the journalism example, phase caps 1 then 25 mean one initial grant followed by at most 24 additional grants, not 26. Preallocate a finite maximum of 25 valid positions; admission also enforces the current phase cap. A later OPEN phase ends the scheduled scarcity restriction prospectively. Old issuance records remain immutable; the transition does not create buyer-identity publication permission.

An anti-duplicate-sale covenant must cover materially equivalent revisions, related pools, affiliates and parallel channels within a defined subject and time scope. New family members require compatibility review and any consent required by existing grants. Exact hashes identify bytes; they cannot detect every renamed equivalent, independent discovery or undisclosed off-platform sale.

Changes to access rules, fees or evidence policy require a new approved policy revision and cannot retroactively dilute accepted terms. A scheduled change is already authorized only within its frozen conditions. Missing ownership, legal exclusivity or financial-domain authority remains a separate admission failure.

<a id="page-131"></a>

## Reserve, fund, issue / keep uncertainty occupied

<sub>[PDF page 131](wwaa-master-specification-v5.6.1.pdf#page=141) · section key `scarcity_allocate`</sub>

**Proposed v5.6.1 application** · [131a / Who may use the input?](06-information-scarcity-and-supply.md#page-131a)

A capacity reservation and a monetary authorization are distinct durable records. Their coordination follows the existing recovery contract.

| State / requirement | Permitted transition |
| --- | --- |
| AVAILABLE -&gt; HELD / SCA-005 | Claim the scoped request ID/digest, lock pool and principal counters, select the entire requested batch, calculate the immutable quote, and persist reservations plus outbox in one local transaction. |
| HELD -&gt; FUNDING_PENDING / SCA-006 | Accept only the exact unexpired quote. Persist the original VOUCH operation identity before dispatching any monetary effect. Bind asset identity/exponent, amount, payer, beneficiary terms and reservation. |
| FUNDING_PENDING -&gt; ISSUED | Stage the recoverable protected result or entitlement. Meet the chosen capture/credit condition, then durably commit allocation, slot state and delivery outbox before disclosure. A retry recovers these same objects. |
| UNKNOWN / SCA-007 | Lost payment, issuance or delivery responses retain the affected slots and funding encumbrances. Query the original authorities and operation IDs; do not buy again or infer failure from timeout. |
| Release or correction | An unaccepted hold may expire when no effect was initiated. A pending operation releases only after authoritative no-issuance/no-charge reconciliation or its accepted compensation. Committed cumulative issuance never returns to AVAILABLE. |

The reference implementation serializes admission on the pool row and uses bounded full-transaction retries. PostgreSQL SKIP LOCKED skips busy rows and can expose an incomplete view; it neither claims a slot by itself nor guarantees the lowest global index. A short or empty selection under contention is SUPPLY_BUSY until authoritative availability is established. \[[219](references.md#ref-219), [220](references.md#ref-220)\]

For m units, require exactly m selected positions and all principal/conflict limits, then update all or none. Price from the authoritative occupancy snapshot, not from the chosen slot number. No returned quote is valid before transaction commit; no network call remains inside a long SQL transaction.

If capture succeeded but issuance acknowledgment was lost, recovery finishes the same grant or follows its explicit remedy. A refund after issuance adjusts money; it cannot undo the recipient's knowledge. Separate databases and external rails do not share this SQL atomicity.

For replacement, reconcile the original capacity command and every delegated allotment. An expired offer alone cannot restore inventory that may already have been consumed. See CLS-010–012.

---

<a id="page-131a"></a>

## Who may use the input?

<sub>Proposed v5.6.1 · Chapters 1 to 6 · [Folio 131a](wwaa-master-specification-v5.6.1.pdf#page=142) · section key `v561_131a`</sub>

### CORE-101 applications / discovery to allocation

Each rule applies when its transition is enabled. The named effect owner checks the related appendix record at the point of use.

### 1 and 4 / Discovery to request, Appendices A to C

The submitting broker MUST validate the selected endpoint, authority, recipient, operation scope and quote against the current mandate before release. Rebind or refuse a changed destination. Preserve an answer receipt only for its declared response. It cannot authorize a new request.

### 2 and 3 / Provenance to remedy, Appendix L

Use the SPINE admission rule at 102a and the withdrawal rule at 105a. The claim owner MUST bind evidence to the precise revision, occurrence and remedy power. A match alone cannot decide authorship or impose forfeiture. After a correction, retain the disposition and notify dependent users within scope.

### 5 / Grant to egress, Appendix Q

The disclosing owner MUST intersect purpose, term, audience and dependency permissions at egress. If a dependency is withdrawn after proposal, suppress unauthorized material. A narrower substitute that changes a critical term needs fresh acceptance. Reconcile prior use under its effective grant.

### 6 / Invitation to allocation, Appendix R

The supply owner MUST serialize the capacity decrement with issuance or reserve disjoint capacity before delegation. Race the last entitlement across two replicas, lose the winner's reply and retry. Require one allocation or an unresolved reservation until the original authority reconciles it.

Related folios · [96](01-concept-and-architecture.md#page-96) · [117](04-exchange-and-assurance.md#page-117) · [113](03-origin-evidence-and-attribution.md#page-113) · [125](05-publisher-rights-and-use.md#page-125) · [131](06-information-scarcity-and-supply.md#page-131) · [514](appendices-a-g-concrete-contracts.md#page-514) · [515](appendices-a-g-concrete-contracts.md#page-515) · [516](appendices-a-g-concrete-contracts.md#page-516) · [538](appendix-l-origin-evidence-contracts.md#page-538) · [565](appendix-q-rights-contracts.md#page-565) · [568](appendix-r-scarcity-contracts.md#page-568)

<a id="page-132"></a>

## Partitions / delegate disjoint capacity only

<sub>[PDF page 132](wwaa-master-specification-v5.6.1.pdf#page=143) · section key `scarcity_partition`</sub>

Offline availability consumes capacity in advance. An expired certificate does not establish that a disconnected issuer never used it.

| SCA-008 / authority mode | Conservation and recovery rule |
| --- | --- |
| Online reference profile | One fenced pool writer or an explicitly consistent authority decides every grant. All tenants and branches consult that authority. Independent caches cannot each spend the displayed remaining count. |
| Offline extension | A signed delegation pins exact disjoint slot IDs, pool/policy/phase, branch identity, allowed audience, validity and spend authority. The parent first marks those slots OFFLINE_ALLOCATED and unavailable elsewhere. |
| Return and reconciliation | Reclaim only confirmed unused slots after reconciling the branch journal and accepted effects. Unknown slots stay encumbered after expiry. Refusing new work at a deadline does not reverse earlier authorized work. |
| SCA-009 / fencing and restore | Use durable monotonic fencing at every online write/effect boundary. Prevent writable snapshot clones from issuing the same range; a restored writer must recover the authoritative fence and ledger before service. |

The simple occupancy identity is issued + encumbered + available = active finite capacity, with disjoint categories. Encumbered includes accepted pending work, UNKNOWN operations, auction inventory and offline allocations. A branch's own issuance is a subdivision of its allocated range, not an additional global debit. Reconciliation moves the parent's categories without counting the same slot twice.

Online fencing cannot revoke a genuinely disconnected credential after it has already authorized disclosure. Offline scarcity therefore requires a non-cloning authority model and an explicit reconciliation/loss policy; signatures alone do not provide that model. Offline monetary spending independently needs VOUCH's bounded delegated asset budget and accepted finality profile.

> **AVAILABILITY TRADEOFF**
>
> A hard shared cap requires coordination or preallocated rights. Under partition, deny new allocation when neither is available. A remaining_unreserved_slots field is an advisory snapshot with an observation time, never a reusable authorization.

<a id="page-133"></a>

## Price / bounded marginal offers and paid options

<sub>[PDF page 133](wwaa-master-specification-v5.6.1.pdf#page=144) · section key `scarcity_price`</sub>

Depletion changes future offers. It neither reprices an accepted quote nor creates a reserve-backed redemption promise.

**SCA-010 / DETERMINISTIC PRICE PROFILE, NOT MODEL AUTHORITY**

```
u = (issued + encumbered) / K       # active finite phase; K > 0
raw = B*M*(1+kappa*q**alpha)*(1+lambda*s**beta)
raw *= (1-rho*u)**(-eta) * exp(-delta*tau)
U = round_grid(clamp(raw - discount, floor, ceiling))
# tau = max(0, now - price_epoch) / time_scale
# time_scale > 0; B >= 0; 0 <= floor <= ceiling
# 0 <= u <= 1; 0 <= rho <= rho_max < 1; eta, delta >= 0
# Reject unavailable supply before quoting; OPEN disables depletion.
```

Keep q, s, M and time inputs bounded and dimensionless; pin numerical precision, rounding order and overflow behavior. Floor and ceiling are on the money grid. A rational or tabulated profile is simpler to reproduce than unconstrained floating exponentiation. With rho below one, the depletion factor remains finite at u = 1. The capacity gate stops sale there; this curve does not prove efficient rationing or highest-value allocation.

| Exact fixture / fiat:USD exponent 6 | Marginal gross price |
| --- | --- |
| K = 4; B = $10; rho = 1/2; eta = 1; other factors = 1 | At u = 0, 1/4, 1/2, 3/4 |
| Round each unit half-up to integer micro-USD | 10000000; 11428571; 13333333; 16000000 |
| First two seats, one atomic batch | 21428571 units, rather than two first-seat prices |

SCA-011: an option fee needs separately accepted service, expiry, refund exceptions and beneficiary terms. If a $2 fee is credited against a $10 purchase, the remaining payment is $8 and total consideration is $10. Hold its branch-dependent allocation until exercise/expiry, or identify the provider-funded credit; the same $2 cannot fund two allocations.

A hold-count limit, a unit cap per enrolled organization and a rate budget are separate controls. A trust score is neither a payment authorization nor proof of an independent buyer. A posted depletion tariff is not a financial bonding curve unless a separately funded redemption contract actually exists.

<a id="page-134"></a>

## Auctions / a complete unit-demand rule

<sub>[PDF page 134](wwaa-master-specification-v5.6.1.pdf#page=145) · section key `scarcity_auction`</sub>

The reference batch mechanism commits supply, eligible bids, pricing and recovery before anyone bids.

SCA-012: reserve K named positions for the auction. Each enrolled organization may submit one funded unit-demand bid. Its signed mandate binds auction/terms, rights, maximum price, funding operation, deadline and award rule. Reject multiunit and all-or-none bundles; they need a separate solver contract. Bids reserve money, not capacity. Awards transfer auction inventory to winning reservations without another capacity debit. Funding remains reserved through recovery.

**PROPOSED HIGHEST-REJECTED-BID UNIFORM PRICE**

```
valid = funded, eligible bids received before the fixed deadline
valid = bids with max_price >= reserve_price
order = descending max_price; ties by frozen enrolled-member order
winners = first min(K, len(valid))
price = max(reserve_price, highest rejected valid bid)
        if len(valid) > K else reserve_price
# Each winner pays price once; price <= its accepted maximum.
# Freeze input digest, awards, price and funding-operation bindings.
```

Example: K = 3, reserve $6; funded bids A $12, B $10, C $8, D $8, with C preceding D in the frozen tie order. A/B/C each pay $8: $24 captured from $38 held, releasing $14. With only A and B, each pays the $6 reserve: $12 captured and $10 released. Below-reserve, late, missing or unfunded bids are ineligible; unknown funding still requires monetary reconciliation.

Publish an acknowledged bid-version/cutoff rule, cancellation/replacement rule and auditable eligible-set digest. The simple sealed profile hides bids from peers but trusts the operator and funding authority; it is not cryptographic bid privacy. A missing valid bid is a contestable omission, not something one Merkle inclusion path disproves.

Freeze the price after award. Do not reprice other winners when one payment becomes uncertain; retain the affected seat and reconcile. Confirmed unused supply can enter a new auction. Treasury uniform auctions use their own accepted-rate and proration rules; this proposed rule is different. Multiunit uniform auctions can exhibit strategic demand reduction, so no unconditional truthfulness or efficiency claim is made. \[[222](references.md#ref-222), [223](references.md#ref-223)\]

<a id="page-135"></a>

## Edition evidence / prove the stated predicate

<sub>[PDF page 135](wwaa-master-specification-v5.6.1.pdf#page=146) · section key `scarcity_proof`</sub>

Separate a mutable allocation map from an append-only issuance history and from the claim that every sale was disclosed.

| SCA-013 / evidence | What a verifier can establish |
| --- | --- |
| Binary edition proof | For a declared K, verify slot_index &lt; K, exact pool/policy binding, typed leaf and a path to the signed map root. K = 5 uses width 8, arity 2 and depth 3: three sibling hashes, not tree_arity = 5. |
| Full state / transition audit | Verify every valid slot and fixed padding leaf, approved state transitions, cumulative issuance and delegations. A single buyer path does not inspect every padding leaf or prove a global cardinality bound. |
| Append-only event history | Bind map versions to issuance/recovery events, a continuous logical sequence and the existing checkpoint identity. Monitor consistency and compare views under an explicit witness policy. |
| Coverage claim | Specify participating channels, entities, revisions and audit access. Even a valid complete log cannot prove that no secret external log, affiliate pool or plaintext sale exists. |

RFC 9162 distinguishes Merkle inclusion from consistency auditing; its CT protocol is a precedent, not this edition-map wire format. Witnesses need comparable observations to detect conflicting views. Key rotation and branch names do not erase the continuous issuer/log identity. Two receipts are contradictory only if their authoritative coordinates and rights are actually incompatible; retry, phase change or an allowed transfer is not automatically fraud. \[[224](references.md#ref-224)\]

Hash the allocation commit before constructing its proof. That commit excludes derived proofs, checkpoint signatures and the final receipt digest, avoiding a circular dependency. The signed answer/receipt then binds the allocation digest and checkpoint. Appendix R defines canonical leaf and padding inputs.

For K = 5, sibling hashes alone occupy 96 raw bytes. Leaf data, encoding, signatures and enclosing checkpoint proofs add size, so no universal sub-1 KB envelope claim follows. Random beneficiary commitments reduce direct disclosure; counts, timing and payments can still correlate buyers. A proven inconsistency enters the agreed breach process; damages depend on authority, adjudication and funded remedies.

<a id="page-136"></a>

## Recipients / embargo, royalties and later evaluation

<sub>[PDF page 136](wwaa-master-specification-v5.6.1.pdf#page=147) · section key `scarcity_rights`</sub>

A finite seat is a scoped grant. It does not silently authorize redistribution, training, public provenance or a new royalty policy.

| SCA-014 / boundary | Required behavior |
| --- | --- |
| Ingress and derivation | Map the agreed compartment and rights to local capabilities, audience, purpose, retention and export rules. Derived Notes and summaries inherit applicable restrictions; no public synopsis or cached PCT reuse without an authorized release. |
| Embargo and retention | An approved schedule may permit later public content release; it does not override vendor restrictions, confidential buyer identity or independent deletion obligations. Validate the release conditions before publication. |
| Premium and royalty allocation | Apply the accepted tariff to actual funded consideration. Knowledge 70/28/2, compute 95/3/2 and optional Commons 70/28/1/1 remain distinct profiles. Scarcity adds no automatic second fee or royalty entitlement. |
| Fingerprints and remedies | Approved harmless variation can support an investigation. Preserve the common semantic digest and per-delivery digest; do not alter scientific or decision-relevant facts. Correlation alone cannot identify the exclusive leaker. |

Plaintext received by a buyer can be copied outside cooperating software. Local quarantine constrains compliant WWAAA/route behavior, not every device, screenshot, publisher insider or colluding recipient. A leak finding therefore needs provenance, alternative-explanation review and the agreed dispute process; it cannot automatically slash a buyer's funds.

SCA-015: distinguish immediately testable assertions from horizon forecasts and contractual exclusivity breaches. A forecast miss is not cryptographic fraud. Outcome-based payments use the separate FINANCE-EVAL or domain contract, finite reserved funds and an agreed oracle/dispute path; a rating change cannot authorize an unagreed debit.

A later commitment opening with trustworthy time evidence can establish that specified bytes existed by an observed time, not when the insight was discovered, its authorship or its accuracy. RFC 3161 explicitly addresses existence before a time. A track record also needs declared coverage, missing forecasts and a fixed scoring rule; opening selected winners is insufficient. \[[225](references.md#ref-225)\]

<a id="page-137"></a>

## Build and qualify / enforce before advertising

<sub>[PDF page 137](wwaa-master-specification-v5.6.1.pdf#page=148) · section key `scarcity_build`</sub>

Keep the first implementation small enough that every issuance path shares one cap authority and one auditable recovery model.

| Required record / owner | Minimum responsibility |
| --- | --- |
| WWAP pool, phase and family | Global identity; immutable policy and coverage; active phase; fenced authority; activation audit of all slot rows. |
| WWAP hold, hold_slot and principal limit | Exact batch membership, buyer/conflict scope, request digest, state, version and deadlines; bounded counters and active-hold uniqueness. |
| WWAP allocation and attempt journal | Immutable issuance commit, staged result/entitlement, original funding operation, delivery attempts and idempotent recovery. |
| VOUCH monetary bindings | Existing per-asset holds, journal allocations, compensation links and outbox. No shadow balance derived from remaining slots or bid face values. |
| SPINE evidence and approved release | Policy/receipt bindings, event log/checkpoints, witness observations, controlled disclosures and breach evidence. |

SCA-016: activate a finite pool only after exactly K unique valid rows exist, all index bounds match the frozen cap, and no duplicate authoritative pool is active. Row checks cannot read arbitrary parent state; Appendix R uses a composite foreign key for the copied cap and a transactional activation audit. Locking and restricted mutation paths must preserve it after activation. \[[221](references.md#ref-221)\]

SCA-017: qualify the last-seat race, all-or-none batches, changed-body retries, phase-boundary admission, lost capture/issuance responses, refunds after disclosure, restores/clones, branch returns, omitted bids and contradictory log views. Require no duplicate issuance, conserved per-asset money and recoverable UNKNOWN state. Reference arithmetic and binary inclusion fixtures pass; these do not substitute for database, signature, policy-admission or failure-injection tests.

> **SCA-018 / RELEASE GATES**
>
> Ship OPEN and online fixed-cap allocation first. Enable bounded depletion pricing after reproducibility tests; enable auctions after funding and omission tests; enable offline delegation only after authority and restoration tests. Measure contention, retry rate, stale availability, recovery age and disclosure leakage against declared workload budgets. No thousands-of-callers performance claim is assumed.

[← Chapter 5 — Publisher rights and use](05-publisher-rights-and-use.md) · [Contents](README.md) · [Chapter 7 — Value and royalty clearing →](07-value-and-royalty-clearing.md)
