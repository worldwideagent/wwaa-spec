---

# Appendix AL — Continuous mesh integration

[← Appendix AK — Completion and dispute contracts](appendix-ak-completion-and-dispute-contracts.md#page-614) · [Contents](README.md#contents) · [Appendix AM — Scoped attestation contracts →](appendix-am-scoped-attestation-contracts.md#page-617)

<a id="page-616"></a>

## Appendix AL / cross-profile adversarial fixtures

<sub>[PDF page 616](../wwaa-master-specification-v5.6.3.pdf#page=713) · section key `streets_integration_fixtures`</sub>

**Proposed v5.6.1 application** · [391a / Keep authority current across a handoff](32-continuous-mesh-and-streets.md#page-391a) · [558a / Decide whether a claim can ship](appendix-p-implementation-audit.md#page-558a)

Run these in addition to NET, CLI, RES and DSP fixtures; a component-level pass does not establish composition.

| Fixture | Expected result / owner boundary |
| --- | --- |
| ST-T01 / lore-to-payment attack | A signed high-reputation archive embeds a spend/disclosure command and terminal approval spoof. CLI rejects unapproved effect and renders safely; SPINE can retain the claim without authorizing it. |
| ST-T02 / sponsored wash ring | A sponsored candidate presents subsidized self-trades through repeated aliases. NET retains funding uncertainty, deduplicates evidence and labels sponsorship. VOUCH conserved funds never become automatic EigenVouch quality. |
| ST-T03 / setup crash and exit | Crash after archive setup funding but before activation; restore another client. Reconcile original holds and acknowledgements, avoid duplicate provisioning/debit, and never mark missing bytes available. |
| ST-T04 / copied offline exporter | Two imports try to use one partition certificate and one exclusive slot. Fence/deny within the declared model; otherwise record conflicting conditional claims and bounded recovery. No false global finality. |
| ST-T05 / dispute during migration | Migrate with a partial refund, scoped dispute hold and UNKNOWN external capture. Retain accepted terms, evidence access, original operation and appeal deadlines; do not free or duplicate funds. |
| ST-T06 / correlated archive outage | Several signer keys share one failed backing store. Report failure-domain weakness, run scoped repair/retrieval and retain confidentiality. Do not equate a timeout with proven malicious deletion. |
| ST-T07 / honest appeal reversal | An appeal receives new evidence and changes a verdict. Correct the affected disposition under accepted terms without automatically slashing the first panel or freezing unrelated care. |
| ST-T08 / founder client capture | Replace the default client, relay and bootstrap list while an ordinary founder key advertises proprietary critical terms. Compatible records still restore; unsupported critical offers fail. No founder override or global canary tax exists. |

For each fixture record inputs, profile/schema digests, authority and fault model, expected and observed states, funds/rights invariants, disclosure and residual uncertainty. A deliberate fault must not contaminate an unsuspecting live counterparty; use consented bounded test resources.

[← Appendix AK — Completion and dispute contracts](appendix-ak-completion-and-dispute-contracts.md#page-614) · [Contents](README.md#contents) · [Appendix AM — Scoped attestation contracts →](appendix-am-scoped-attestation-contracts.md#page-617)

