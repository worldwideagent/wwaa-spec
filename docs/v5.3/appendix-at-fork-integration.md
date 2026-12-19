# Appendix AT — Fork integration

WWAA Master Specification v5.3, Engineering Draft 0.1 (public edition) · PDF page 575 of 647

> Converted mechanically from the PDF, which is the authoritative text. Figures appear only in the [PDF](wwaa-master-specification-v5.3.pdf).
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. Text licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); the code boxes are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See [Licence](../../README.md#licence).

[← Appendix AS — Physical and care continuity](appendix-as-physical-and-care-continuity.md) · [Contents](README.md) · [Appendix AU — Cryptographic profiles and fixtures →](appendix-au-cryptographic-profiles-and-fixtures.md)

<a id="page-575"></a>

## Appendix AT / fork integration fixtures

<sub>PDF page 575 · section key `fork_cross_fixtures`</sub>

Exercise principal, packets, rights, physical custody and continuing obligations together; retain all earlier profile tests.

| Fixture | Required cross-profile result |
|---|---|
| FK-T01 / partitioned full claims | A and B simultaneously request the full free ancestor entitlement while disconnected. No two spendable activations result. Use the accepted allocator or preallocated disjoint plan; otherwise remain pending. |
| FK-T02 / nested fork and alias | Fork B again, rotate its account key and vary slice\_index. The family still cannot exceed B's assigned remaining entitlement; original operations and protected claims survive. |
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
