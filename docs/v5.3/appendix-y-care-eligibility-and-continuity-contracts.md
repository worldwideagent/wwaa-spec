# Appendix Y — Care eligibility and continuity contracts

WWAA Master Specification v5.3, Engineering Draft 0.1 (public edition) · PDF pages 534–535 of 647

> Converted mechanically from the PDF, which is the authoritative text. Figures appear only in the [PDF](wwaa-master-specification-v5.3.pdf).
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. Text licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); the code boxes are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See [Licence](../../README.md#licence).

[← Appendix X — Care delivery contracts](appendix-x-care-delivery-contracts.md) · [Contents](README.md) · [Appendix Z — Human continuity funding contracts →](appendix-z-human-continuity-funding-contracts.md)

<a id="page-534"></a>

## Appendix Y.1 / decisions, plans and permissions

<sub>PDF page 534 · section key `continuity_records`</sub>

Bind each decision to earlier evidence and authority; let later service and funding records reference it without a hash cycle.

| Record | Required binding |
|---|---|
| care\_case / authority + case\_ref | Opaque local identifier, scope/recipient relationship, permitted contact/access, source evidence references, current decision revision and dedup/recovery history. |
| eligibility\_decision | Program/decision authority, case predecessor/fence, policy, evidence, reviewer assertions, recipient basis, support terms, duration, review triggers, reasons and appeal. |
| service\_plan | Eligibility decision digest, plan revision, requested services, intensity/preferences, relevant consent/role mandates, interval, contingency and accepted service terms. |
| service\_authorization / VOUCH | Immutable program/authorization ID, exact asset/exponent, max\_amount, service scope, terms/allocation policy, valid window and accepted\_funding\_fence. No public medical evidence. |
| authorization\_state / VOUCH | Mutable remaining\_amount, state\_version and current\_funding\_fence are separate. Updates preserve the issued authorization, accepted terms and reservation history. |
| credential / review event | A scoped access assertion or appeal/correction with its separate authority, predecessor, time and recoverable operation; never a new entitlement by itself. |

**SCHEMA SKETCH / PROTECTED REFERENCES, NOT A PUBLIC MEDICAL CARD**

```text
eligibility_decision = {
  "profile": "CARE-ELIGIBILITY/1.0",
  "issuer_authority_id": "authority:care-eligibility",
  "program_id": "hce:pilot", "case_ref": "case:opaque-17",
  "decision_id": "elig:17:3", "decision_revision": 3,
  "operation_id": "elig-op:17:3", "expected_revision": 2,
  "case_fence": 9, "eligibility_state": "ACTIVE",
  "policy_digest": "sha256:<accepted-policy>",
  "support_scope_digest": "sha256:<permitted-support>",
  "entitlement_terms_digest": "sha256:<actual-terms>",
  "evidence_manifest_digest": "sha256:<private-evidence>",
  "reviewer_assertions_digest": "sha256:<scoped-decisions>",
  "recipient_basis_digest": "sha256:<preferences-consent>",
  "duration_kind": "ENDURING", "effective_from": "<instant>",
  "review_trigger_policy_digest": "sha256:<narrow-triggers>",
  "reason_and_appeal_ref": "protected:decision-notice"
}
# Exclude signature/self/future plan/receipt hashes.
# Later service_plan binds eligibility_decision_digest.
# Funding precedes admitted delivery and payout.
```

The issuer attests its scoped decision, not clinical truth or available money. Use the canonical service\_plan\_digest for later plan bindings. Original financial operation IDs and funding\_binding\_digest retain VOUCH semantics.

Crypto examples: legacy suites remain legacy; v5.3 PQ assurance follows Chapter 36.

<a id="page-535"></a>

## Appendix Y.2 / inclusion and recovery fixtures

<sub>PDF page 535 · section key `continuity_fixtures`</sub>

These release cases test the proposed contract. Passing a schema test alone does not qualify a real care program.

| Fixture / requirements | Required outcome |
|---|---|
| ELG-T01 / 001-002 | Vary age, diagnosis, wallet earnings and employer while holding relevant support facts and authority fixed. No automatic incapacity, provider-quality weight or denial appears. Beneficiary scope stays explicit. |
| ELG-T02 / 003-004, 019 | Request care offline, without documents, with a shared phone, then after key loss. A bounded assisted path remains available under actual funding; recovery reuses the original case and obligations. |
| ELG-T03 / 005-007, 013 | Two reviewer keys share control or provider revenue; evidence conflicts; a clinical predicate lacks a qualified assessment. Detect conflict, preserve unknowns, obtain appropriate review and return accessible reasons/appeal. |
| ELG-T04 / 008-010 | Expire a credential, complete a year, change provider, or observe a good day under ENDURING eligibility. No baseline auto-termination; only the specified access/plan/review transition occurs. |
| ELG-T05 / 011-013 | A helper holds a receipt key but no spending or representative mandate. Reject control actions outside scope; allow supported recipient choice and a protected change of helper. |
| ELG-T06 / 014-016 | An organization stages a job, repeats a stability event, selects only easy cases or demands wages for its bonus. No duplicated/unfunded award or garnishment; essentials stay independent and population coverage is reported. |
| ELG-T07 / 017-018, 020 | Discovery attempts to reveal a diagnosis; residents share an address; a death match is false. Block unauthorized disclosure, review ambiguous matching and preserve correction/appeal history. |
| ELG-T08 / 021-024 | Race duplicate decisions, crash after commit, lose a funding response, open an appeal and remove a provider. One scoped decision survives; replay original operations; preserve earned liabilities and the funded replacement/bridge plan. |

Acceptance evidence includes fixture inputs, policy/role versions, expected and actual records, service continuity, exposed metadata and an accessible participant explanation. Exercise real communication alternatives and constrained-budget drills with consent; do not manufacture a person's distress to prove the system works.

Measure false exclusions as well as suspected abuse. An unserved person remains in the outcome denominator. Multi-signature agreement, a small administrative ratio or low average review time alone establishes neither inclusion nor care quality.

[← Appendix X — Care delivery contracts](appendix-x-care-delivery-contracts.md) · [Contents](README.md) · [Appendix Z — Human continuity funding contracts →](appendix-z-human-continuity-funding-contracts.md)
