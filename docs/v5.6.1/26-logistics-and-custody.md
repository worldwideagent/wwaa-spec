# Chapter 26 — Logistics and custody

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Chapter 25 — Eligibility and enduring support](25-eligibility-and-enduring-support.md) · [Contents](README.md) · [Chapter 27 — Planetary stewardship and resources →](27-planetary-stewardship-and-resources.md)

<a id="page-326"></a>

## Logistics / reserve feasible capacity

<sub>[PDF page 326](wwaa-master-specification-v5.6.1.pdf#page=341) · section key `logistics_plan`</sub>

An open transport market still needs qualified roles, measurable constraints and an accepted obligation for every leg.

LOG-001: a route offer binds an operator, corridor, origin/destination zones, departure and arrival windows with time-zone semantics, available weight/volume, dimensional limits, loading capability, handling rules, permitted cargo and quote expiry. A routing score proposes candidates; a constraint solver and the operator's reservation authority determine whether a leg is feasible.

| Participant / responsibility | Eligibility and capacity contract |
| --- | --- |
| Local driver / carrier | Identify the actual transport operator, vehicle/handling limits and service area. Check required licensing, authority, coverage and exclusions for the route and cargo; an available trunk and financial bond are insufficient. |
| Hub / locker | Reserve staging space and opening windows; define access control, package acceptance, storage duration, custody responsibility and failed-pickup procedure. A scan does not eliminate loss or theft. |
| Broker / coordinator | Distinguish arranging transport from performing it or taking custody. Bind selected carriers and the party responsible for missed connections, rerouting and customer remedies. |
| Line-haul / 3PL | Record supported cargo, schedules, service profile, capacity acceptance, tracking source and claim terms. A legacy tracking adapter does not establish WWAA-native custody signatures. |

LOG-002: qualification is jurisdiction-, role-, vehicle- and cargo-specific. For U.S. operations, FMCSA generally requires relevant interstate for-hire operating authority for regulated commodities, with stated exceptions. Authority types and required insurance filings differ. General-property authority does not universally require an FMCSA cargo-insurance filing; household-goods authority has different requirements. Recheck current status and scope at booking and dispatch. \[[199](references.md#ref-199), [201](references.md#ref-201), [200](references.md#ref-200)\]

A deployment may contractually require cargo coverage beyond a filing minimum. Verify insured party, dates, commodity, geography, limits, deductibles and exclusions. A certificate or signature is evidence to inspect, not a guarantee that a particular loss will be covered. Keep financial collateral separate from operating eligibility.

LOG-003: purchased load consolidation is an explicit group logistics contract. Freeze its order/package manifest, capacity allocation, payer shares, cancellation rules and late-join policy before acceptance. PCT request coalescing may avoid duplicate discovery reads; it cannot merge parcels, licenses, customer obligations or freight charges. Reserve each actual leg and retain the cost of missed connections and repacking in the feasibility model.

V0 excludes cargo and operating situations outside its approved deployment profile. International, hazardous, temperature-controlled, household-goods and other specialist routes require their own operational and regulatory profiles before admission.

<a id="page-327"></a>

## Custody / evidence without false certainty

<sub>[PDF page 327](wwaa-master-specification-v5.6.1.pdf#page=342) · section key `logistics_custody`</sub>

**Proposed v5.6.1 application** · [335a / Protect people and physical custody](27-planetary-stewardship-and-resources.md#page-335a)

A handoff record states who observed and accepted what. Physical condition and liability remain conclusions requiring evidence and agreed rules.

LOG-004: both parties sign the same canonical custody payload: shipment and package-set revision; leg; previous accepted event; outgoing/incoming identities and roles; nonce; device epoch/counter; observation time and clock quality; seal, weight, media and sensor references; visible-condition claims; exceptions; and applicable terms. The server's receipt time is recorded separately. Package changes require explicit split, merge or repack events.

| Failure or ambiguity | Required behavior |
| --- | --- |
| One signer / failed tap | Retain the unilateral observation and its evidence. Do not present it as a mutually accepted handoff. NFC/QR is a transport or reference mechanism, not proof of proximity or possession. |
| Offline handoff | Allow a signed provisional event only within offline authority limits. Keep its source bytes and causal predecessor; external financial release awaits permitted reconciliation. |
| Conflicting successors | Store both branches, mark the affected package/leg contested and fence release. Resolve under a documented decision; do not use last-write-wins or silently delete the losing branch. |
| Clean exterior / later damage | A visible-condition acknowledgement does not exclude concealed damage, bad packing, sensor failure or collusion. Preserve inspection and claim windows. |
| Carrier or device compromise | Bind key status and actor authority to the event; retain revocation and correction evidence. A valid signature cannot establish honest measurement. |

DPoP is an OAuth mechanism for sender-constrained tokens. RFC 9449 explicitly does not provide HTTP-body integrity; it is not a mutual physical-transfer signature protocol. A custody profile therefore needs detached signatures over its complete canonical payload, separately from request authorization. \[[194](references.md#ref-194)\]

LOG-005 and LOG-006: a custody chain can show recorded causal order and conflicting claims. It cannot mathematically isolate a crack to one carrier. Measurements need device identity, calibration or uncertainty where relevant, and actual coverage. Missing telemetry cannot automatically defeat an otherwise credible damage claim.

LOG-007: define visible-inspection and latent-damage periods, loss reporting, coverage, agreed holdback, release criteria and dispute authority before transport. Release undisputed earned compensation separately from an unresolved liability allocation. A clean next-hop receipt may satisfy an agreed stage condition; it must not silently waive later contractual or applicable legal remedies.

LOG-008: ingest signed tracking/custody events through a tenant-scoped deduplicated inbox. Accept state changes with expected predecessor/version and a fenced owner; append the transition and outbox action atomically. Do not release collateral until the particular release preconditions are durably met. Material lots retain measured quantities and assigned liabilities. A custody scan neither traces every atom nor automatically transfers a recovery bond. Preserve uncertainty and review.

[← Chapter 25 — Eligibility and enduring support](25-eligibility-and-enduring-support.md) · [Contents](README.md) · [Chapter 27 — Planetary stewardship and resources →](27-planetary-stewardship-and-resources.md)
