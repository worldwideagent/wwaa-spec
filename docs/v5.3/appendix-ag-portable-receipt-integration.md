# Appendix AG — Portable receipt integration

WWAA Master Specification v5.3, Engineering Draft 0.1 (public edition) · PDF page 552 of 647

> Converted mechanically from the PDF, which is the authoritative text. Figures appear only in the [PDF](wwaa-master-specification-v5.3.pdf).
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. Text licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); the code boxes are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See [Licence](../../README.md#licence).

[← Appendix AF — Portable metrics and underwriting](appendix-af-portable-metrics-and-underwriting.md) · [Contents](README.md) · [Appendix AH — Network trust and infrastructure →](appendix-ah-network-trust-and-infrastructure.md)

<a id="page-552"></a>

## Appendix AG / portable evidence across three authorities

<sub>PDF page 552 · section key `per_lifecycle_flow`</sub>

An issued witness package supports later presentation; the receiving authority still owns reliance and funding decisions.

*Text in the figure:*

- **Enclave / scoped observations**: Work, role and evidence policy; Permitted claim and cohort
- **Holder / delivered package**: Authorized encrypted witness inputs; Acknowledged access and recovery
- **Issuer / epoch checkpoint**: Prior records and declared coverage; Signed root and optional consistency witness
- **Holder / later presentation**: Supported claim and challenge; Signed assertion or qualified ZK-PER
- **Status / corrections and review**: Retained signed history; Scoped current-status information
- **Receiver / independent decision**: Check predicate, policy and status; Admit evidence; separately authorize cover

*Sufficient issued inputs remove a fresh exit-signature dependency; they do not create money or merit.*

*Figure 30. Epoch evidence and holder delivery precede a later presentation. Correction/status remains separate. Public appraisal and funded underwriting are subsequent, independently authorized decisions.*

| Boundary | Required interpretation |
|---|---|
| Enclave to contributor | Transfer only authorized, sufficient witness material under the selected claim mode. A digest or delivery attempt alone is not successful provision. |
| Contributor to verifier | Bind the permitted statement, accepted proof profile, issuer/key policy, holder challenge and status mode. Disclose only the agreed fields. |
| Verifier to operational decision | Admit evidence once under the local policy. A contract, validator assignment or guarantee requires its own authority, scope and available resources. |

Solid arrows show data/decision dependencies; the status path updates current acceptance without deleting signed history. The diagram describes the proposed lifecycle and does not certify a circuit or a production deployment.

[← Appendix AF — Portable metrics and underwriting](appendix-af-portable-metrics-and-underwriting.md) · [Contents](README.md) · [Appendix AH — Network trust and infrastructure →](appendix-ah-network-trust-and-infrastructure.md)
