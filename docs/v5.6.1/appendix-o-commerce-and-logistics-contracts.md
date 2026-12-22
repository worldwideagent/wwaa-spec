# Appendix O — Commerce and logistics contracts

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Appendix N — Outcome-trust contracts](appendix-n-outcome-trust-contracts.md) · [Contents](README.md) · [Appendix P — Implementation audit →](appendix-p-implementation-audit.md)

<a id="page-549"></a>

## Appendix O.1 / commercial records

<sub>[PDF page 549](wwaa-master-specification-v5.6.1.pdf#page=569) · section key `commerce_contracts`</sub>

**Proposed v5.6.1 application** · [294a / Separate the booking from its effects](22-commerce-and-merchant-evidence.md#page-294a) · [335a / Protect people and physical custody](27-planetary-stewardship-and-resources.md#page-335a)

Reference fields define the required bindings. Production schemas must add validation, authorization, indexes and migration rules.

| Record / tenant-scoped key | Minimum contract |
| --- | --- |
| intent / mandate | Principal, issuer, recipients, purpose, actions, item/quantity constraints, monetary caps, expiry, substitution policy, consent evidence and version. |
| listing / stock pool | Merchant and role; stable item/lot stock_id; listing revision; available quantity/unit and inventory version. Every listing/channel consuming the same stock shares its authoritative pool. |
| quote / acceptance | Exact listing and quantities; component amounts and total; reservations; delivery/remedy terms; expiry; immutable digest; merchant signature and buyer mandate/acceptance reference. |
| order / line / package | Merchant order reference, quote digest, principal, line quantities and cost allocations; stock/capacity reservations; independent state versions; package-to-line quantities. |
| remedy / conduct | Original line/incident, entitlement and amount allocation, requested/observed/decided status, evidence scope, reviewer authority, disposition and linked compensating postings. |

**ILLUSTRATIVE QUOTE / REFERENCED OBJECTS IMMUTABLE AND DIGEST-BOUND**

```
{
  "type": "wwap.commerce.quote", "schema": "v0",
  "tenant_id": "t1", "merchant_id": "maker:7",
  "quote_id": "q17", "buyer_scope": "principal:b9",
  "lines": [{"line_id": "l1", "listing_revision": "list:4",
    "stock_id": "table:23", "inventory_version": 8,
    "quantity": {"unit_id": "item", "exponent": 0,
                 "amount": "1"}}],
  "total": {"asset_id": "fiat:USD", "exponent": 6,
            "amount": "1380000000"},
  "amount_breakdown_ref": "sha256:<canonical-amounts-digest>",
  "terms_digest": "sha256:<canonical-terms-digest>",
  "delivery_contract_ref": "sha256:<delivery-contract-digest>",
  "reservation_ref": "stock-hold:17",
  "expires_at": "2026-11-21T17:00:00Z"
}
```

This example assumes fiat:USD is registered with exponent 6; use the pinned asset-registry exponent. Amounts are nonnegative integer strings; quantity units are separate. The complete quote binds the exact referenced amounts, terms and delivery contract by digest. Replace all illustrative placeholders.

Store canonical signed bytes and validated projections. Command keys are unique on (tenant, principal, command_id) and bound to the complete immutable request digest. Foreign keys and access checks carry tenant and relevant merchant scope. Exact replays return their operation; changed digests conflict. Evidence remains access-controlled.

COM-001–COM-011. Canonicalization follows the master envelope profile; signatures are detached from the payload they sign. No JSONB reserialization is substituted for the originally verified bytes.

> Crypto scope: legacy remains legacy; Chapters 36/38 govern selected assurance and migration.

<a id="page-550"></a>

## Appendix O.2 / route and custody records

<sub>[PDF page 550](wwaa-master-specification-v5.6.1.pdf#page=570) · section key `logistics_contracts`</sub>

Physical events are signed assertions with explicit causal and access scope; a reconciler decides which state transition they authorize.

| Record | Required fields and controls |
| --- | --- |
| route_offer / capacity_hold | Operator and role; route/time-zone windows; cargo and handling profile; weight/volume/dimensions; capacity version; qualification evidence and age; accepted fees, expiry and cancellation terms. |
| shipment / leg / batch | Tenant/order/line allocations; immutable package-set revision; selected carrier/hub; predecessor/successor; accepted service and claim terms. A batch has explicit payer and capacity allocations. |
| custody_event / signatures | Canonical body and digest, complete signer-role set and signature/key-history evidence; local verification result; provisional/accepted/contested state; immutable received_at envelope. |
| decision / release | Affected event/package/leg, competing branches and evidence, authorized decision, appeal/correction link, exact release preconditions and VOUCH operation reference. |

**ILLUSTRATIVE HANDOFF / DPoP DOES NOT SIGN THIS BODY**

```
{
  "type": "wwap.logistics.custody", "schema": "v0",
  "tenant_id": "t1", "event_id": "handoff:18",
  "shipment_id": "ship:17", "package_set_revision": "pkg:3",
  "leg_id": "leg:2", "previous_event_id": "handoff:17",
  "from": {"actor": "carrier:2", "role": "custodian"},
  "to": {"actor": "hub:8", "role": "custodian"},
  "nonce": "<random-challenge>",
  "device_epoch": "device:2/epoch:4", "counter": "81",
  "observed_at": "2026-11-22T15:10:00Z",
  "clock_profile": "device-claimed/uncertainty:120s",
  "visible_condition": "NO_VISIBLE_EXCEPTION",
  "measurements_digest": "sha256:<measurements-and-media>",
  "terms_digest": "sha256:<accepted-leg-and-claim-terms>",
  "audience_policy": "order-parties-and-authorized-reviewer"
}
# Both actors sign the identical canonical body digest.
# received_at and signatures belong to the receipt envelope.
```

The signed measurement object includes values, units, sensor identity, relevant uncertainty/calibration, observations and media hashes. The signed package-set revision binds every included package and its expected custodian/predecessor; a multi-package batch needs per-package causal references when they differ.

Offline events are provisional. Reconciliation verifies actor authority, key state, predecessor, device replay scope and all package transitions. A conflicting successor preserves both claims and blocks the affected release pending a decision. Neither arrival order nor a fresh timestamp can override the causal conflict.

LOG-001–LOG-008. The single initiating-device counter supports deduplication only; it is not proof of time, physical presence or one person. Counterpart signatures and their verification metadata remain individually identifiable. \[[194](references.md#ref-194)\]

> Crypto scope: legacy remains legacy; Chapters 36/38 govern selected assurance and migration.

<a id="page-551"></a>

## Appendix O.3 / transaction and fixtures

<sub>[PDF page 551](wwaa-master-specification-v5.6.1.pdf#page=571) · section key `commerce_atomicity`</sub>

Serialize rejection and checkout on the same command, including cancellation before arrival. See Chapter 40 for remote effects.

**PSEUDOCODE / LOCAL AUTHORITY ONLY; FENCED ADAPTER CONTRACT REQUIRED**

```
with db.transaction():  # q is a validated positive integer
    op = claim_command(tenant, principal, command_id, request_hash)
    if op.exists: return replay_or_digest_conflict(op, request_hash)
    if not valid_quote_mandate_and_terms(request):
        return finish_rejected(op, "AUTH_OR_QUOTE_INVALID")
    row = db.one_or_none("""
      UPDATE inventory SET available_qty = available_qty - :q,
                           version = version + 1
      WHERE tenant_id=:t AND merchant_id=:m AND stock_id=:s
        AND version=:expected AND available_qty >= :q
      RETURNING version""", bound_positive_quantity_args)
    if row is None: return finish_rejected(op, "STOCK_CONFLICT")
    insert_reservation_and_prepared_order(op, row.version)
    append_outbox(op, "AUTHORIZE_ORDER", stable_remote_key=op.id)
    finish_prepared(op)  # command + stock + order + outbox commit

# Bind funding/credit/rail authority to order/assets/amounts/expiry.
# Commit binding + SUBMIT_ORDER outbox; recheck authority at dispatch.
```

Helpers: claim_command inserts/locks the unique command and checks its digest; finish\_\* records the result, committed on normal transaction exit. Before calling, persist dispatch intent. Every outcome/phase write requires the current fence and one matching row. Preserve original merchant, request digest and provider key. Reconcile uncertainty before replacement checkout or stock release; without safe remote idempotency, query or review first.

| Fixture | Required result / requirement |
| --- | --- |
| T-COM-01 / last-item race | Two buyers and two listing revisions sharing one stock pool produce at most one successful unit reservation. COM-003–006. |
| T-COM-02 / retry and consent | Changed digest conflicts; read-only or unfunded mandate cannot buy. Changed totals require authority; unknown checkout cannot start another order. COM-002,004,006,009. |
| T-COM-03 / partial remedies | Duplicate/out-of-order delivery, cancellation, refund and chargeback events preserve per-line quantities and funded entitlement. COM-007–008. |
| T-LOG-01 / custody fork | Two signed successors are retained and contested; an offline replay or stale worker cannot release funds. LOG-004–005,008. |
| T-LOG-02 / physical limits | Clean exterior plus hidden damage enters review; unavailable telemetry does not auto-dismiss; expired coverage/holds trigger their declared recovery. LOG-002,006–007. |
| T-COM-04 / evidence and fairness | Unsigned email terms or echoed page text are not merchant admissions; complaint-only samples remain labeled; newcomers and truthful coordinated reports retain review. COM-010–013. |
| T-LOG-03 / purchased batch | A canceled member cannot silently increase others' charges; parcels and allocated capacity remain individually traceable. LOG-001,003. |

<a id="page-552"></a>

## Appendix O.4 / stay and ride service contracts

<sub>[PDF page 552](wwaa-master-specification-v5.6.1.pdf#page=572) · section key `commerce_service_contracts`</sub>

These typed records extend Commerce without treating physical bookings as information editions.

| Record | Required bindings |
| --- | --- |
| Resource / calendar | Tenant/provider/type/resource/authority, capacity units, availability version, interval convention, timezone/rule version and buffers. |
| Booking / dispatch | Principal and bounded mandate; request key/digest; resource/class, interval or pickup window, quantity and substitution permission. |
| Offer / assignment | Exact terms/amounts; capacity holds; financial authorization and validity; original provider operation; acceptance and state versions. |
| Access / trip evidence | Scoped credential and declared device enforcement, or handoff identity; permitted recipients; observations/meter intervals; capture provenance, retention and review scope. |
| Remedy / coverage | Original disputed slice, reviewer/appeal, funding, coverage provider, limits/exclusions and decision/settlement references. |

| ID | Proposed requirement / decisive fixture |
| --- | --- |
| COM-014 | One calendar authority MUST enforce conflicts across its listings. Test last-night races, interval boundaries, daylight-saving ambiguity and cleaning buffers. |
| COM-015 | A multi-interval booking MUST acquire all required capacity or none in its authority. Test partial holds and cross-channel unknown outcomes. |
| COM-016 | Credential issuance MUST bind the booked party/resource/window. Wrong-recipient and early release fail; test device expiry/revocation only within its declared enforcement profile. |
| COM-017 | Condition findings and financial remedies MUST be independent of check-in/out observations. A clean video hash cannot automatically deny a supported claim. |
| COM-018 | Trips MUST reserve request and provider capacity through their actual authorities, bind funding before dispatch, and reconcile uncertain acceptance before replacement. Race offers, expire worker leases and drop accept responses. |
| COM-019 | Metering/changes MUST remain within accepted mandate and amount bounds. Test extra stops, unapproved tolls, duplicate meters and partial travel. |
| COM-020 | Location/access secrets MUST have scoped release and retention. Exercise vouch, routing and migration exports for unintended disclosure. |

Implement resource-appropriate exclusion/capacity constraints. Cross-authority services require recovery workflows; these rules do not claim atomicity against uncontrolled external calendars.

[← Appendix N — Outcome-trust contracts](appendix-n-outcome-trust-contracts.md) · [Contents](README.md) · [Appendix P — Implementation audit →](appendix-p-implementation-audit.md)
