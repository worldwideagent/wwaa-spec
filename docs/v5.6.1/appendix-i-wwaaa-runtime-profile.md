# Appendix I — WWAAA runtime profile

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Appendix H — Routing implementation](appendix-h-routing-implementation.md) · [Contents](README.md) · [Appendix J — Commons and interoperability contracts →](appendix-j-commons-and-interoperability-contracts.md)

<a id="page-529"></a>

## Appendix I.1 / local application configuration

<sub>[PDF page 529](wwaa-master-specification-v5.6.1.pdf#page=549) · section key `edge_config`</sub>

**Proposed v5.6.1 application** · [391a / Keep authority current across a handoff](32-continuous-mesh-and-streets.md#page-391a)

Illustrative wwaaa.toml for a prepared local environment. These keys define a proposed profile, not an existing released CLI.

**PROPOSED TOML / SECRETS AND FUNDING AUTHORITY ARE EXTERNAL**

```
profile = "wwaaa-edge-v0"
tenant_id = "11111111-1111-4111-8111-111111111111"
issuer_id = "did:web:node.example"
policy_revision = "local-policy-0001"
[service]
ui_bind = "127.0.0.1:7780"
mcp_bind = "127.0.0.1:7781"
auth_secret_ref = "os-secret-store:wwaaa/session"
allowed_origins = ["http://127.0.0.1:7780"]

[storage]
driver = "postgresql"
dsn_env = "WWAAA_DATABASE_DSN"
# Alternative profile: SQLite on a supported local filesystem.

[inference]
mode = "local-only"
remote_fallback = false
[ingest]
follow_symlinks = false
exclude = ["**/.ssh/**", "**/.aws/**", "**/.gnupg/**", "**/.env*",
           "**/*.pem", "**/*.key", "**/Keychains/**", "**/Cookies*"]
max_file_bytes = 52428800
reconcile_seconds = 3600
notes_branch = "auto/ingest"
promote_state = false
publish_synopsis = false

[recruit]
mesh = "configured-peers"
web = "disabled-until-approved"
rfk = "draft-only"
unresolved_threshold = 3

[funding]
asset = "fiat:USD"
max_task_units = "100000"
source_grants = "disabled-until-funded"
```

| Approved root | Compartment | Initial publication behavior |
| --- | --- | --- |
| /data/personal | private | Local drafts only. |
| /data/team | mesh | Export preview; named mesh audience. |
| /data/advisory | public-advisory | Explicit synopsis/service approval first. |

Configure roots through a validated administrator-owned policy record; the rows above are examples, not implied access grants. tenant_id maps to the ledger tenant UUID; issuer_id is a public identity. fiat:USD uses exponent 6 in this profile, so 100000 units = $0.10. A ceiling supplies no funds. Parser isolation, Host/Origin checks, capability scopes and a real funding account are additional release requirements.

<a id="page-530"></a>

## Appendix I.2 / capture and organization loop

<sub>[PDF page 530](wwaa-master-specification-v5.6.1.pdf#page=550) · section key `edge_algorithm`</sub>

Pin source and policy revisions around slow work. Reconcile inventory without letting interrupted scans create false deletions.

**REFERENCE PSEUDOCODE / ADAPTERS MUST IMPLEMENT THE NAMED GUARDS**

```
def capture_hint(root_id, path_hint, observation_id):
    policy = authority.active_ingest_policy(root_id)
    handle = open_contained(root_id, path_hint, policy)
    snapshot = bounded_snapshot_or_resume(observation_id, handle, policy)
    parsed = isolated_extract(snapshot, policy)
    admission = trusted_scan_and_admit(snapshot, parsed, policy)
    if not admission.allowed:
        return record_quarantine_metadata(observation_id, admission.reason_code)
    with db.short_transaction():
        require_active_policy(policy.revision)
        revision = append_capture_idempotently(
            observation_id, root_id, snapshot.digest, snapshot.source_identity,
            parsed.extractor_version, policy.root_compartment)
        record_source_times_separately(revision, snapshot, parsed)
        enqueue_organization(revision, policy.revision)

def organize(job):
    inputs = load_exact_permitted_revisions(job)
    candidates = local_models.propose_notes_and_typed_candidates(inputs)
    with db.short_transaction():
        require_inputs_still_eligible(inputs)
        require_active_policy(job.policy_revision)
        append_draft_candidates(candidates, inputs)
        # No State promotion or synopsis export occurs here.

def reconcile_root(root_id):
    scan = begin_inventory_generation(root_id)
    for observed in complete_bounded_walk(scan):
        record_seen_and_enqueue_capture(scan, observed)
    if scan.completed_without_unhandled_error:
        with db.short_transaction():
            require_current_root_policy_and_scan_generation(scan)
            mark_missing_with_source_version_cas(scan.baseline)
    else:
        retain_previous_availability_and_schedule_repair(scan)

# Every export rechecks current audience, rights and dependency status.
# Every promotion uses the existing privileged expected-head transaction.
```

A durable observation_id binds one capture to its snapshot; retries reuse it, while later observations create new Episodes even if bytes recur A-B-A. Blob deduplication never rewrites capture timestamps. Scan version checks protect newer observations. Parser output cannot assign authority or compartments. Keep capture, filesystem, source-asserted and record times distinct; unknown semantic times stay unknown.

Required fixtures: path escape and symlink replacement, partial writes, parser exhaustion, watcher overflow, interrupted scans, private-root reclassification while a worker runs, secret-bearing outbound questions, contradictory near-duplicates and model output attempting to change policy. Additional workers, vector search and clustering are optional projections of committed evidence.

[← Appendix H — Routing implementation](appendix-h-routing-implementation.md) · [Contents](README.md) · [Appendix J — Commons and interoperability contracts →](appendix-j-commons-and-interoperability-contracts.md)
