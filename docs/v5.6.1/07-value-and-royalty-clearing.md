# Chapter 7 — Value and royalty clearing

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Chapter 6 — Information scarcity and supply](06-information-scarcity-and-supply.md) · [Contents](README.md) · [Chapter 8 — Multilateral obligation clearing →](08-multilateral-obligation-clearing.md)

<a id="page-138"></a>

## VOUCH: one interface, explicit finality

<sub>[PDF page 138](wwaa-master-specification-v5.6.1.pdf#page=149) · section key `clearing`</sub>

Normalize the accounting contract while preserving the trust and reversal properties of each rail.

| Rail profile | Acceptance basis | Residual obligation |
| --- | --- | --- |
| SQL quota / mutual credit | Committed balanced posting and available spendable budget. | Trust the issuer, durability policy and administrator controls. Credits are not automatically cash. |
| Enterprise invoice / PO | Approved entitlement and a contractual credit limit. | A receivable is not a paid-consumption receipt; collection and default remain visible. |
| Fiat prepaid / processor | Funded balance or a specified provider state. | Refunds, disputes, payout delays and reserves remain relevant. |
| Stablecoin / chain asset | Exact network, asset, recipient, amount and chosen finality condition. | Distinguish inclusion, sequencer acceptance and finality; reconcile chain events. |
| Lightning / L402 | Verified invoice-payment evidence under an entitlement profile. | Routing failure, custody and application consumption accounting are separate concerns. |

Ethereum finality is distinct from ordinary inclusion. Validium adds an off-chain data-availability assumption; it should not be presented as interchangeable with every rollup. A driver advertises exactly which milestone it can verify. \[[24](references.md#ref-24), [25](references.md#ref-25)\]

The proposed millisecond and sub-cent figures are deployment aspirations, not universal rail guarantees. Measure local authorization, inference, payment acceptance, ledger commit and final payout separately. An answer can take seconds even when the local budget check takes milliseconds.

> **NO TOKEN REQUIREMENT**
>
> The first mesh can use a shared PostgreSQL ledger and finite organizational quotas. A zero-price consultation can also be valid; its receipt is labeled free or subsidized and is not silently counted as paid consumption.

<a id="page-139"></a>

## Payment lifecycle and recovery

<sub>[PDF page 139](wwaa-master-specification-v5.6.1.pdf#page=150) · section key `payment_lifecycle`</sub>

**Proposed v5.6.1 application** · [178a / Keep obligations distinct from postings](11-utilization-and-systemic-economics.md#page-178a) · [735a / Which payment instruction can still settle?](40-commerce-closure-and-replacement.md#page-735a) · [743a / A refund of six leaves a fee of two](40-commerce-closure-and-replacement.md#page-743a)

Preserve uncertainty when an external side effect may have happened but its response was lost.

<a id="figure-11"></a>

**[View figure in the PDF](wwaa-master-specification-v5.6.1.pdf#page=150)** · Figure 11. Simplified economic transitions. Receipt history is append-only; reversals do not overwrite earlier states.

Separate offer, earned service/use, funding reservation, allocation, capture, settlement, payout and adjustment. Labor task fees, ongoing state-bound shares, environmental service claims and refundable bonds have distinct earning/release conditions. A driver supports only its declared operations and finality. Care adds a finite program authorization and admitted service unit; recipient eligibility is separate from provider payment. Border funding and liability cover are also separate reservations.

After an uncertain provider call, set PAYMENT_UNKNOWN and reconcile the original operation; expiry does not release its backing. Chapter 39 binds funded horizons and an explicit shortfall response. Knowledge capture still requires durable RESULT_READY; compute requires its agreed meter/evidence and promised prefix. Bind dependencies before allocation; delivery and payment stay separate.

Callbacks enter a deduplicating inbox. State transitions must tolerate repeats and stale observations without regressing a reversed or newer state. Stripe documents duplicate and unordered webhook deliveries, illustrating why provider events need this treatment. \[[21](references.md#ref-21)\]

> **REPUTATION CONSEQUENCE**
>
> Information seats and physical capacity retain separate holds. A reversal may change receipt eligibility, but neither epistemic withdrawal nor a missed forecast automatically reverses a flat fee. Any outcome-dependent charge, refund or grant termination needs its accepted contract and authority.

Apply CLS-013–015 to the original financial operation. A current zero balance or empty inquiry cannot exclude a delayed instruction. Record the rail’s actual finality and any fees.

<a id="page-140"></a>

## Settlement driver and receipt contract

<sub>[PDF page 140](wwaa-master-specification-v5.6.1.pdf#page=151) · section key `driver`</sub>

A driver translates rail evidence into a typed economic observation; it does not authorize memory writes.

| Driver operation | Contract |
| --- | --- |
| capabilities() | Declare supported assets, precision, reservations, refunds, status lookup and finality models. |
| authorize() / reserve() | Create or return a durable bounded intent using the caller's stable idempotency key. |
| capture() / book() | Perform the economic effect once; return accepted, pending, rejected or unknown. |
| status() / reconcile() | Recover a provider outcome and compare against the local journal. |
| refund() / adjust() | Create a linked compensating event with its own unique operation key. |
| verify_evidence() | Check asset, network, recipient, amount, intent binding, uniqueness and policy-specific finality. |

The canonical VouchReceipt binds receipt ID and revision, issuer, caller, publisher, exchange and intent IDs, request and answer digests, quote/pricing/license digests, snapshot, allocation digest, amount/asset, rail, finality basis, status and timestamp. Sign the structured payload. Avoid ambiguous concatenation of untyped strings.

A driver signature is meaningful only if the observer trusts the driver's funding and verification authority. Preserve original asset and funding evidence. Let the observer compute comparable reputation weight using its own valuation policy; never trust an arbitrary driver-provided normalized score as universal truth.

The application keeps durable idempotency records for its own retention horizon, even if a provider prunes old keys. Stripe's idempotency interface is useful for retry safety, but provider retention does not replace the service's operation journal. \[[20](references.md#ref-20)\]

L402 carries a macaroon and payment preimage and can authorize reuse within an entitlement. Unique paid consumption therefore needs an additional allocation journal. Do not equate every reuse of a paid token with a new payment. \[[23](references.md#ref-23)\]

<a id="page-141"></a>

## Double-entry ledger execution

<sub>[PDF page 141](wwaa-master-specification-v5.6.1.pdf#page=152) · section key `ledger`</sub>

Conservation, spend authority and repeatable recovery matter more than the number of tables.

Use accounts, journal transactions, postings and a transactional outbox as the core. Production also needs holds, balances or validated balance projections, a consumption journal, operation deduplication, inbox events, payout liabilities, reconciliation and adjustment records. A four-table demonstration is not a complete payment service.

| Invariant | Enforcement |
| --- | --- |
| Balance per asset | At commit, every transaction has at least two postings and SUM(signed_units)=0 for each asset. |
| No unauthorized overspend | Lock affected budget/hold rows in a deterministic order and test spendable balance. |
| One logical effect | Unique tenant/principal/operation key plus a canonical request digest. |
| No cross-tenant posting | Composite keys and references include tenant_id and asset_id. |
| Historical integrity | Normal application roles cannot update or delete posted journal rows; adjustments are linked new transactions. |
| Recoverable publication | Write an outbox event in the same transaction as the postings. |

For a prepaid USD balance, a 15,000-micro-USD consultation moves consumer liability to publisher, creator and audit payable. An unresolved funded creator allocation can instead enter provenance suspense under the WWAAA claim profile (Appendix E.2-E.4). A preceding top-up records backing separately; internal FinOps quota uses its own noncash asset. KNC-Internal is a domain label, not proof that a quota unit is the external KNC instrument. Explicit asset IDs and obligations control.

Use a controlled posting routine with deferred aggregate validation. Row CHECK constraints alone cannot verify a sum over other rows. Deny direct journal DML to ordinary clients; enforce tenant context in the service and database roles. Database administrators remain trusted unless external witnesses or immutable exports expose their tampering.

> **ASSET IDENTITY**
>
> USD, USDC on one network, USDC on another network, satoshis and FinOps credits are different assets. Balance each separately. Exchange conversion creates explicit paired clearing entries and a quote, not a sum of incompatible units.

<a id="page-142"></a>

## Royalty conservation across lineage

<sub>[PDF page 142](wwaa-master-specification-v5.6.1.pdf#page=153) · section key `royalties`</sub>

**Proposed v5.6.1 application** · [93a / One consultation, several decisions](00-shared-contracts.md#page-93a) · [178a / Keep obligations distinct from postings](11-utilization-and-systemic-economics.md#page-178a)

The 70 / 28 / 2 split is a proposed policy template. Recursion redistributes a finite budget.

<a id="figure-12"></a>

**[View figure in the PDF](wwaa-master-specification-v5.6.1.pdf#page=153)** · Figure 12. The example allocation expressed in unambiguous integer units. The royalty base and fee responsibility must be fixed in the accepted quote.

The example knowledge tariff divides agreed G into 70% publisher, one total 28% upstream pool and 2% audit. New royalty accrual under the economic charter also needs eligible utilization_event_id/digest and accepted contribution/state rules. Bind feasible rights and floors; provenance, training labels or clock ticks create no automatic share.

For each upstream node receiving F, retain rF and forward (1-r)F using child weights summing to one. Leaves retain all. Reject cycles and missing terms; hold unresolved eligible value in named suspense. The WWAAA profile binds that value to immutable funding lots and beneficiary claims. Never restart a 28% charge against G at every hop.

| Beneficiary | Worked allocation in micro-USD |
| --- | --- |
| Publisher | 10,500 |
| Creator A | 2,520 received; retains 75% = 1,890 |
| Creator B | 1,680 |
| Creator C, upstream of A | 630 |
| Audit pool | 300 |
| Total retained / payable | 15,000 = USD 0.015000 |

Use deterministic integer largest-remainder allocation and stable ties. Keep current eligible use, earned payables, delayed payout and bond release distinct. Component replacement affects future qualifying contribution; it does not erase a historical liability. Accumulate small balances only under accepted payout terms. A care referral or bootstrap bonus cannot become a perpetual royalty on the recipient's earnings. An enclave preserves the agreed upstream amount before allocating its own eligible residual pool; it cannot mandate a new charge on every ancestor.

<a id="page-143"></a>

## Units, treasury and operating economics

<sub>[PDF page 143](wwaa-master-specification-v5.6.1.pdf#page=154) · section key `economics`</sub>

Common receipts do not erase conversion costs, funding risk or the cost of producing an answer.

**UNAMBIGUOUS MONETARY REPRESENTATION**

```
{"asset_id":"fiat:USD","exponent":6,"amount":"15000"}
value = 15000 * 10^-6 USD = USD 0.015000
```

The first source uses 1,500 USD_MICROCENT while describing USD 0.015. If microcent means one millionth of a cent, that integer equals USD 0.000015: a factor of 1,000 smaller. This blueprint uses integer strings with an explicit asset and exponent. Fifteen satoshis and ten FinOps credits are not automatically equivalent to USD 0.015. \[[1](references.md#ref-1)\]

Stripe documents a standard USD minimum charge of USD 0.50 and currency amount conventions. Meter fractional-cent consultations internally, then fund prepaid balances or aggregate invoices. A successful card transaction remains exposed to the applicable dispute process; a receipt must not label that risk as impossible. \[[19](references.md#ref-19), [22](references.md#ref-22)\]

### Cross-rail treasury is optional

Receive asset A, record the liability, obtain an expiring conversion quote, execute conversion, then pay asset B. Persist fees, spread, executor, liquidity source and failure policy. A preferred payout asset is an instruction to treasury, not a promise that liquidity always exists or that finality spans both rails.

| Illustrative 100,000 consultations | Amount before assigned costs |
| --- | --- |
| Gross at USD 0.015 each | USD 1,500 |
| Publisher / upstream / audit | USD 1,050 / USD 420 / USD 30 |
| Required margin calculation | Publisher share less inference, retrieval, verification, storage, support, fees, refunds, reserves and tax obligations. |

At these prices, fixed per-payment and per-proof costs can dominate. Measure cost per accepted answer and per useful promoted outcome. Revenue sharing is viable only if price, batching and service cost leave enough value for the publisher and its upstream contributors.

Commons and the economic models are optional; existing payables remain protected and core VOUCH needs no native asset. Eligible-use royalties, carrying charges, risk reserves and circularity deposits retain separate policies, units and backing. No allocation creates capital.

[← Chapter 6 — Information scarcity and supply](06-information-scarcity-and-supply.md) · [Contents](README.md) · [Chapter 8 — Multilateral obligation clearing →](08-multilateral-obligation-clearing.md)
