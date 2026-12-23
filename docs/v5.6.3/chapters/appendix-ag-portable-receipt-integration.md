---

# Appendix AG — Portable receipt integration

[← Appendix AF — Portable metrics and underwriting](appendix-af-portable-metrics-and-underwriting.md#page-605) · [Contents](README.md#contents) · [Appendix AH — Network trust and infrastructure →](appendix-ah-network-trust-and-infrastructure.md#page-608)

<a id="page-607"></a>

## Appendix AG / portable evidence across three authorities

<sub>[PDF page 607](../wwaa-master-specification-v5.6.3.pdf#page=704) · section key `per_lifecycle_flow`</sub>

**Proposed v5.6.1 application** · [233a / Bound evidence, budgets and price](16-pricing-and-abuse-controls.md#page-233a)

An issued witness package supports later presentation; the receiving authority still owns reliance and funding decisions.

<a id="figure-30"></a>

**[View figure in the PDF](../wwaa-master-specification-v5.6.3.pdf#page=704)** · Figure 30. Epoch evidence and holder delivery precede a later presentation. Correction/status remains separate. Public appraisal and funded underwriting are subsequent, independently authorized decisions.

**Text in the figure**

- Enclave / scoped observations
- Work, role and evidence policy Permitted claim and cohort
- Holder / delivered package
- Authorized encrypted witness inputs Acknowledged access and recovery
- Issuer / epoch checkpoint
- Prior records and declared coverage Signed root and optional consistency witness
- Holder / later presentation
- Supported claim and challenge Signed assertion or qualified ZK-PER
- Status / corrections and review
- Retained signed history Scoped current-status information
- Receiver / independent decision
- Check predicate, policy and status Admit evidence; separately authorize cover
- Sufficient issued inputs remove a fresh exit-signature dependency; they do not create money or merit.

| Boundary | Required interpretation |
| --- | --- |
| Enclave to contributor | Transfer only authorized, sufficient witness material under the selected claim mode. A digest or delivery attempt alone is not successful provision. |
| Contributor to verifier | Bind the permitted statement, accepted proof profile, issuer/key policy, holder challenge and status mode. Disclose only the agreed fields. |
| Verifier to operational decision | Admit evidence once under the local policy. A contract, validator assignment or guarantee requires its own authority, scope and available resources. |

Solid arrows show data/decision dependencies; the status path updates current acceptance without deleting signed history. The diagram describes the proposed lifecycle and does not certify a circuit or a production deployment.

[← Appendix AF — Portable metrics and underwriting](appendix-af-portable-metrics-and-underwriting.md#page-605) · [Contents](README.md#contents) · [Appendix AH — Network trust and infrastructure →](appendix-ah-network-trust-and-infrastructure.md#page-608)

