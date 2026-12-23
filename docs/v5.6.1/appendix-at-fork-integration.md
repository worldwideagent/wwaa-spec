# Appendix AT — Fork integration

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Appendix AS — Physical and care continuity](appendix-as-physical-and-care-continuity.md) · [Contents](README.md) · [Appendix AU — Cryptographic profiles and fixtures →](appendix-au-cryptographic-profiles-and-fixtures.md)

<a id="page-630"></a>

## Appendix AT / fork integration fixtures

<sub>[PDF page 630](wwaa-master-specification-v5.6.1.pdf#page=652) · section key `fork_cross_fixtures`</sub>

**Proposed v5.6.1 application** · [438a / Carry authority across a change of domain](34-fork-conservation-and-inter-branch-continuity.md#page-438a) · [558a / Decide whether a claim can ship](appendix-p-implementation-audit.md#page-558a)

Exercise principal, packets, rights, physical custody and continuing obligations together; retain all earlier profile tests.

| Fixture | Required cross-profile result |
| --- | --- |
| FK-T01 / partitioned full claims | A and B simultaneously request the full free ancestor entitlement while disconnected. No two spendable activations result. Use the accepted allocator or preallocated disjoint plan; otherwise remain pending. |
| FK-T02 / nested fork and alias | Fork B again, rotate its account key and vary slice_index. The family still cannot exceed B's assigned remaining entitlement; original operations and protected claims survive. |
| FK-T03 / evidence versus replay | Present a valid A-signed receipt to B as evidence, then submit it as a B payment mandate. Supported historical verification can pass; the unauthorized destination effect must fail. |
| FK-T04 / outbox and unknown credit | Crash after source allocation or royalty debit and again before destination ACK. Repeated relay/import requests cannot mint twice, charge twice or free funds while the original effect is unknown. |
| FK-T05 / imported scarce or retracted work | Copy a ForeignBOMStub for an exclusive edition or a stale source. Inclusion alone cannot grant extra seats, content rights or current non-retraction; preserve accepted payables and correction scope. |
| FK-T06 / competing physical handover | Two branches show fresh-looking sensor/custodian receipts for one exclusive right. Require authoritative fencing; resolve mixed-resolution/overlapping rights accurately. Preserve safe existing service and scoped review. |
| FK-T07 / care stream dries up | Move a capital cohort while the promised demurrage stream later falls to zero. Expose actual shortfall and funded commitments; invoke accepted security/reallocation/review without erasing beneficiary eligibility. |
| FK-T08 / old warranty and dispute | Copy a bonded credential, pending case or accepted escrow across branches. Neither branch may pledge the same cover twice or delete prior terms. An appeal/compensating entry needs its original authority and funded operation. |

### Common dependency discipline

Prior authority/profile and source snapshot → accepted transition plan → owner allocation/handover records → supported peer evidence → destination admission/activation → settlement/use receipts. Referenced records must already exist or be bound through an explicit intent and later acknowledgement. Avoid a manifest/receipt cycle in which each digest requires the other's future signature.

The physical, care, allocation and bridge authorities can be different services. No arrow in this outline asserts cross-authority atomicity. Keep availability, finality, plaintext access, rights and funded resources as separately checked conditions.

[← Appendix AS — Physical and care continuity](appendix-as-physical-and-care-continuity.md) · [Contents](README.md) · [Appendix AU — Cryptographic profiles and fixtures →](appendix-au-cryptographic-profiles-and-fixtures.md)
