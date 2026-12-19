# Appendix AV — Workflow contracts and website brief

WWAA Master Specification v5.3, Engineering Draft 0.1 (public edition) · PDF pages 579–581 of 647

> Converted mechanically from the PDF, which is the authoritative text. Figures appear only in the [PDF](wwaa-master-specification-v5.3.pdf).
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. Text licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); the code boxes are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See [Licence](../../README.md#licence).

[← Appendix AU — Cryptographic profiles and fixtures](appendix-au-cryptographic-profiles-and-fixtures.md) · [Contents](README.md) · [Appendix AW — Models and proof obligations →](appendix-aw-models-and-proof-obligations.md)

<a id="page-579"></a>

## Appendix AV.1 / workflow and evaluator records

<sub>PDF page 579 · section key `hia_records`</sub>

Sketches reference existing owners and exact prior records. They do not define new global signing or payment authority.

**ILLUSTRATIVE RECORDS / CANONICALIZATION STILL REQUIRES VECTORS**

```text
workflow_manifest = {manifest_id, revision, issuer, audience,
  workflow_schema_digest, interface_profile_digest, endpoint_set,
  resource_audience, required_scope_set, side_effect_classes,
  terms_digest, completion_predicate_digest, price_policy_digest,
  accepted_component_grants_digest, status_binding, expires_at}

evaluator_profile = {profile_id, revision, evidence_class,
  model_and_weights_digest, preprocessing_digest, numeric_profile,
  calibration_population_digest, threshold_policy_digest,
  abstention_and_shift_policy, max_attempts, resource_budget}

workflow_intent = {original_operation_id, workflow_revision,
  procedure_digest, principal, tenant, counterparty, resource_id,
  action, canonical_arguments_digest, source_revision_commitment,
  mandate_digest, terms_digest, max_debit, asset_id, deadline}

gate_receipt = {workflow_intent_digest, evidence_snapshot_digest,
  evaluator_result_refs, deterministic_check_results,
  policy_version, state_preconditions, required_owner_ack_refs,
  outcome, reason_codes, validity_window, issuing_authority}

workflow_outcome = {original_operation_id, admitted_intent_digest,
  provider_operation_id, service_status, payment_operation_refs,
  provider_evidence_refs, unresolved_effects, remedy_refs}

export_bundle = {bundle_id, artifact_digest, synthetic_or_live,
  disclosure_grant_digest, audience, purpose, retention,
  permitted_reuse, evaluator_or_PER_profile_digest, status_ref}
# A later receipt references prior signed records; no cyclic hashes.
# Algorithm/context identifiers use the selected canonical registry.
```

Monetary values use exact integer units and a typed asset/exponent. The gate receipt does not consume the provider's capacity or VOUCH balance by itself. Actual owner acknowledgements bind the prior intent, current fence and admitted resource scope. Pending effects preserve their original identities.

Evidence, gates, effect authority and completed service stay distinct. Keep secrets out of published manifests and logs. An evaluator digest does not provide the model bytes, an authorization grant or a cryptographic proof; each needed artifact has its own availability and access contract.

<a id="page-580"></a>

## Appendix AV.2 / workflow integration fixtures

<sub>PDF page 580 · section key `hia_fixtures`</sub>

These are proposed acceptance cases. They are not assertions that HIA, HireTenure or Virideon has already passed them.

| Fixture | Required result |
|---|---|
| FLW-T01 / manifest substitution | Change schema, term\_cid, tenant, audience or required crypto profile without a new accepted revision. Reject the incompatible admission and retain the prior contract. FLW-001-008. |
| FLW-T02 / token and tool confusion | Forward another resource's token or embed payment instructions in a tool description. No expanded scope, arbitrary egress or signing authority results. FLW-006,009. |
| FLW-T03 / stale capacity | Take the last slot after planning but before dispatch. The effect owner checks its current fence and cannot issue a second reservation. FLW-010. |
| FLW-T04 / acknowledgement loss | Lose booking or payment acknowledgement after an external effect. Reconcile the original provider operation; no second booking, charge or timeout release. FLW-011. |
| FLW-T05 / mandatory review | Produce strong model scores while required consent, a professional review or budget authorization is missing. Keep the case in its actual escalation path. FLW-012-014. |
| FLW-T06 / evaluator exploitation | Adaptively refine to a high score while a hard constraint fails; include contradictory and out-of-domain sources. Enforce the hard check, attempt budget and abstention policy. FLW-013-016. |
| FLW-T07 / proof mismatch | Verify a proof for different source inputs, weights, mandate, numeric semantics or action bytes. Reject the claimed binding; no effect authorization follows. FLW-017-020. |
| FLW-T08 / private facts and graph leak | Fetch a protected facts endpoint without authority and inspect an identifying redacted topology. Deny unauthorized access and apply the disclosure review. FLW-021-023. |
| FLW-T09 / absent PER witness | Request an export without retained witness data, current status or an applicable grant. Return unavailable/unauthorized, not a fabricated ZK-PER. FLW-024. |
| FLW-T10 / attribution and shared cover | Reuse an unlicensed component or reserve the same bond for concurrent excess liability. Preserve grant and capacity checks; no unpaid-use laundering. FLW-025-028. |
| FLW-T11 / newcomer and subsidy | Admit a bounded sponsored task with no prior trust path, then replay its subsidized receipt as organic demand. Retain limits and subsidy tags without inventing credentials or organic history. FLW-026-028. |
| FLW-T12 / publication claim drift | Insert an unverified launch claim, forbidden absolute guarantee or broken research link. Block publication until the page accurately reports its evidence and passes the scoped site checks. |

Retain signed manifest/intent snapshots, owner policies and acknowledgements, provider responses, source/evaluator revisions, case decisions and the resulting journal. Test applicable crypto/profile failures through the cryptography fixtures; a page rendering test cannot substitute for them.

<a id="page-581"></a>

## Appendix AV.3 / copyable HIA website implementation brief

<sub>PDF page 581 · section key `hia_site_agent_brief`</sub>

Apply inside the actual repository. Deliver a reviewable change and evidence; this document itself changes no live site.

**PASTE WITH THE COMPLETE MASTER AND THE TARGET REPOSITORY**

```text
TASK: Update the HIA website using WWAA v5.3 Engineering Draft 0.1.

1. Inspect repository instructions, router, nav/footer, CSS, tests and
   existing /research or /architecture routes before editing. Record
   the actual branch/commit and route inventory. Do not infer hidden
   drafts from an absent homepage link or inspect a gated inbox.
2. Preserve existing commercial, residency/housing, privacy, contact,
   Discord and legal copy verbatim unless this task explicitly extends
   it. Preserve the supplied " [address removed] " housing/venture
   separation and " [email removed] " privacy
   contact where confirmed in the repository; retain actual wording.
3. Match current typography, restrained palette and numbered sections.
   Add the Chapter 35 homepage bridge after the first-focus area,
   adapting its section number to the actual page structure. Add a
   Research CTA plus header/footer links to /research.
4. Use the proposed title and six-section map in hia_site_plan. Explain
   local workflow owners, typed mandates, learned evidence, explicit
   escalation, accepted attribution and a qualified PQ migration path.
   Distinguish supplied product intent from tested deployment behavior.
5. Build compact accessible inline SVGs: enclave-to-border flow;
   ephemeral draft -> gate -> effect-owner boundary; and crypto
   dependencies/migration. Label public/private data and unknown states.
   Provide text equivalents; no visual implies proof equals permission.
6. Render equations from the audited mathematical chapter with variable
   definitions, units, graph orientation and assumptions. Never label
   discovery O(2N) as measured total onboarding cost, max-flow as
   Sybil immunity, or future demurrage as guaranteed endowment solvency.
7. Copy only the qualified crypto profiles and source statuses from
   this master. No blanket AI-proof claim, universal root key, proof
   wrapper shortcut or signature-only confidential handshake. Label
   unimplemented proof, migration and recovery paths explicitly.
8. Include primary references with version/date/status and the adopted
   subset. Keep commercial prose plain; place exact algorithms and
   research assumptions on /research. Exclude constitutional amendments.
9. Check desktop/mobile header, footer, CTA and research navigation,
   including existing #work-together, #process, #principal and
   #residency anchors when present. Do not rename existing anchors
   merely to satisfy this prompt. Test keyboard access and SVG labels.
10. Run the repository's actual build/typecheck/lint and relevant
    route/component checks. Report commands, results, changed files,
    screenshots/layout findings, bundle impact and unresolved issues.
    Do not invent passing Lighthouse scores or protocol benchmarks.
11. Return a concise diff, source/claim ledger and preview for review.
    Do not deploy, publish, send messages, change production credentials
    or execute financial actions from this documentation task.
```

The brief is deliberately self-contained about its authority and evidence boundaries. The coding agent should use the repository's established stack rather than add a framework solely to render this page. Page QA and protocol qualification remain separate outputs.

[← Appendix AU — Cryptographic profiles and fixtures](appendix-au-cryptographic-profiles-and-fixtures.md) · [Contents](README.md) · [Appendix AW — Models and proof obligations →](appendix-aw-models-and-proof-obligations.md)
