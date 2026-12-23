# Chapter 22 — Commerce and merchant evidence

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Chapter 21 — Cooperative compute](21-cooperative-compute.md) · [Contents](README.md) · [Chapter 23 — Labor and physical execution →](23-labor-and-physical-execution.md)

<a id="page-286"></a>

## Commerce / make the obligation explicit

<sub>[PDF page 286](wwaa-master-specification-v5.6.1.pdf#page=300) · section key `commerce_scope`</sub>

WWAP-COMMERCE and WWAP-LOGISTICS extend the shared architecture with contracts for physical items, services, transport and customer treatment.

The proposed WWAP-COMMERCE/1.0 and WWAP-LOGISTICS/1.0 families connect buyer-controlled shopping, item histories, barter, open logistics and portable merchant evidence. They specify the authorities and recovery paths physical trade requires. Deployment and interoperability remain to be demonstrated. \[[166](references.md#ref-166)\]

| Boundary | Authoritative meaning | What follows separately |
| --- | --- | --- |
| Discovery | A permitted candidate or capability was found. | Obtain an exact offer, verify the merchant and disclose only the next required information. |
| Commercial acceptance | Identified parties accepted a specified quote and terms. | Reserve inventory/capacity and obtain the required payment authority. |
| Payment / clearing | A rail or VOUCH journal reports its own monetary state. | Fulfillment, inspection, title transfer and remedies follow their accepted contract. |
| Custody observation | Named signers recorded a described handoff or measurement. | Resolve actual condition, latent damage, causation and liability under the evidence and terms. |
| SPINE admission / trust | A local policy admitted an Episode or derived an assessment. | Other observers retain their own evidence access, policies and decisions. |

COM-001: preserve these boundaries in records, APIs and user interfaces. A physical asset identifier names an item or lot; a currency asset identifier names a unit of account; a service line names an obligation. Do not encode possession, ownership, promised labor or insurance coverage as if they were interchangeable monetary balances.

Reuse the existing operation journal, signed envelopes, SPINE provenance, VOUCH money model and observer-relative trust. Add order, inventory, capacity, custody, return and claim contracts. A maker can offer a good directly, and a carrier can quote an eligible leg, without creating a new universal marketplace authority.

> **ECONOMIC TARGET, MEASURED IN OPERATION**
>
> Lower intermediation and better portability are objectives. Net seller retention depends on payment, routing, insurance, fulfillment, dispute, acquisition and operating costs. The design does not guarantee a 95–98% margin, eliminate theft or counterfeit goods, or make coordinated abuse uneconomic.

<a id="page-287"></a>

## Buyer intent / consent before exposure

<sub>[PDF page 287](wwaa-master-specification-v5.6.1.pdf#page=301) · section key `commerce_intent`</sub>

**Proposed v5.6.1 application** · [294a / Separate the booking from its effects](22-commerce-and-merchant-evidence.md#page-294a)

A shopping agent can search broadly while keeping an address, identity, budget and purchase authority narrowly scoped.

COM-002: create a versioned buyer mandate with the principal, purpose, permitted actions, recipients, spending limit, quantity limits, expiry and substitution rules. Searching for a walnut table within a region does not authorize a purchase, a public broadcast of the household's budget, or sharing an exact home address with every router.

| Action scope | Permitted effect | Additional gate |
| --- | --- | --- |
| Discover / read | Query approved catalogs or inspect a user-authorized session. | Choose coarse location and the minimum description needed for candidate discovery. |
| Request quote | Disclose the selected specification and necessary delivery constraints to named suppliers. | Approve recipient, purpose and retention; quotes cannot consume an unapproved monetary budget. |
| Reserve | Create a bounded stock or capacity hold under disclosed expiry and fees. | Require authority for any deposit, cancellation charge or obligation attached to the hold. |
| Checkout / dispatch | Accept the exact contract within the recorded mandate. | Bind quote digest, merchant, items, total, currency, delivery and remedy terms. Escalate changes outside the mandate. |
| Return / report | Request a remedy or share a selected evidence package. | Separate refund destination authority from report publication and third-party data disclosure. |

Use WWAP-ROUTE structured commerce prefixes for candidate discovery. Optional semantic synopses contain supplier-approved catalog descriptions; they do not export private buyer history or SPINE embeddings. Detailed negotiation should use an authorized direct channel. Search caches remain partitioned by audience and rights.

Display landed cost, material specifications, distance or delivery feasibility, available condition evidence, merchant identity and the local trust policy. A price hint is not a binding quote. Sponsored placement, referral payments and any ranking preference require disclosure under the selected deployment policy; the network cannot infer that every remote result is free of advertising.

UCP's reviewed Buyer Consent extension communicates preferences for data use and communication, including marketing, analytics and sharing. It is not a spending mandate. A WWAA adapter must carry data-use preferences and monetary authority as different records, and must not transfer a buyer's consent for one business to an unrelated business. \[[193](references.md#ref-193)\]

V0 default: private local intent, coarse discovery, named-recipient quotation and explicit bounded checkout authority. Store both the effective mandate and the evidence of the user action that created it.

<a id="page-288"></a>

## Listings / bind the item and its history

<sub>[PDF page 288](wwaa-master-specification-v5.6.1.pdf#page=302) · section key `commerce_passport`</sub>

An item passport improves traceability when identifiers, assertions and source evidence remain distinguishable.

| Record | Required binding | Limit to preserve |
| --- | --- | --- |
| Supplier identity | Merchant of record, marketplace/host, maker, reseller and fulfillment party, each in its actual role. | A verified domain does not make every listing operator the same legal or physical supplier. |
| Physical item / lot | Issuer-scoped item identifier; serial or tag assertion; lot quantity/unit; package relation; split/merge events. | A copied NFC tag, serial or photo can refer to a different physical object. |
| Passport Episode | Exact media/source digest, author and signer, observed time, recorded time, provenance and access policy. | A signature proves a statement by a key holder; it does not independently prove authenticity, ownership or condition. |
| Listing revision | Merchant, item/lot revision, specification, quantity, condition assertions, exclusions and offered terms. | A new revision cannot silently change an already accepted contract. |
| Inventory authority | The merchant's stock owner, versioned availability and bounded reservation state. | A local cache is not an authoritative count of an external merchant's stock. |

COM-003: preserve maker build logs, material-lot references, repair records and condition walkthroughs as source-bound Episodes. Continuous video, frame hashes, signed timestamps and sensor measurements can help a reviewer assess a claim, but cannot establish that the captured object is the one delivered. Record measurement limitations and missing coverage; a claimed observation time is distinct from a trusted receipt time.

DERIVED_FROM records a documented relationship under its evidence profile. It does not create title, authenticity or a perpetual resale royalty. A voluntary maker allocation requires an accepted rights and payment contract for that transaction; enforceability and participation remain separate from the provenance graph.

COM-005: for native stock, reserve an exact quantity against the expected listing/inventory version using one atomic compare-and-set transaction. Bind the reservation to one order preparation and expiry. Two buyers racing for the last item must not both obtain a successful reservation. For external shops, treat their accepted checkout or reservation response as authoritative and reconcile its actual status.

> **NON-FUNGIBLE AND FUNGIBLE ITEMS**
>
> An individually identified table cannot be substituted with another table merely because its category matches. A fungible lot requires a declared unit, precision and permitted substitution rule. Partial fulfillment consumes specific quantities and keeps their package, price and remedy allocations.

<a id="page-289"></a>

## Quote to order / one authorized commitment

<sub>[PDF page 289](wwaa-master-specification-v5.6.1.pdf#page=303) · section key `commerce_order`</sub>

**Proposed v5.6.1 application** · [294a / Separate the booking from its effects](22-commerce-and-merchant-evidence.md#page-294a)

The accepted quote is the immutable commercial reference. Idempotency and reconciliation prevent retries from creating additional purchases.

COM-004: a binding quote covers the merchant and buyer scope, listing revisions, exact line quantities, stock/capacity reservation references, currency, all-in totals, delivery promises, taxes and disclosed fees, cancellation/return/inspection terms, and expiry. Hash the canonical quote and terms profile. Buyer acceptance binds that digest and the bounded mandate; a new price or material term requires a permitted refresh or new consent.

| Step | Durable decision | Required failure behavior |
| --- | --- | --- |
| Prepare | Claim the principal-scoped command ID and request digest; validate mandate and quote; reserve available stock. | Same ID with different content is a conflict. An exact replay returns the existing operation. |
| Authorize | Reference a funded monetary reservation or the rail's payment authorization, with its actual lifetime. | A ledger reservation, card authorization and regulated escrow are different instruments. Do not relabel one as another. |
| Accept / dispatch | Persist the order preparation and outgoing command before calling the merchant or payment provider. | Use a stable provider key; an acknowledgement of message receipt is not order acceptance. |
| Reconcile | Record authenticated order/payment outcomes against their original identifiers and state versions. | On timeout keep UNKNOWN. Query the original operation. Apply Chapter 40 before execution retry or automatic replacement. |

**COM-006**  A lost reply leaves the outcome UNKNOWN. Preserve the original request, inventory and payment exposure. Query by the original key. Retry execution only while still authorized and wanted. On cancellation, stop sending checkout. A local release cannot close the merchant’s operation. Chapter 40 defines evidence for replacement.

Money uses {asset_id, exponent, amount}; amount is an integer string and the exponent is pinned by the asset registry. Item quantities use their own unit and precision. Fees, taxes, FX and rounding allocations must reconcile per asset. Signed accounting deltas remain a different type from nonnegative quoted amounts.

Barter and mutual-credit arrangements use VOUCH-CLEAR's accepted obligation graph and per-asset accounting rules. A balanced reference valuation does not deliver goods or perform labor. A participant can reserve commitments atomically inside one authority, but physical exchange requires deadlines, staged execution, defaults and compensating remedies.

COM-001 and COM-006 apply equally to cash, stablecoin, mutual credit and mixed barter/top-up orders. A single accepted contract may reference several assets without implying that their numeric quantities can be summed.

**COM-021**  A client offering automatic replacement MUST satisfy CORE-95–100. Negotiate WWAP-COMMERCE-CLOSE/1.0 before relying on the portable evidence described on pp. [731](40-commerce-closure-and-replacement.md#page-731)–[742](40-commerce-closure-and-replacement.md#page-742).

<a id="page-290"></a>

## Fulfillment / preserve partial outcomes

<sub>[PDF page 290](wwaa-master-specification-v5.6.1.pdf#page=304) · section key `commerce_lifecycle`</sub>

**Proposed v5.6.1 application** · [294a / Separate the booking from its effects](22-commerce-and-merchant-evidence.md#page-294a)

Order, payment, delivery, return and dispute status are separate dimensions, joined by identifiers and explicit transition rules.

| State machine | Illustrative progression | Conservation / concurrency rule |
| --- | --- | --- |
| Order and lines | DRAFT → PREPARED → ACCEPTED; each line may be partially canceled or fulfilled. | Record accepted quantities and version. Cancellation requested is not cancellation confirmed. |
| Fulfillment | PLANNED → RESERVED → DISPATCHED → DELIVERED; exceptions and loss are recorded separately. | Each package maps to line quantities. Do not fulfill the same reserved quantity twice. |
| Payment | RESERVED / AUTHORIZED → CAPTURE_PENDING → CAPTURED; UNKNOWN remains explicit. | A rail confirmation or reconciled journal event establishes the monetary result, not a delivery scan. |
| Return | REQUESTED → APPROVED → IN_TRANSIT → RECEIVED → INSPECTED → DECIDED. | Approval specifies items, deadline, label/cost, condition terms and refund basis. Return arrival is not a completed refund. |
| Refund / claim | REFUND_AUTHORIZED → PENDING → CONFIRMED, with UNKNOWN; claims can remain contested. | Bind each refund to a funded source and allocation. A dispute decision cannot reverse a finalized external transfer. |

COM-007: persist append-only transition evidence with expected state version, event identity, actor authority and recorded time. Build the current view from accepted transitions. Out-of-order webhooks require reconciliation against provider sequence or authoritative state; they must not regress a completed order or manufacture another capture.

COM-008: allocate price, discounts, tax, shipping and fees to line quantities under a deterministic rule. Bound canceled, shipped and returned quantities by their eligible predecessors. Reserve refundable value before initiating refunds, account for completed refunds and chargebacks, and prevent parallel remedies from paying the same entitlement twice. Authorized goodwill compensation is a separate funded allocation.

A cancellation race after dispatch may become a return request under the accepted contract. If only two of three units ship, the third remains a distinct cancellation/backorder decision with its own payment treatment. A replacement creates a linked fulfillment obligation; it must not be inferred from a refund status. Pin the selected CompletionPredicate and dispute policy before acceptance; archive setup/readiness has its own funded gate.

> **PAYMENT HORIZONS AND PHYSICAL REMEDIES**
>
> Fund the full financial horizon, including delivery, challenges, accepted appeals and release/recovery allowance. Chapter 39 requires funded continuation before extending a protected hold. Expiry does not resolve UNKNOWN payment, erase a warranty claim or manufacture restitution. Payment, delivery and remedy closure remain distinct.

<a id="page-291"></a>

## Adapters / preserve the external contract

<sub>[PDF page 291](wwaa-master-specification-v5.6.1.pdf#page=305) · section key `commerce_adapters`</sub>

**Proposed v5.6.1 application** · [294a / Separate the booking from its effects](22-commerce-and-merchant-evidence.md#page-294a) · [735a / Which payment instruction can still settle?](40-commerce-closure-and-replacement.md#page-735a)

Existing commerce protocols and user-authorized sessions can supply endpoints; the adapter must retain each system's actual authority and status semantics.

| Integration | Useful precedent or capability | WWAA mapping requirement |
| --- | --- | --- |
| Beckn / ONDC | Discovery and asynchronous commerce flows; ONDC adds network roles, agreements and participation policies. | A synchronous ACK accepts a message for processing; the business callback carries the commercial result. Network membership has its own requirements. |
| ACP | Programmatic checkout and merchant/buyer-agent exchange; reviewed stable snapshot 2026-04-17. | Pin schema and capability versions. Map exact checkout, payment and order states; protocol availability does not prove a named merchant supports them. |
| UCP | Checkout capability and extensions; reviewed snapshot 2026-08-25 supports structured buyer actions and terms. | Preserve required buyer review and continuation paths. Data-use consent is separate from payment authority. |
| MCP / browser session | A permitted tool or authenticated user session can read or operate a merchant surface. | Read permission is not checkout authority. Use only the approved action, recipient, budget and selected transaction. |

\[[189](references.md#ref-189), [190](references.md#ref-190), [191](references.md#ref-191), [192](references.md#ref-192), [193](references.md#ref-193)\]

COM-009: each adapter declares supported operations, identity and authentication profile, schema version, remote idempotency guarantees, webhook verification, status reconciliation and failure mapping. When the remote system offers no safe repeatable checkout key, an ambiguous completion requires recovery or human review; automatic re-clicking is not a retry protocol.

Maintain the merchant's immutable order reference and role bindings. Record a submitted request, transport acknowledgement, accepted order, payment result and shipment event separately. Use a transactional outbox for local intent and a deduplicated inbox for external events. A request cancellation cannot retrospectively prove that a remote order was never accepted.

For legacy read access, capture only the authorized records. Proof extraction and publication need their own scopes; authenticated shopping access does not authorize exporting account history. Checkout must respect a concrete user mandate and any required confirmation surface. The architecture proposes adapters; it does not assert that Amazon, Walmart, Airbnb or another named service has deployed a WWAA-compatible endpoint.

> **REFERENCE DEPLOYMENT**
>
> Start with one native merchant adapter and a deterministic mock external checkout. Add one real provider only after exercising duplicate requests, delayed callbacks, changed totals, canceled reservations and ambiguous payment/order outcomes.

Publish lookup, cancellation before receipt, retention, downstream enforcement and payment coverage independently. Advertise manual reconciliation wherever a required capability is missing.

<a id="page-292"></a>

## Merchant conduct / evidence and decision

<sub>[PDF page 292](wwaa-master-specification-v5.6.1.pdf#page=306) · section key `commerce_conduct`</sub>

Portable evidence can make customer treatment easier to assess while retaining the limits of the source, comparison and sample.

| Evidence profile | What may be authenticated | Required qualification |
| --- | --- | --- |
| DKIM / ZK Email | Selected signed email headers/body, and the predicates proved by a specified circuit. | Verify signing-domain/role, exact signature coverage, parser, key-history policy and order binding. A signature does not authenticate unsigned additions or prove breach. |
| TLSNotary / zkTLS | A selected server response under the protocol's verifier/notary assumptions. | Ordinary HTTPS is not a transferable server signature on every page. Bind origin, request, account/order context and disclosure profile. Server-echoed user text is not a merchant admission. |
| Native receipt / custody | The identified actor's signed statement and its referenced observations. | Distinguish merchant, marketplace, seller, host and carrier. Delivery acknowledgement is not proof that the item was undamaged. |

\[[195](references.md#ref-195), [196](references.md#ref-196), [198](references.md#ref-198)\]

COM-010: store the promised terms, authentic observed outcome, comparison context, reporter allegation, counterevidence and review decision separately. Listing and checkout prices must refer to the same variant, quantity, location, tax, shipping and time conditions before a hidden-fee allegation can be assessed. A domain-control proof binds an endpoint identity; it does not automatically establish every underlying seller's responsibility.

Proof generation can itself expose private data. A server generating a ZK Email proof receives the private inputs unless an additional protection mechanism is used. TLSNotary modes have different trust and disclosure properties. Keep raw emails, sessions, addresses and customer identifiers in authorized evidence storage; expose only the approved claim or aggregate. A nullifier is a scoped duplicate-control mechanism, not proof of one person or permission to link all purchases. \[[197](references.md#ref-197), [198](references.md#ref-198)\]

COM-011: publish a metric with its eligible denominator, observation window, maturity cutoff, coverage and policy version. A rate computed from submitted complaints is a rate among those reports, not the merchant's overall failure rate. Refund latency must distinguish initiation from cleared payment and retain unresolved cases as censored or unknown. A later cure remains linked to the original event; it does not erase a confirmed failure.

> **OBSERVER-RELATIVE ACCOUNTABILITY**
>
> Authentic evidence, a reviewed breach finding and a trust-graph weight are different outputs. Private records and selective participation prevent a claim of complete worldwide customer history. Missing coverage remains unknown, and observers can disagree while sharing the underlying permitted evidence.

<a id="page-293"></a>

## Conduct abuse / limit influence fairly

<sub>[PDF page 293](wwaa-master-specification-v5.6.1.pdf#page=307) · section key `commerce_abuse`</sub>

Cryptographic receipts narrow what can be fabricated. They do not prevent collusion, selective reporting, genuine coordinated complaints or economic sabotage.

COM-012: admit one incident under a stable subject/order/claim scope, then bound its influence independently of report count. Record correlation signals with confidence and provenance. Shared payment processors, exchanges, households, enterprise cards or referral sponsors can create false funding clusters; such signals cannot automatically establish common malicious control.

| Control | Reference policy | Limit and fairness rule |
| --- | --- | --- |
| Incident deduplication | Bind reports and counterreports to the same eligible transaction and issue; cap repeated contributions. | Different harms from one order can remain distinct claims. Deduplication must not erase a later remedy failure. |
| Cohort / pair / time caps | Bound admitted influence before graph propagation; version concave value and per-pair limits. | Caps reduce exposure but do not prove Sybil resistance. A coordinated report may describe a real breach. |
| Comparable strata | Compare category, service promise, price band and materiality under a declared conversion profile. | Separate frequency, severity and value. Small purchases can still reveal important conduct; high spend is not truth. |
| Anomaly review | Use visible, consented signals to prioritize independent review and counterevidence. | No universal dispute baseline or full cross-merchant history is assumed. Target concentration can reflect a specialist customer or repeated actual harm. |
| Newcomer access | Represent limited history as unknown and provide a direct evidence/review route. | Low graph confidence must not deny a first-time buyer's remedy or turn lack of history into guilt. |

COM-013: ordinary report intake should not require an automatic financial penalty. An optional escalated arbitration bond requires agreed terms, capped value, authorized funding, stated cost allocation and an appeal path. Losing a claim is not evidence of fabrication. Any forfeiture requires the specified reviewed finding and authorized disposition; a merchant's counterstatement cannot slash the reporter automatically.

Keep reporter collateral, customer refunds, merchant recovery and auditor compensation in separate allocations. Charge any applicable audit fee once from its disclosed funded source; do not append an unapproved 2% burn to an already allocated payment. A contested accusation does not reverse a finalized settlement.

> **EVALUATE ADVERSARIES AND FALSE POSITIVES**
>
> Test aged proxy accounts, small real purchases, fabricated and truthful coordinated claims, shared funders, selective histories, unavailable sensors and delayed refunds. Report influence bounds, detection error and review cost. Gross sales to an attacker do not guarantee merchant profit or make the attack self-defeating.

<a id="page-294"></a>

## Hospitality / a booking is a bounded service

<sub>[PDF page 294](wwaa-master-specification-v5.6.1.pdf#page=308) · section key `commerce_stays`</sub>

**Proposed v5.6.1 application** · [294a / Separate the booking from its effects](22-commerce-and-merchant-evidence.md#page-294a)

A stay combines interval capacity, private access, money and later observations under an accepted contract.

| Stage | Reference behavior |
| --- | --- |
| Discover | Publish approved area, amenities, occupancy and availability hints. Keep exact unit, identity documents, presence and access codes out of public routes/synopses. |
| Quote and reserve | Bind unit identity, local arrival/departure dates, timezone/rules, explicit boundary convention, UTC intervals, cleaning buffers, occupancy and itemized total. Resolve ambiguous local times; reserve all required intervals atomically at the calendar authority. |
| Authorize and confirm | Use inventory -&gt; financial authorization -&gt; submission. Retain accepted terms and operation identity; reconcile pending remote bookings before a replacement purchase. |
| Release access | A private capability binds booked party, unit, valid interval and revocation rules. Release only under the accepted condition; it grants no unrelated or later entry. |
| Observe and remedy | Keep consented inspection evidence and signed observations. Check-in/out, completion, deposit release and damage findings have separate state and contest windows. |
| Cancel, refund or move | Apply the accepted entitlement rules. Rebooking/substitution requires buyer authority; claims and interrupted refunds retain their booking links. |

All listings for the same room share one capacity authority. Multi-night stays and cleaning buffers conflict as a set. A periodic calendar feed is not an atomic reservation against a separately accepting legacy platform: use channel control, reserved allotments or an explicit confirmation-risk profile.

Credential issuance and physical access enforcement are separate. The adapter declares whether the lock can enforce a guest credential, interval and revocation. A shared static code cannot claim person-bound access or immediate offline revocation; its delivery and replacement still require authorization.

A video digest establishes correspondence with committed bytes; capture provenance and testimony add bounded observations. Neither proves an unstaged scene, absence of prior damage or exclusive liability. Release only the authorized review slice of original evidence.

COM-014–017 and Appendix O.4. A guild can supply support/review; protection requires separate funded coverage and claim authority. A portable completion vouch does not automatically confer a proprietary host badge.

Automatic substitution for an exclusive stay requires closure of the first commitment and authority for the new host. Check every night, capacity manager, fee and payment instruction. See the worked stay in Chapter 40.

---

<a id="page-294a"></a>

## Separate the booking from its effects

<sub>Proposed v5.6.1 · Chapter 22 / Commerce · [Folio 294a](wwaa-master-specification-v5.6.1.pdf#page=309) · section key `v561_294a`</sub>

### CORE-101 application / COM-006 and Appendix O

At acceptance bind the exact listing, provider, time, scope, indivisibility, fee and remedy rules. The service owner MUST identify whether a guest's acceptance is itself binding or a request for later confirmation. Register each capacity, access, delegated service and money obligation before handing over its execution authority.

### When a stay is interrupted

A property operator may end a service without releasing a channel manager's allotment. A cancelled room may still carry an active credential. A voided card authorization may leave a delayed charge at another payment endpoint. Check each terminal fact at its owner. For a partial stay, require explicit severability and disjoint rights before replacing any released slice.

### What the guest should see

Offer read-only status for the original operation. Distinguish an explicit execution retry, withdrawal, reversal and replacement. Show what was delivered, what is still assigned, who can still charge, the amount held or spent, the next check and the person or service responsible for review.

A service marked closed on an application screen does not release an uncertain external effect. Apply Chapter 40 for the complete closure set and exclusive choice. If the operator cannot enforce a refusal through a delegated path, keep that path unresolved.

> A paid cancellation fee can coexist with a fully released stay. Conversely a zero balance due cannot prove that a booking has ended. The replacement decision needs both the remaining service need and current budget authority.

Related folios · [287](22-commerce-and-merchant-evidence.md#page-287) · [289](22-commerce-and-merchant-evidence.md#page-289) · [290](22-commerce-and-merchant-evidence.md#page-290) · [291](22-commerce-and-merchant-evidence.md#page-291) · [294](22-commerce-and-merchant-evidence.md#page-294) · [349](28-wwaaa-edge-application.md#page-349) · [549](appendix-o-commerce-and-logistics-contracts.md#page-549) · [728](40-commerce-closure-and-replacement.md#page-728) · [735a](40-commerce-closure-and-replacement.md#page-735a) · [736a](40-commerce-closure-and-replacement.md#page-736a) · [743a](40-commerce-closure-and-replacement.md#page-743a)

<a id="page-295"></a>

## Mobility / match, assign, perform and reconcile

<sub>[PDF page 295](wwaa-master-specification-v5.6.1.pdf#page=310) · section key `commerce_mobility`</sub>

One authorized assignment must survive uncertain messages, bounded metering and reviewable outcomes.

| Stage | Reference behavior |
| --- | --- |
| Private request | Bind principal, coarse area, pickup window, class and budget. Exact locations and continuous telemetry have separate recipient, purpose and retention permissions. |
| Eligibility and offer | Check declared driver/vehicle/jurisdiction capabilities. Quote pickup deadline, journey estimate, fare/meter bounds, cancellation and protection duties. Proximity is not capacity. |
| Accept one assignment | Reserve the caller request and provider time/capacity at their respective authorities. Bind valid financial authorization before dispatch. Use stable assignment/operation keys; reconcile uncertain acceptance before replacement. |
| Pickup and perform | Use a private matching credential and bounded handoff evidence. Meter accepted units and permitted adjustments; changes outside the mandate need renewed acceptance. |
| Complete or resolve | Distinguish no-show, cancellation, partial travel, completion and disputed meter. Preserve original evidence, refund entitlement and incident-response responsibility. |
| Assess privately | Share scoped outcome evidence only with authorized recipients. Redact locations, identities and sensitive narratives; do not create a public trip ledger. |

All dispatch channels consuming the same driver/time capacity use its declared reservation authority. Record assignment intent before the external call. A worker lease expiry or lost acceptance response does not prove cancellation; retain uncertain assignment and financial exposure until reconciled. Release unused holds only under their actual terms.

Geography, travel estimates and pooling require service computations. A regional prefix alone does not solve road travel time or local eligibility. Cooperative compute is an optional dependency with its own approved data and execution limits.

A driver cooperative can itemize dispatch, support and protection. Measure processing, insurance, utilization, failed pickups and review cost before claiming a 1%-2% all-in fee. Any patronage distribution follows the actual organization's governing and tax arrangements.

COM-018–020 and Appendix O.4. Delivery also retains LOG contracts. No example grants authority to dispatch a driver, access a vehicle or unlock a property without the relevant accepted mandate.

<a id="page-296"></a>

## Delivery plan / ship a bounded market first

<sub>[PDF page 296](wwaa-master-specification-v5.6.1.pdf#page=311) · section key `commerce_execution`</sub>

The first implementation should complete one real order and its recovery paths before expanding into a global transport or reputation network.

| Stage | Concrete implementation | Exit gate |
| --- | --- | --- |
| COM-C0 / local contracts | One native merchant, one stock pool, private intent, versioned quotes, bounded mandates and a mock payment/checkout adapter. | Last-item race, altered quote and replay fixtures pass; commands and balances are explainable from durable records. |
| COM-C1 / complete remedies | One delivery provider or supervised handoff; partial quantities; cancellation, return, refund and manual claim review. | Unknown external outcomes and concurrent remedies conserve stock, quantities and money. A clean scan cannot auto-close a hidden-damage claim. |
| COM-C2 / permitted bridges | One pinned ACP/UCP/Beckn adapter or user-authorized legacy flow; scoped email/session evidence. | Contract tests preserve remote states, consent and proof coverage. No retry creates an extra purchase or disclosure. |
| COM-C3 / transport composition | Qualified route profiles, multi-leg capacity reservations, package lineage, provisional offline events and purchased batches. | Forked custody, missed connection, expired financial hold and partial-batch cancellation fixtures resolve without invented finality. |
| COM-C4 / portable assessment | Authorized conduct sharing, mature denominators, bounded observer policies and reviewed bond dispositions. | Selection bias, newcomer access, correlated payers and truthful coordinated reports remain visible in evaluation. |

Split ownership by authority: catalog/inventory, mandate/quote/order, adapter/inbox/outbox, fulfillment/returns, logistics/custody, evidence/review and metrics. VOUCH owns monetary reservations, postings and compensations; CLEAR owns eligible obligation set-off; SPINE owns source-bound evidence and local admission. Share canonical IDs, schemas and invariants rather than duplicating balances or inventing a second trust engine.

Worked fixture: a buyer authorizes one identified table for a total of $1,380 under a $1,400 cap, including all declared charges. A competing buyer cannot reserve the same physical stock. The selected carrier accepts the item's dimensions and route. If checkout times out after submission, the first order stays unresolved while the adapter reconciles it. A later concealed crack starts the agreed claim process even when earlier exterior scans had no visible exception.

Record direct costs and loss/claim experience before comparing seller retention with another channel. Measure order completion, reconciliation delay, oversell attempts prevented, refund duplication, custody conflicts, evidence-review error and privacy disclosures. The proposal's fee and adoption advantages are hypotheses for these measurements.

Appendix O covers COM/LOG service contracts; Appendices T/U/W add labor, stewardship/resources and voluntary migration. Actual title, physical condition and operational state stay distinct from data licenses, graph ancestry, custody observations and financial recovery.

[← Chapter 21 — Cooperative compute](21-cooperative-compute.md) · [Contents](README.md) · [Chapter 23 — Labor and physical execution →](23-labor-and-physical-execution.md)
