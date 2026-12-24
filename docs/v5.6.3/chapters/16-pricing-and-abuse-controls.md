---

# Chapter 16 — Pricing and abuse controls

[← Chapter 15 — Economic models and examples](15-economic-models-and-examples.md#page-220) · [Contents](README.md#contents) · [Chapter 17 — Trust and outcome evidence →](17-trust-and-outcome-evidence.md#page-237)

<a id="page-231"></a>

## WWAP-PRICE: governed pricing

<sub>[PDF page 231](../wwaa-master-specification-v5.6.3.pdf#page=281) · section key `pricing`</sub>

Price the permitted use of expertise while keeping strategic control outside the model's discretion.

<a id="figure-15"></a>

**[View figure in the PDF](../wwaa-master-specification-v5.6.3.pdf#page=281)** · Figure 15. WWAP-PRICE is a quotation and consumption-control extension joining SPINE policy, WWAP access and VOUCH clearing.

Publishers may offer free, subscription, per-use, wholesale, finite-edition, auction or outcome-conditioned terms. WWAP-PRICE implements the chosen permitted mechanism, including declared costs, taxes and beneficiaries. SCARCITY adds supply state where selected. A score or market label cannot create a charge. \[[30](references.md#ref-30)\] \[[203](references.md#ref-203)\]

Activate versioned tariff configuration in State. Invariants enforce bounds, allowed units, accepted upstream rights, free eligibility, quote lifetime and funded subsidy rules. Owners may change future offers under governed activation; accepted contracts retain their terms and modification authority.

An agent can recommend cohort classification, forecast demand or explain a quote. A deterministic evaluator computes payable units, and a restricted signer independently checks the result. External prompts and uncertain classifiers cannot bypass the hard limits. Separating State from Episodes helps, but the signer and write-path checks provide the enforcement.

> **AUTONOMY WITH A BOUND**
>
> The pricing agent may optimize within an approved policy. It cannot mint a new free tier, spend an unfunded subsidy, invent upstream rights or charge beyond the client's accepted maximum.

<a id="page-232"></a>

## A dimensionally sound tariff

<sub>[PDF page 232](../wwaa-master-specification-v5.6.3.pdf#page=282) · section key `tariff`</sub>

This extraction-pressure tariff is one selectable policy; other use cases can select fixed, subscription, scarcity or auction terms.

**PROPOSED MARGINAL QUOTE FUNCTION**

```
q = (consumed_units_30d + unconsumed_reserved_units) / Q0
s = bounded_semantic_sweep_feature       # 0 <= s <= 1
U = B * M * (1 + kappa*q**alpha)
          * (1 + lambda*s**beta) - R_discount
P = clamp(round_policy(U), grid_floor, grid_cap)
```

| Parameter | Meaning and constraint |
| --- | --- |
| B / M | Service base price and bounded multiplier for accepted purpose, rights, resource and supported risk terms. Equal terms/evidence receive equal treatment, independent of biology, employer or wealth. |
| Q0 / q | Reference volume and dimensionless rolling consumption, including live reservations. |
| s | Versioned semantic coverage/rate signal, never a direct proof of intent. |
| alpha / beta | Exponents above one in the uncapped tariff; the full capped policy is not globally convex. |
| R_discount | A true tariff discount permitted by upstream terms. Funded credits are tender applied separately. |
| floor / cap | Applicable policy bounds in the same asset and precision; enforced after rounding. |

The power law is superlinear polynomial growth, not exponential growth. Its effect depends on calibration, extraction value and reliable grouping. A true discount reduces the royalty base. Funded credit instead pays part of it: G = caller funding + sponsor subsidy + funded credit debit. Do not subtract the same credit twice.

Free eligibility is a separate entitlement branch, not an assumption that M approaches zero. If creator contracts require an absolute minimum payment, debit a funded subsidy account or use a license that permits zero-price access. A 28% share of a zero base is zero; it does not create a creator guarantee.

Reserve a bounded usage interval atomically. Transfer reservations into consumption as service is delivered, including free and credit-funded calls, independently of payment finality. Sum marginal prices across a batch; do not give every unit the initial low-volume price.

<a id="page-233"></a>

## Quotes, cohorts and concurrency

<sub>[PDF page 233](../wwaa-master-specification-v5.6.3.pdf#page=283) · section key `quote_control`</sub>

**Proposed v5.6.1 application** · [233a / Bound evidence, budgets and price](#page-233a)

A valid signed quote is a bounded offer with a stable lifecycle, not an open-ended debit instruction.

| Cohort policy | Available treatment | Qualification |
| --- | --- | --- |
| Bounded base allowance | Small funded allowance or low fixed service tariff. | Same declared unit/evidence rules for humans and agents; no biometric privilege. |
| Contracted reciprocal service | Agreed tariff or earned service credit. | Verify delivered obligations and actual contract; membership alone is not quality. |
| Application service | Metered service with scoped rights. | Accepted usage, resource demand, budget and license; organization identity alone earns no premium. |
| Bulk / model-development use | Negotiated volume license, deposit or capped tariff. | Declared purpose plus assessed risk; classification can be reviewed. |
| Unproven service/usage history | Bounded trial, review or a conservative obligation limit. | Retain uncertainty; fresh keys do not reset usage or confer a free identity allowance. |

A quote binds request/usage-intent digests, issuer/caller, pricing/features, exact license, royalty policy, asset, amount, quantity, expiry and settlement condition. When enabled, bind scarcity_binding and evaluation_descriptor_digest. Reserve allowance, subsidy, exposure and relevant supply with separate money/capacity states.

Accept once under the original operation key. Reclassification affects future offers. Cancellation follows accepted terms; release a hold only after authoritative no-effect or completed compensation. Uncertain issuance stays encumbered, and a committed cumulative seat is not reusable after refund. Check same-asset max_total before acceptance.

Pin rights and maximum obligations before acceptance. Bind final dependencies and feasible allocation before capture/release; changed rights or excess cost require a new offer. An option/deposit is a separately accepted charge credited once under its terms; requesting an ordinary quote does not authorize it.

HTTP 402 can carry LICENSE_REQUIRED plus a signed application quote, but HTTP itself does not define a payment negotiation scheme. The extension must specify it. \[[10](references.md#ref-10)\]

The guest may already have signed a binding action. A shorter acceptance period limits new acceptance. It cannot decide what happened before that period ended. See Chapter 40.

---

<a id="page-233a"></a>

## Bound evidence, budgets and price

<sub>Proposed v5.6.1 · Chapters 12 to 16 · [Folio 233a](../wwaa-master-specification-v5.6.3.pdf#page=284) · section key `v561_233a`</sub>

### CORE-101 applications / changing trust boundaries

### 12 / Enclave payout, Appendix AA

Before internal distribution, the ledger MUST preserve external payables, reserve duties and accepted restrictions across policy changes. An internal score can choose an eligible allocation only within remaining authority. Restore the same priority schedule after a crash.

### 13 / Border handoff, Appendix AB

The border owner MUST bind local and remote reservation identities, expiry conditions and liability for work in transit. Reconcile a missing acknowledgement with the remote authority. A gateway restart cannot release funds or resend a potentially mutating instruction by lookup.

### 14 / Portable evidence, Appendices AC to AG

The consumer MUST verify issuance, applicable history, scope, status and disclosure authority before relying on a portable result. Keep the witness delivery decision separate from admission, underwriting and payment. At a history gap, suspend affected reliance, request the missing chain and preserve earned claims.

### 15 / Projection to policy, Appendix J

The policy owner MUST distinguish observed assets and obligations from projected stocks, prices and adoption. Re-run changed assumptions before treating a forecast as decision support. A model output creates no spendable reserve.

### 16 / Price to acceptance, Appendix B

The accepting authority MUST bind the final terms, fee policy, quantity and quote validity. A delayed selection cannot silently take a new price. If earlier acceptance might already have committed, reconcile that operation before admitting a replacement.

Related folios · [185](12-sovereign-enterprise-enclaves.md#page-185) · [192](13-border-duties-and-recovery.md#page-192) · [210](14-portable-execution-evidence.md#page-210) · [213](14-portable-execution-evidence.md#page-213) · [221](15-economic-models-and-examples.md#page-221) · [233](#page-233) · [532](appendix-j-commons-and-interoperability-contracts.md#page-532) · [593](appendix-aa-enclave-policy-contracts.md#page-593) · [596](appendix-ab-border-contracts.md#page-596) · [598](appendix-ac-portable-execution-contracts.md#page-598) · [601](appendix-ad-portable-receipt-lifecycle.md#page-601) · [603](appendix-ae-zk-per-verification-and-privacy.md#page-603) · [605](appendix-af-portable-metrics-and-underwriting.md#page-605) · [607](appendix-ag-portable-receipt-integration.md#page-607)

<a id="page-233b"></a>

## Define the service before its price

**Chapter 16  /  Price measurement** · [Folio 233b](../wwaa-master-specification-v5.6.3.pdf#page=285) · v5.6.2 review

**The Standard Verification Unit, SVU-REF/0, is a proposed benchmark for one complete verification round. The 12 KNC reference is a hypothesis to test with matched external transactions.**

### What must match

LIQ-013   Freeze task family, input and output limits, evidence corpus version, citation-check procedure, challenge rule, latency band, region, privacy tier, failure policy and quality threshold. Specify eight assigned slots with commit and reveal deadlines, distinct eligible operators, required valid reveals and a deterministic adjudication rule.

For the strict benchmark require eight valid independent reveals, a pinned agreement rule and a passing citation audit for inclusion. Separately publish incomplete runs, discrepancies, operator overlap and acceptance rates to expose selection bias. This stricter sampling criterion cannot alter the operational success rule.

### Construct a reproducible price

LIQ-014   Count the actual all-in retained unit price for the matched service in KNC. Include mandatory fees once, report optional add-ons separately and exclude unrelated bundle value. Deduct eligible discounts and reversals. Use a fixed prior-period basket if extending beyond one class. Version substitutions and publish overlap results. [R18, R19, R24]

Use a capped-weight median with predeclared group limits and stable tie order. Publish trade count, unique control groups, spread, tail prices, quality failures and missing coverage. The buyer, provider and venue dimensions each need concentration checks.

### No independent price

A posted 10 KNC tariff, a 12 KNC simulator, sponsor-paid demand, thin books, binding price floors or ceilings, and copied internal prices cannot establish an independent market level. Report UNKNOWN when the remaining sample cannot meet policy.

> Price and quantity often move together for more than one reason. Compare power, hardware and wait costs, external bids and rejected requests before assigning a monetary cause. [R20]

[Economic review index](README.md#liquidity) · [Next insert 279b](21-cooperative-compute.md#page-279b)

---

<a id="page-234"></a>

## Worked pricing and aggregation

<sub>[PDF page 234](../wwaa-master-specification-v5.6.3.pdf#page=286) · section key `pricing_example`</sub>

A transparent example exposes what the tariff accomplishes and where its deterrence claim stops.

Assume B = USD 0.01, Q0 = 1,000 consultations, kappa = 0.5, lambda = 3, alpha = beta = 2, R = 0, a USD 0.0005 floor and USD 5 cap. Round to integer micro-USD. These parameters are a design illustration and have not been fitted to observed traffic. M=3 reflects the selected bulk-use terms, not corporate identity.

| Request | Inputs | Computed unit price |
| --- | --- | --- |
| Small bounded request | M=1; Q=50; s=0.10 | USD 0.010313 before any separately funded free allowance. |
| Normal app request | M=1; Q=400; s=0.20 | USD 0.012096. |
| High-volume broad use | M=3; Q=10,000; s=0.80 | USD 4.467600. |
| Beyond the cap | Any larger raw value above USD 5 | Offer USD 5 only if policy permits; otherwise require a negotiated license. |

### What funding aggregation can prove economically

If all related wallets are correctly mapped to one consumption group, splitting a workload produces the same group-volume trajectory as sending it from one consolidated account under identical terms. The convex inequality compares grouped billing with incorrectly independent cheap buckets. It does not prove that wallet splitting costs strictly more than honest consolidated use.

A bulk-service contract can deliberately make declared bulk use cheaper than the uncontracted capped tariff, in exchange for a minimum commitment, specified rights and predictable capacity. That incentive is a business-policy choice. It should be measured against user conversion, false positives and extraction yield.

> **MEASUREMENT PLAN**
>
> Compare useful legitimate outcomes per dollar, false bulk classifications, appeals overturned, subsidy cost and extractable protected facts per adversarial dollar. Revenue during an attack is not evidence that the attack was prevented.

<a id="page-235"></a>

## Funding and sweep signals

<sub>[PDF page 235](../wwaa-master-specification-v5.6.3.pdf#page=287) · section key `signals`</sub>

Use observable evidence with confidence and scope. Neither a payment path nor a broad query identifies intent perfectly.

### Funding groups

Group hard limits through actual shared contracts, sponsor budgets and admitted control evidence. Funding-flow analysis is a separate uncertain observation. Exchanges, liquidity pools, insurers and synchronized jobs can connect independent parties; opaque rails can hide related ones. It cannot establish universal ownership or impose automatic cluster penalties. \[[32](references.md#ref-32)\]

Record evidence type, confidence, time window, chain coverage, exclusions and reviewer decisions. A stablecoin transfer may be observable; a fiat reimbursement, private transfer or unrelated sponsor may not be. The same price service must work with a private SQL ledger, so it cannot require omniscient public funding ancestry.

### Semantic sweep features

A conventional sparse Merkle tree places keys by cryptographic derivation; adjacent leaves are not automatically related topics. Use a separate versioned taxonomy or semantic clustering model. Measure unique topic coverage, query novelty, rate, repetition, requested output detail and breadth over a defined window. The commitment authenticates the feature model version; it does not supply its semantics.

**FEATURE SKETCH / REQUIRES CALIBRATION**

```
H = -sum(p_i * log(p_i)) / log(K)  # K > 1
coverage = distinct_topics_seen / eligible_topics
s = clamp(f(H, coverage, novelty, rate), 0, 1)
```

A legitimate literature review may be broad; a patient extractor may ask localized questions. Require corroborating evidence and offer lower-disclosure answers, review or a bulk license before punitive action. Publish reason categories without revealing sensitive detection details or another customer's funding and usage history.

Query/evidence retention stays scoped. A prohibited release cannot be bought at a high price. Shannon entropy, semantic novelty, a random wrapper or an inferred cluster is not evidence of useful service or culpability; investigate the relevant accepted obligation.

<a id="page-236"></a>

## Abuse reports, bounties and watermarks

<sub>[PDF page 236](../wwaa-master-specification-v5.6.3.pdf#page=288) · section key `abuse`</sub>

Keep evidence collection, protective action and financial adjudication separate.

Authenticated users or explicitly delegated Sentinels may report scoped evidence under ACL. Bind the affected operation, alleged rule, reporter authority and source observations. Validation, review, appeal and funded remedies are separate steps; a score, losing complaint or uncorroborated anomaly cannot automatically create liability or forfeit collateral.

WebAuthn/DPoP authenticate a key or credential under their actual profiles, not globally unique humanity or economic independence. No biological base tier is granted. Sponsor/proxy use and manufactured activity remain possible; apply bounded resource and contract rules without pretending identity attestations eliminate them. \[[12](references.md#ref-12), [31](references.md#ref-31)\]

| Stage | Proposed behavior |
| --- | --- |
| Intake and containment | Verify report integrity; preserve evidence; suspend a narrowly affected grant when warranted. |
| Review and challenge | Identify the alleged rule, responsible principal, relevant accepted terms and actual posted bond. |
| Decision | Use a pre-agreed evidence standard, conflict checks and appeal process; record a signed outcome. |
| Payout | Pay only from a funded pool or recoverable bond, with a capped aggregate award across reporters. |

A 40% bounty is a configurable allocation, not a source of money. If a USD 10,000 recoverable bond funds a USD 4,000 award, only USD 6,000 remains for any further distribution. Applying 70/28/2 to that remainder yields USD 4,200 / 1,680 / 120. Paying all percentages against the original pot would over-allocate it.

Watermarks may supply statistical evidence under a measured detector. They do not automatically establish prohibited training or liability. Keep fingerprints in nonsemantic metadata or validated harmless text variation; do not alter scientific constants, precision or factual content. Research documents detection conditions and practical spoofing/removal against tested schemes. \[[33](references.md#ref-33), [34](references.md#ref-34)\]

This design makes no automatic statutory-damages claim. Consumer misuse is handled through a consumer-grant or bond process; it should not be mislabeled as publisher equivocation.

[← Chapter 15 — Economic models and examples](15-economic-models-and-examples.md#page-220) · [Contents](README.md#contents) · [Chapter 17 — Trust and outcome evidence →](17-trust-and-outcome-evidence.md#page-237)

