# Applying CORE-104 and CORE-105 across the master specification

**Change record for review · 23 December 2026.** [CORE-104](../service-discovery/README.md) and [CORE-105](README.md) are proposed. The published v5.6.2 folios stay as they are. This page says where the two proposals touch them, who keeps the duty, and how a reader resolves an overlap. The local labels I1 to I9 reserve no published DEC numbers.

## Where it applies

| Area | Published folio | What changes for a claim under this proposal |
| --- | --- | --- |
| Shared contracts | [37a](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-37a), CORE-101 | A conformance claim names tested versions, combination, failure model, exclusions and evidence. CORE-105 adds which implementations, how they are independent, and in which directions they exchanged records. |
| Negotiated scope | [39a](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-39a) | IIC-10 examines negotiation between versions. A refused option stays refused. |
| Discovery interface | [116](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-116) | `service_catalog` is an optional member of the manifest. |
| Clearing | [152](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-152) and [546](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-546) | CLR-018 keeps its stricter evidence. It meets IIC-03, IIC-04 and IIC-09 for clearing when two independent programs ran it. |
| Gateway | [196](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-196) | Unchanged. A MATCH in discovery is no mandate at the gateway. |
| Routing and discovery | [261](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-261) to [273](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-273) | WWAP-ROUTE finds. WWAP-SERVICE describes. One sequence for both when both exist. |
| Outcome trust | [237](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-237) to [241](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-241) and [547](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-547) | A finding about a service is an observation under TRU-001. No second score. |
| Economic recognition | [178b](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-178b), [283a](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-283a) and [450](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-450) | Unchanged owners and amounts. SD-07 only says what an observer may count. |
| Paid placement | [378](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-378) | NET-013 to 016 keep the disclosure. The flag in an offer does not replace it. |
| Portable records | [385](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-385) and [399](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-399) | CLI-020 already demands an independent implementation. IIC-07 extends the idea to open duties and withdrawals. |
| Signing suites | [466](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-466) and [486](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-486) | Their cross-implementation vectors stay mandatory. IIC-02 separates an independent protocol program from an independent algorithm. |
| Release and roadmap | [361](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-361) to [363](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-363) and [558a](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-558a) | The life of a qualification in CORE-105 is a gate beside the existing ones. It opens none of them. |
| Developer path | [350](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-350) | IIC-05 examines the public path with an outside developer before each release of an SDK. |

## Decisions for incorporation

**I1 · The text is the authority.** WWAP-SERVICE/0.1 sent the reader to the SDK validator for its limits. That sentence is gone. Every rule of the validator that another party can observe is now in the profile or is named in the SDK as a local limit.

**I2 · One canonical form.** The profile named “the rules of the negotiated envelope”. It now names RFC 8785. This agrees with [folio 108](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-108) and the appendices.

**I3 · Credibility has one home.** CORE-104 described findings without naming the existing record. They are observations under TRU-001 and Appendix N.1. EigenVouch keeps admission, exposure and propagation.

**I4 · One sequence for one capability.** A route advertisement and an offer of the same issuer, capability and audience share a sequence. Disagreement is a conflict.

**I5 · Unknown control is not independence.** The profile warned about unseen relationships and still counted the funders. They no longer count. This agrees with ER-04, RV-01 and the pseudonym rule of Temporal Standing.

**I6 · A label is not a document.** A label in `release`, `terms` or `proof` can be compared. It can be accepted only with a mapping to a digest. This agrees with UNC-02.

**I7 · Worked examples are not examinations.** The nine cases compare reported observations with published ones. They no longer count as evidence for SD-01 to SD-08.

**I8 · Levels do not travel.** The level of a capability says nothing about another capability, the composition register, a provider or a permission.

**I9 · No new gatekeeper.** Anyone can examine and publish. The suite in this repository is one examination among possible others. A participant without any examination keeps every right to take part.

## What each stage needs

| Stage | Text | Implementations | Examination | Allowed words |
| --- | --- | --- | --- | --- |
| Experimental profile | Version, scope, known gaps | None or one | None | experimental |
| Candidate profile | IIC-01 with a register of ambiguities | One, and one outside reader who tried | L2 | candidate, synthetic conformance |
| Qualified profile | No open ambiguity about authority, value or finality | Two with independent source | L3, IIC-05 for a published SDK | interoperates between X and Y for the capability |
| Stable release | IIC-10 against the previous version | Two, for every mandatory capability | L3, and L4 where separate operators are part of the guarantee. No open P0 or P1. | stable, with the examined scope |

The published editions v5.3, v5.6, v5.6.1 and v5.6.2 predate this. Their areas are listed in the [qualification matrix](../../../conformance/independent-implementation/QUALIFICATION-MATRIX.md) with the evidence that exists today. Most have no examination with two independent implementations.

## Migration

1. New profiles and changes follow CORE-105 from their first review.
2. For existing areas the order is: records that others have to verify (canonical form, signatures, receipts), then money and closure, then discovery and routing, then evidence and memory, then policy.
3. For each area: export the text, let an outside implementer build it, keep the first version, exchange records, correct the layer that is at fault, add the cases.
4. An area that has not been examined says so. No date turns an unexamined area into an examined one.

## Terms

| Term | Meaning here |
| --- | --- |
| Offer, withdrawal, record | The signed statements of WWAP-SERVICE/0.1. A record is either of the first two. |
| Need | What a searching party requires, derived from its local contract |
| Candidate | A combination that satisfies every hard requirement that can be checked now. It grants nothing. |
| Basis | What a finding is about: the offer without sequence and expiry, and the selected rail |
| Finding | An observation about a service that an observer keeps for later reliance |
| Independent implementation | A program written from the published text without seeing the other one, for the dimensions that its declaration shows |
| Examination | Running stated cases against stated programs and recording what happened |
| Level | L0 to L5 for one capability of one profile version and named programs |
| Contested | A claim with an open reproducible contradiction |
