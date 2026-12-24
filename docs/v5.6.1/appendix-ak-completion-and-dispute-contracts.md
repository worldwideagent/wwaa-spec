# Appendix AK — Completion and dispute contracts

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Appendix AJ — Archive and partition contracts](appendix-aj-archive-and-partition-contracts.md) · [Contents](README.md) · [Appendix AL — Continuous mesh integration →](appendix-al-continuous-mesh-integration.md)

<a id="page-614"></a>

## Appendix AK.1 / completion, case and protected holds

<sub>[PDF page 614](wwaa-master-specification-v5.6.1.pdf#page=636) · section key `streets_dispute_records`</sub>

**Proposed v5.6.1 application** · [391a / Keep authority current across a handoff](32-continuous-mesh-and-streets.md#page-391a)

Prior contract terms authorize the case procedure; an allegation cannot create a new undisclosed financial power.

**TYPED CASE RECORDS / SEPARATE AUTHORITY AND MONEY**

```
completion_predicate = {type, unit_scope, procedure_or_proof_digest,
  evidence_policy_digest, observation_roles, decision_authority,
  unknown_behavior, notice_challenge_policy, timeout_effect,
  surviving_remedies, dispute_policy_digest}
case_intent = {profile: "WWAP-DISPUTE/1.0", case_id,
  original_operation_id, service_ref, terms_digest,
  completion_predicate_digest, alleged_rule, affected_scope,
  initial_evidence_commitment, reporter_authority_or_channel}
provisional_hold = {case_intent_digest, decision_authority, reason,
  asset_id, exponent, amount, affected_obligations,
  owner_ack_digest, expires_at, extension_release_policy, appeal_ref}
evidence_view = {case_intent_digest, revision, source_grant_digests,
  exact_evidence_manifest_digest, permitted_roles, purpose,
  redaction_policy_digest, key_binding, retention_policy_digest}
# Pin dispute policy before predicate; neither hashes a future case.
# Freeze role/candidate/selection policy before its randomness round.
# Assignment precedes disclosure; the ballot binds the closed view.
BEGIN  # intake/case authority
  deduplicate_report(); verify_scope_standing_and_protection_needs()
  append_intake_decision(); enqueue_narrow_hold_request_if_authorized()
COMMIT
# Money owner separately ACKs exact funds; absence is not a freeze.
# Evidence grants do not grant verdict, payout or source-publication power.
```

| Fixture | Required result |
| --- | --- |
| DSP-T01 / predicate drift | Swap completion procedure, deadline or reviewer after acceptance. Reject unsigned material amendment; retain original rights, evidence and service state. DSP-001-004. |
| DSP-T02 / timeout is not care | Missing visit/condition evidence reaches a generic deadline. Do not infer safe delivery, recipient satisfaction or loss of support eligibility. DSP-003,004,007. |
| DSP-T03 / complaint flood | Duplicate allegations attempt overlapping/all-wallet holds without authority or reserve. Deduplicate and limit actual affected funds; allow protected reporting without a stake. DSP-005-007. |
| DSP-T04 / confidential evidence | A selected reviewer requests the whole private DAG or leaks an allowed view. Enforce scoped grants, record breach evidence and finite reviewable liability; encryption is not leak prevention. DSP-008,009. |

Case, evidence, panel, hold and money states are independently versioned. A provisional-hold deadline does not release another payment-UNKNOWN reservation or extinguish an accepted obligation. Completion Type 3 requires actual adjudication authority, not a generic model majority.

<a id="page-615"></a>

## Appendix AK.2 / selected panels and recoverable ballots

<sub>[PDF page 615](wwaa-master-specification-v5.6.1.pdf#page=637) · section key `streets_dispute_ballots`</sub>

The complete context is committed before opening; a later appeal references the earlier decision without rewriting it.

**COMMIT-REVEAL SKETCH / NOT A BRIBERY-RESISTANCE PROOF**

```
selection_intent = {case_intent_digest, round_id,
  eligibility_policy_digest, candidate_snapshot_digest,
  evidence_snapshot_digest, graph_snapshot_digest, status_as_of,
  coverage_manifest_digest, exclusions, randomness_round_ref,
  replacement_order}  # Freeze before this round reveals its seed.
# evidence_snapshot commits prior inputs, not future granted views.
selection_record = {selection_intent_digest, verified_seed_digest,
  selected_reviewer_ids, authority_id, original_operation_id}
assignment = {selection_record_digest, scoped_roles, terms_digest,
  authority_id, signature}
ballot_context = {domain: "wwap-dispute-vote/1", case_id, round_id,
  policy_digest, evidence_manifest_digest, assignment_digest, signer}
commitment = SHA256(canonical({context: ballot_context, verdict,
  remedy_digest, salt: random_32_bytes}))
# Exact types/encoding, high-entropy salt and signatures are mandatory.
BEGIN  # round authority
  verify_assignment_phase_and_original_operation()
  accept_one_immutable_commitment(); append_auditable_receipt()
COMMIT
# Close/fence commitment set; then open the declared reveal window.
BEGIN
  validate_opening_against_frozen_context_and_commitment()
  append_reveal_once(); tally_only_under_pinned_quorum_rules()
COMMIT
# Missing opening != a vote; retain INCONCLUSIVE/INSUFFICIENT_PANEL.
# Decision -> scoped appeal -> independent remedy authorization.
# VOUCH consumes named remaining cover once using original award keys.
```

| Fixture | Required result |
| --- | --- |
| DSP-T05 / selected cartel | Change candidates after seed disclosure, reroll, hide a known control link or buy weight with stake. Reject unsupported selection/authority; unknown links remain explicit. DSP-010,011,016. |
| DSP-T06 / ballot manipulation | Use a small/reused salt, swap case/evidence/round, replay an opening or withhold the final reveal. Enforce binding and declared missing-vote rules; do not claim simultaneous disclosure or no bribery. DSP-012-014. |
| DSP-T07 / appeal access | An unaffordable 2x requirement blocks a protected case, or prior reviewers return under aliases. Apply accepted assistance/escalation and conflict rules; report insufficient independence. DSP-015,016. |
| DSP-T08 / reversed decision | Overturn an honest decision on new facts; retry an award or seek USD400 from USD300 cover. No automatic panel forfeiture, duplicated debit or invented USD100. DSP-017,018. |

Release requires real encoders, verifiers, state stores, adversarial selection/reveal schedules and crash/retry traces. Randomness validity, private-evidence authority, correct tally and correct real-world judgment remain separate assurance claims.

> Crypto scope: legacy remains legacy; Chapters 36/38 govern selected assurance and migration.

[← Appendix AJ — Archive and partition contracts](appendix-aj-archive-and-partition-contracts.md) · [Contents](README.md) · [Appendix AL — Continuous mesh integration →](appendix-al-continuous-mesh-integration.md)
