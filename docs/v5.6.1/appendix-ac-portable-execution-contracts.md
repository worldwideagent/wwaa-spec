# Appendix AC — Portable execution contracts

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Appendix AB — Border contracts](appendix-ab-border-contracts.md) · [Contents](README.md) · [Appendix AD — Portable-receipt lifecycle →](appendix-ad-portable-receipt-lifecycle.md)

<a id="page-598"></a>

## Appendix AC.1 / immutable assertion and export records

<sub>[PDF page 598](wwaa-master-specification-v5.6.1.pdf#page=620) · section key `execution_records`</sub>

**Proposed v5.6.1 application** · [233a / Bound evidence, budgets and price](16-pricing-and-abuse-controls.md#page-233a)

Bind earlier evidence and terms first; a later presentation references the issued assertion without a hash cycle.

| Record | Required binding |
| --- | --- |
| export_terms | Authority, permitted claim templates, audience/purpose, source scopes, disclosure limits, issue/review rules, holder recovery and surviving presentation rights. |
| cohort_attestation | Issuer/key and observation role, epoch, source/capture policy, exact population rule/count and bound, evaluation descriptor, private cohort commitment and completeness label. |
| execution_assertion | Exact subject/holder binding mode, evidence/cohort commitments, role, scoped claims and metrics, export terms, issuer authority, issued/effective times and status reference. |
| presentation_decision | Exact assertion or proof, request/statement digest, audience/challenge, selected profile/status snapshot, disclosed claims, rights decision and bounded acceptance result. |

**SCHEMA SKETCH / NO RAW PRIVATE DAG IN THE PUBLIC ENVELOPE**

```
execution_assertion = {
  profile: "WWAP-EXECUTION-ATTESTATION/1.0",
  issuer_authority_id, issuer_key_id, assertion_id, revision,
  predecessor_assertion_digest, subject_binding, role_scope,
  cohort_attestation_digest, evidence_policy_digest,
  evaluation_descriptor_digest, population_digest,
  claims, metric_units, uncertainty, export_terms_digest,
  issued_at, effective_interval, status_reference
}
# assertion_digest covers canonical typed immutable content;
# exclude its own digest, signatures and future presentations.
# cohort attestation binds earlier evidence, never the assertion.
# Later corrections/status events reference the original assertion.
```

A signed presentation binds the exact assertion digest, disclosure profile, requested statement, verifier audience, nonce, expiry and holder proof. A selective-disclosure or ZK profile can hide the stable assertion identifier only when its qualified verification relation authenticates it privately; do not simply omit a required binding.

Use explicit domain separation, typed canonicalization, issuer/tenant-scoped keys and unambiguous integer/rational metrics. No floating-point display score is signing authority. A W3C VC mapping needs its own conforming contexts, securing mechanism and preserved semantics. Private pointers must not become public network locators by accident. PER binds these assertions to scoped epoch delivery; Appendices AD–AF define the additional records and predicates.

<a id="page-599"></a>

## Appendix AC.2 / verification and aggregate-proof relation

<sub>[PDF page 599](wwaa-master-specification-v5.6.1.pdf#page=621) · section key `execution_verification`</sub>

Cryptographic verification, disclosure permission and evidence admission have independent results.

**VERIFIER SKELETON / ORIGINAL OPERATION AND BOUNDED INPUTS**

```
request = validate_bounded_presentation_request(bytes)
op = claim_original_operation(key, request.digest)
if op.complete: return authorized_scoped_status(op)
require supported_exact_profile(request.profile)
require challenge_bound_once_to_operation(op, request)
statement = resolve_exact_statement_and_metric_policy(request)
result = verify_selected_signature_or_proof(request, statement)
require result.valid and issuer_authority_accepted(result.issuer_scope)
require holder_binding_matches_request(result, request)
status = resolve_status_under_accepted_freshness(result.status_binding)
if status.unknown: return bounded_unknown_without_merit()
require disclosure_and_presentation_terms_allow(result, request)
evidence = append_episode_once(op, result, status)
return local_admission_decision(evidence, observer_policy)
# No public score, payout or SPINE promotion follows automatically.
```

**WWAP-EXECUTION-ZK/0.1 / RESEARCH RELATION, NOT CIRCUIT CODE**

```
public x = {profile, circuit_digest, vk_digest, statement_digest,
  metric_policy_digest, issuer_policy_digest, status_snapshot_digest,
  audience, nonce, expiry, disclosed_claims, holder_binding_mode}
private w = {signed_assertions, cohort_attestations, source_records,
  openings, correction_witnesses, holder_secret}
R(x,w):
  authenticate_accepted_issuer_keys_and_all_bound_records(x,w)
  check_domains_schema_units_roles_intervals_and_current_claim_status()
  bind_holder_and_challenge_under_the_selected_profile(x,w)
  select_by_pinned_policy_and_deduplicate_canonical_event_ids()
  if rate_claim: verify_complete_declared_cohort_and_denominator()
  enforce_ranges_integer_bounds_and_requested_predicate()
# Membership alone cannot prove a complete success-rate cohort.
# An earlier signed cohort authenticates its declared completeness;
# this relation cannot establish unrecorded real-world completeness.
```

The implementation must define how each signature, key-history check, correction/status membership and holder relation is verified inside or outside the proof, with an authenticated binding between those checks. Hidden fields cannot escape issuer-policy or status validation. Challenge acceptance checks audience, nonce and expiry, binds the nonce to one original operation and permits only that operation to resume. Evidence deduplication uses the underlying event identity rather than fresh proof bytes; a prior result is not a fresh-status assertion.

<a id="page-600"></a>

## Appendix AC.3 / decisive portability fixtures

<sub>[PDF page 600](wwaa-master-specification-v5.6.1.pdf#page=622) · section key `execution_fixtures`</sub>

These fixtures qualify the selected claim and proof profile; passing them does not validate all source observations.

| Fixture / requirements | Required result |
| --- | --- |
| EXP-T01 / metric separation | A 10x compensation multiplier and 95% treasury retention leave raw event counts unchanged. Internal tasks cannot become public executions. EXP-002,007–009. |
| EXP-T02 / role and duplicate events | Two credentials, retries and several team members reference one task. Deduplicate events; retain roles; reject duplicated exclusive credit. EXP-009,014,020. |
| EXP-T03 / denominator selection | A holder presents eight successes from ten external tasks with two unresolved. Accept a properly bound existence claim; reject 100% or full-career completeness. EXP-007,014,019. |
| EXP-T04 / arbitrary hidden score | Replace the metric, unsigned private total, cohort opening, signature or unit. Verification fails; no unbound score supplies merit. EXP-013–014. |
| EXP-T05 / challenge and holder | Replay across audience, nonce, expiry or subject; use a copied assertion without the required holder secret. Reject under the selected profile; lending limits remain disclosed. EXP-015. |
| EXP-T06 / offboarding and correction | End employer access, then present an authorized historical receipt. Preserve eligible history. A scoped valid correction changes the affected current claim; retain appeal lineage. EXP-004–006,016–018. |
| EXP-T07 / status and key history | Unknown status, stale generation, compromised key interval and conflicting checkpoints produce the declared bounded result, never automatic fresh validity. EXP-017–018. |
| EXP-T08 / disclosure and leakage | Forbidden project field, source-DAG debug output, predictable hash and identifying small cohort trigger disclosure review/refusal. A ZK label alone cannot permit export. EXP-010–012,023. |
| EXP-T09 / proof bounds | Maximal cohort, duplicate/unsorted IDs, integer overflow, malformed proofs and unknown circuit/vk fail within resource limits. Benchmark the exact pinned implementation. EXP-013–015,024. |
| EXP-T10 / admission and recovery | Two presentations add one underlying event; interrupted verification resumes its original operation. No payout or promotion without separate authority. Minimal signed fallback requires accepted disclosure. EXP-020–021,025–026. |

Before deployment, add independent source/issuer collusion trials, accessible key recovery, contested-issuer appeals and verifier-side privacy tests. An automated negative fixture is meaningful only against a real encoder, verifier and state store; these authoring fixtures are the implementation contract.

[← Appendix AB — Border contracts](appendix-ab-border-contracts.md) · [Contents](README.md) · [Appendix AD — Portable-receipt lifecycle →](appendix-ad-portable-receipt-lifecycle.md)
