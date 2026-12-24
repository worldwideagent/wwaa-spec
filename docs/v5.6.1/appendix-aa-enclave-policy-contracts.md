# Appendix AA — Enclave policy contracts

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Appendix Z — Human Continuity funding contracts](appendix-z-human-continuity-funding-contracts.md) · [Contents](README.md) · [Appendix AB — Border contracts →](appendix-ab-border-contracts.md)

<a id="page-593"></a>

## Appendix AA.1 / policies, evidence and allocations

<sub>[PDF page 593](wwaa-master-specification-v5.6.1.pdf#page=615) · section key `enclave_records`</sub>

**Proposed v5.6.1 application** · [233a / Bound evidence, budgets and price](16-pricing-and-abuse-controls.md#page-233a)

Pin immutable local policy separately from mutable activation and money state; reference earlier records without creating hash cycles.

**POLICY CONTRACT / REAL APPROVAL AUTHORITY REMAINS A SEPARATE PREDICATE**

```
enclave_policy = {
  profile: "WWAP-ENCLAVE/1.0", enclave_id, policy_id, revision,
  predecessor_digest, issuer_authority_id, effective_from,
  scope_digest, approval_record_digest, asset_registry_digest,
  compensation_terms_digest, internal_weights_digest, caps_digest,
  treasury_rule_digest, carrying_policy_digest, export_policy_digest
}
# enclave_policy_digest covers canonical immutable policy only.
# Exclude signatures/self-digest, active state and future allocations.
policy_state = {
  enclave_id, scope_id, active_policy_digest, state_version, policy_fence
}
```

| Record / owning contract | Required bindings |
| --- | --- |
| Observation / SPINE | Source/revision, scope and permitted audience, event/unit, clocks, uncertainty and corrections. No compensation multiplier in the observed quantity. |
| Evaluation / EigenVouch or scoped service evaluator | Method/profile, input snapshot, population, baseline, outcome, uncertainty and declared conflicts; separate from compensation policy. |
| Accepted work / COMMERCE | Work/service ID and revision, actual terms, policy digest, unit/window, accepted authority and contribution evidence. |
| Allocation intent / COMMERCE | Original operation, exact accepted terms, input population, policy digest, asset/pool, proposed shares and prior funding/border references where relevant. |
| Allocation / VOUCH | Earlier allocation-intent digest, obligation/funding fence, finite pool reservation, exact beneficiaries, amounts and original payout operations. |
| Portable attestation / scoped issuer | Bounded role/metric claims; exact cohort, export terms and status. PER specifies epoch packages, holder delivery and correction/recovery; it does not alter the internal allocation. |

The asset registry specifies issuer, exponent and redemption conditions. Canonicalize typed records with domain separation; define bounded amounts, times, scopes and revision predicates. Signatures authenticate the accepted body, not the issuer's institutional right to approve it.

An allocation may reference an already issued border_admission_id/digest; an earlier policy or order intent must not hash a future border admission back into itself. Monetary mutations remain VOUCH-owned. Implementation must publish complete schemas and vectors; these are field semantics, not executable production code.

<a id="page-594"></a>

## Appendix AA.2 / fenced changes and acceptance fixtures

<sub>[PDF page 594](wwaa-master-specification-v5.6.1.pdf#page=616) · section key `enclave_atomicity`</sub>

A prospective local rule can change while old obligations retain their original policy and recovery identity.

**RECOVERY SKETCH / SEPARATE AUTHORITIES HAVE NO GLOBAL SQL TRANSACTION**

```
# POLICY OWNER: local transaction; no external side effect.
BEGIN
  claim_original_operation(operation_id, canonical_request_digest)
  lock_policy_state(enclave_id, scope_id, expected_version, fence)
  verify_issuer_approvals_and_effective_window(new_policy)
  append_immutable_policy(new_policy)
  cas_activate(new_policy.digest, next_version, next_fence)
  persist_result_and_outbox()
COMMIT
# RESIDUAL ALLOCATION OWNER: VOUCH; preserve separate wage payables.
BEGIN
  claim_original_operation(payout_operation_id, request_digest)
  lock_pool_and_obligations(expected_funding_fence)
  verify_pinned_terms_and_source_snapshot(allocation_intent)
  reserve_finite_residual_pool_excluding_protected_balances()
  persist_conserved_allocation_payables_and_original_rail_outbox()
COMMIT
# Rail uncertainty retains the original operation and encumbrance.
# Retry returns/reconciles that operation; never re-earn the same work.
```

| Fixture | Required result |
| --- | --- |
| ENCL-T01 / two policy writers | Only the expected revision/fence activates; the loser refreshes and cannot overwrite the accepted policy. |
| ENCL-T02 / retroactive multiplier | Earlier earned pay and external royalty terms remain pinned; a new multiplier applies only to its accepted future scope. |
| ENCL-T03 / protected-money sweep | Residual calculation rejects customer funds, wages, HCE commitments and already reserved external obligations. |
| ENCL-T04 / credit conversion | No automatic public asset or collateral. Unknown conversion reconciles its original funded operation before replacement. |
| ENCL-T05 / R&amp;D allocation | The example yields 3,158 / 5,263 / 1,579 points; caps, all-zero weights and ties follow published rules without minting. |
| ENCL-T06 / disconnection and exit | No live external acknowledgment is fabricated. Departure preserves accepted payables and permitted correction/export paths. |
| ENCL-T07 / lost payout acknowledgment | One earned obligation and original payout identity survive restart; policy activation cannot cause a second debit. |

These fixtures require future implementation. Test ACLs, insufficient funds, conflicting approvals and overlapping windows. Insufficient residual blocks a new discretionary allocation; it does not erase an already earned wage or payable. Separate rollback of unpublished changes from recovery of committed external effects.

<a id="page-595"></a>

## Appendix AA.3 / two controlled ways out

<sub>[PDF page 595](wwaa-master-specification-v5.6.1.pdf#page=617) · section key `enclave_boundary_flow`</sub>

External service and personal evidence portability cross different authority boundaries.

<a id="figure-29"></a>

**[View figure in the PDF](wwaa-master-specification-v5.6.1.pdf#page=617)** · Figure 29. Internal policy consumes observations; it does not rewrite them. Service admission protects external duties, while a separate authorized export lets a holder present scoped history.

**Text in the figure**

- Private evidence and permissions
- Observed work, appraisal and corrections Export terms and protected sources
- Internal allocation policy
- Salaries, R&amp;D, caps and retained margin Changes its eligible internal pool
- Service border / accepted duties
- Rights, responsible party and scope Acknowledged funds and coverage
- Authorized execution export
- Issuer, claim, cohort and status Minimal assertion or qualified proof
- External counterparties
- Accepted service, use and payables Original operations and finite recovery
- Receiving observer
- Verify the stated predicate and rights Apply its own evidence-admission policy
- Neither path exports an internal compensation multiplier as public empirical merit.

| Boundary event | Required preservation |
| --- | --- |
| A service leaves the enclave | Retain the external grant, admitted obligation, responsible counterparty, funding and coverage reservations. Internal policy allocates only its eligible pool. |
| A builder presents past work | Release only the authorized predicate and evidence scope. Keep confidential source material private, preserve status/correction context and let the new verifier assess it. |
| A process or connection fails | Reconcile original operations and preserve funds, rights and pending claims. An offline enclave cannot claim current public settlement or fresh issuer status without the defined evidence. |

The paths may reference one source event without duplicating payment or inventing public demand. PER adds periodic holder delivery; qualified ZK changes presentation, not underlying rights or current-status duties. See Appendix AG.

[← Appendix Z — Human Continuity funding contracts](appendix-z-human-continuity-funding-contracts.md) · [Contents](README.md) · [Appendix AB — Border contracts →](appendix-ab-border-contracts.md)
