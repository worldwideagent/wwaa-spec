# Appendix Q — Rights contracts

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Appendix P — Implementation audit](appendix-p-implementation-audit.md) · [Contents](README.md) · [Appendix R — Scarcity contracts →](appendix-r-scarcity-contracts.md)

<a id="page-565"></a>

## Appendix Q.1 / terms, grants and bindings

<sub>[PDF page 565](wwaa-master-specification-v5.6.1.pdf#page=587) · section key `rights_contracts`</sub>

**Proposed v5.6.1 application** · [131a / Who may use the input?](06-information-scarcity-and-supply.md#page-131a)

Canonical terms describe the accepted use; an issued grant binds those terms to an authorized subject and resource.

| Record / scoped key | Required fields and invariants |
| --- | --- |
| rights_terms / issuer + digest | Canonical bytes, rights_profile, schema, actions, subjects/audiences, constraints, duties and critical extensions. Immutable; validated JSON projections are not signing bytes. |
| rights_grant / tenant + grant_id | Issuer/subject, resource scope, exact terms and accepted_contract, parent grant when applicable, branch depth, issuance/validity, duty references and status authority. |
| revision_basis / tenant + revision + binding_id | Explicit selected authority/basis and applicable action context. Multiple grants may exist; alternative selection cannot erase independent controlling conditions. |
| material_snapshot / tenant + snapshot_id | Root revision/digest; complete typed input/edge manifests and capture profile; selected basis/obligation contexts; immutable scope and counts. |
| rights_decision / tenant + operation_id | Request/payload/audience digests, snapshot, selected grant/status/policy versions, result, obligations, expiry, quota/funding references and fencing generation. |

**ILLUSTRATIVE GRANT / TERMS DEFINE SURVIVAL AND STATUS RULES**

```
{
  "rights_profile": "WWAP-RIGHTS/1.0", "grant_id": "grant:17",
  "issuer": "https://publisher.example/identity",
  "subject": "tenant:app-a",
  "resource_scope": {"revision_ids": ["rev:23"]},
  "license_digest": "sha256:<exact-resolved-terms>",
  "accepted_contract": {"kind": "FIXED_QUOTE",
    "quote_digest": "sha256:<quote>",
    "acceptance_digest": "sha256:<acceptance>"},
  "usage_intent_digest": "sha256:<typed-request-intent>",
  "parent_grant_id": null,
  "delegation": {"allowed": false, "remaining_depth": 0},
  "obligations_digest": "sha256:<accepted-duties>",
  "not_before": "2026-11-20T12:00:00Z",
  "expires_at": "2026-12-20T12:00:00Z"
}
# grant_digest hashes the complete canonical grant payload;
# detached signatures and grant_digest itself are excluded.
```

accepted_contract has exactly one variant: FIXED_QUOTE binds quote_digest and acceptance_digest; AUCTION_AWARD binds auction_terms_digest, conditional_bid_digest and auction_award_digest. Reject unknown or hybrid variants. Answer and receipt bind the same contract and grant_id, grant_digest, license_digest plus existing request/allocation/royalty-policy references. Terms never contain their future quote, award or grant digest.

Manifest rights_discovery uses profile, rights_catalog_uri, catalog_digest and catalog_revision. Request usage_intent carries actions, purpose, audience and requested retention/delegation. Existing request_digest covers that object. Template IDs are descriptive references, never substitutes for the exact terms. Enforce tenant-scoped foreign keys and controlled transitions; one mutable license row per revision is insufficient.

> Crypto scope: legacy remains legacy; Chapters 36/38 govern selected assurance and migration.

<a id="page-566"></a>

## Appendix Q.2 / bounded material traversal

<sub>[PDF page 566](wwaa-master-specification-v5.6.1.pdf#page=588) · section key `rights_traversal`</sub>

A complete bounded graph can authorize a checked scope. A truncated, missing or cyclic graph cannot establish permission.

**REFERENCE ALGORITHM / NO SQL IS EXECUTED**

```
def assess_release(view, root, intent, limits):
    # view is a frozen, tenant-scoped capture/dependency snapshot.
    todo, seen, edges = [root], {}, []
    budget = Budget(limits)  # nodes, edges, bytes, elapsed work
    while todo:
        budget.check_time()
        rev = todo.pop()
        if rev in seen: continue
        row = view.require_revision(rev, budget)  # root included
        adj = view.complete_material_edges(rev, budget)
        if not adj.complete: return indeterminate("INCOMPLETE")
        seen[rev] = row
        for edge in adj.items:
            budget.charge_edge(edge)
            require_edge_scope_and_unique_id(edge, row)
            edges.append(edge); todo.append(edge.target_revision)
    if not acyclic(seen, edges): return indeterminate("CYCLE")
    scopes = [root_scope(seen[root])] + edge_scopes(edges)
    obligations = []
    for scope in scopes:  # every edge context, including shared nodes
        d = evaluate_applicable_basis(scope, intent, view)
        if d.kind != "ALLOW": return d
        obligations.extend(d.obligations)
    return intersect_and_check_feasibility(scopes, obligations,
                                          intent, view)
```

| Helper contract | Fail-closed requirement |
| --- | --- |
| Bounded complete loading | Read limits apply before allocation/parsing and while paging. A node/edge/byte/time limit, missing revision or unreadable required metadata returns INDETERMINATE. Never omit an unauthorized edge and call the adjacency complete. |
| Known graph semantics | Use exact immutable revision IDs and the capture profile's material-input edge kinds. Verify complete edge manifests, IDs and counts. The root has an explicit local basis; edge contexts retain their own selected grants and duties. |
| Policy evaluation | Check issuer authority, selected terms/profile, actual action/audience, critical fields, status and obligations. Exceptions produce a typed non-ALLOW result. Missing metadata and SQL NULL never become a default permission. |
| Feasible result | Validate scope compatibility and deduplicate only stable obligation/event identities. Return the exact decision bindings for the dispatch stage; this algorithm does not itself spend or release content. |

Visited-node tracking terminates cyclic walks; a separate cycle check rejects the cycle. There is no silent depth-16 success path. If an implementation adds a depth cap, a nonempty cut frontier is INDETERMINATE. A trusted private policy service may inspect restricted metadata and return a scoped decision without revealing the underlying graph to the caller.

<a id="page-567"></a>

## Appendix Q.3 / dispatch and decisive fixtures

<sub>[PDF page 567](wwaa-master-specification-v5.6.1.pdf#page=589) · section key `rights_fixtures`</sub>

A decision becomes a release permission only after required authority is durably bound to one operation.

**REFERENCE SEQUENCE / EXTERNAL AUTHORIZATION HAS ITS OWN SAGA**

```
op = claim_operation(principal, operation_key, request_digest)
if op.replay: return authorized_status_or_resume_same_guard(op)
draft = freeze_output_and_complete_material_snapshot(op)
decision = assess_release(draft.view, draft.root, intent, limits)
if decision.kind != "ALLOW": return record_nonrelease(op, decision)
refs = obtain_required_quota_and_funding_authority(op, decision)
if not refs.ready: return record_pending_or_denied(op, refs)
with db.short_transaction():
    require_current_versions_fence_and_authority(op, decision, refs)
    record_decision_and_outbox(op, draft.digest, audience, refs)
# Dispatch rechecks expiry/epochs; stale evidence is re-evaluated.
# Every phase/result write matches the current fence and one row.
```

Claim before cache/effect access; replay returns authorized status or resumes the same guard, never an unchecked body. Remote quota/VOUCH authority uses stable keys; UNKNOWN cannot start a replacement charge. Keep remote calls outside SQL transactions. Dispatch only the bound artifact/destination; errors and diagnostics cannot leak refused content.

| Fixture / requirements | Required result |
| --- | --- |
| RGT-T01 / root and missing basis | A restricted root with zero edges is denied; an absent source license/basis is indeterminate. No empty aggregate permits release. RGT-010–012. |
| RGT-T02 / graph completeness | Cycle, missing target, hidden edge, byte/node cap and restriction beyond depth 16 yield no release. Shared nodes do not hide a second edge obligation. RGT-010–012. |
| RGT-T03 / action separation | Evaluation-only cannot train or publish benchmark data; permitted citation with depth 0 remains usable within its separate scope. RGT-004–005. |
| RGT-T04 / delegation race | Sibling grants retain independent depth; finite issuance/use quota cannot be spent twice. Wrong parent, audience or widened terms fail. RGT-005–006. |
| RGT-T05 / incompatible duties | Conflicting confidentiality/credit, 35-unit floors against a 28-unit pool, mismatched assets and duplicate obligation events cannot silently pass. RGT-007–009. |
| RGT-T06 / egress and stale decision | Cache, synopsis, remote prompt, log, stream and audit paths obey the same scope. Changed payload/policy/status or stale worker requires re-evaluation. RGT-011–015. |
| RGT-T07 / accepted contract and cure | Both contract variants pin exact terms; altered award pricing or hybrid variants fail. Catalog edits do not rewrite grants; cure cannot waive third-party duties or erase a finding. Unknown status is not revocation. RGT-003,014,019. |
| RGT-T08 / sentinel limits | Common-source similarity, altered/forged canaries and a truthful alternative license receive review; private receipt mapping and probe budgets remain protected. RGT-016–018. |

[← Appendix P — Implementation audit](appendix-p-implementation-audit.md) · [Contents](README.md) · [Appendix R — Scarcity contracts →](appendix-r-scarcity-contracts.md)
