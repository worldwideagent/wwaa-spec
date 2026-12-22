# Appendix AI — Client authority and portable state

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Appendix AH — Network trust and infrastructure](appendix-ah-network-trust-and-infrastructure.md) · [Contents](README.md) · [Appendix AJ — Archive and partition contracts →](appendix-aj-archive-and-partition-contracts.md)

<a id="page-610"></a>

## Appendix AI.1 / draft, mandate and signed action

<sub>[PDF page 610](wwaa-master-specification-v5.6.1.pdf#page=632) · section key `client_action_records`</sub>

**Proposed v5.6.1 application** · [391a / Keep authority current across a handoff](32-continuous-mesh-and-streets.md#page-391a)

The proposal is untrusted; the signed effect binds an independently accepted mandate and prior canonical terms.

**RECORD SKETCH / NO NEW UNIVERSAL MANDATE KEY**

```
DraftIntent = {schema, proposal_id, suggested_action,
  proposed_recipient, proposed_procedure_digest, proposed_params,
  requested_data_scope, requested_asset_limits, source_manifest_digest}
# Unsigned: every field is a request, not authority.
mandate = {mandate_id, principal_id, delegate_id, audience, policy_digest,
  allowed_actions, recipient_rules, purpose_rules, data_scope,
  procedure_digest, runtime_profile_digest, tool_bindings,
  per_asset_limits, fee_limits, budget_window_and_refund_rule,
  budget_authority_id, challenge_policy, expires_at, status_reference}
action_intent = {client_profile: "WWAAA-CLIENT/1.0",
  original_operation_id, principal_id, delegate_id, recipient_authority_id,
  endpoint_binding, action_kind, purpose, data_scope_digest, payload_digest,
  procedure_digest, runtime_profile_digest, execution_params_digest,
  term_cid, prior_offer_or_contract_binding, all_in_asset_limits,
  source_manifest_digest, audience, nonce, expires_at}
authorization = {action_intent_digest, mandate_or_approval_binding}
dispatch_envelope = {action_intent_digest, authorization_digest,
  reservation_ack_digests, current_policy_fence, dispatch_expiry}
# Each immutable object excludes its own digest/signatures.
# A signed approval binds earlier action_intent, never its future envelope.
# Initial acceptance references an offer; follow-on work can bind a contract.
```

**BROKER OUTLINE / NO REMOTE ATOMICITY OR IMPLICIT APPROVAL**

```
op = claim_original_operation(principal, key, proposal_digest)
draft = parse_bounded_proposal_and_bind_runtime_sources(op)
terms = resolve_verify_and_retain_supported_prior_terms(draft)
intent = freeze_action_intent(op, draft, terms)
auth = evaluate_current_mandate_or_exact_approval(intent)
if auth.needs_new_authority: return approval_request(intent.digest)
if not auth.allowed: return bounded_denial_without_effect(op)
acks = reserve_through_actual_owners(op, intent.all_in_asset_limits)
if not acks.ready: return preserve_pending_and_reconcile(op)
require_current_scope_status_versions_and_fences(intent, auth, acks)
sign_dispatch_envelope_and_enqueue_once(intent, auth, acks)
# Dispatch/effect owners recheck; UNKNOWN resumes the original operation.
```

An existing mandate can authorize the exact intent within scope; new permission binds that intent or its explicitly bounded template. Owner reservations follow authorization and precede dispatch. Validate runtime source labels independently of model assertions. Critical semantics fail rather than being stripped. Existing WWAP operation, rights and original-request recovery rules remain controlling. \[[13](references.md#ref-13), [14](references.md#ref-14)\]

Chapter 40 adds an owner manifest, operation and slice bindings, terminal evidence and a private successor journal. Existing signed intent bytes stay immutable.

<a id="page-611"></a>

## Appendix AI.2 / decisive client and exit fixtures

<sub>[PDF page 611](wwaa-master-specification-v5.6.1.pdf#page=633) · section key `client_exit_fixtures`</sub>

**Proposed v5.6.1 application** · [105a / Repair a derivative without erasing history](02-memory-and-provenance.md#page-105a)

Run these against actual broker, renderer, importer and owner adapters; prose conformance is not a passing implementation.

| Fixture | Required result |
| --- | --- |
| CLI-T01 / class-label bypass | A promoted State object or stable Procedure requests a new spend/disclosure. Deny without an applicable mandate; model process cannot read broker secrets or bypass IPC. CLI-001-004. |
| CLI-T02 / familiar attacker | A high-score approved provider injects a wider recipient/data request. Trust cannot grant scope. Unknown recipients require actual new authorization when outside mandate. CLI-005-006. |
| CLI-T03 / concurrent budgets | Two proposals race against USD 2 remaining after USD 3 booked and USD 5 held. At most USD 2 of additional all-in exposure is admitted; UNKNOWN/retries never reset it. CLI-007. |
| CLI-T04 / preview substitution | After approval, change endpoint, data, procedure, fees, term_cid or expiry. Reject mismatched signed bytes/fences; retain original-operation recovery. CLI-008,011-014. |
| CLI-T05 / terminal injection | Chunk ESC/OSC/CSI sequences, carriage returns, title changes, OSC 52 and forged prompts across stream boundaries. Render inertly; no cursor overwrite, clipboard effect or privileged input. CLI-009,011-012. |
| CLI-T06 / visual identity | Use bidirectional controls, invisible characters, confusable petnames and truncated recipients. Preserve exact identity bytes, expose authoritative target and block ambiguous approval. CLI-010-012. |
| CLI-T07 / extension laundering | Add an unknown fee/predicate extension or fetch mutated terms at the same URL. Reject before acceptance; a supported nonbinding annotation cannot alter the signed economics. CLI-013-016. |
| CLI-T08 / bytes without access | Supply a valid hash with missing bytes, ciphertext without recovery authority or a proprietary schema. Report the specific import limit; do not claim self-custody or resume unsupported work. CLI-017-020. |
| CLI-T09 / active exit race | Import a pending capture and its PER/grant history into a second client while the first runs. Fence writers; reconcile the original ID; preserve holds, permissions and versioned status. CLI-018-020. |
| CLI-T10 / hostile canary | Forge a failure report, exceed the live test budget or demand automatic slashing/demurrage. Enforce consent and scope; evaluate evidence locally without inventing financial authority. CLI-021-024. |

Portability vectors include exact canonical manifest bytes, authorized encrypted payloads and recovery route, declared snapshot/catch-up positions, retained pending-operation IDs and status observations. Test real partial refund/cutover only with consenting funded counterparties; restore or compensate through accepted records, never an undocumented rewind.

[← Appendix AH — Network trust and infrastructure](appendix-ah-network-trust-and-infrastructure.md) · [Contents](README.md) · [Appendix AJ — Archive and partition contracts →](appendix-aj-archive-and-partition-contracts.md)
