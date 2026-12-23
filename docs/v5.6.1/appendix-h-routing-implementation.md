# Appendix H — Routing implementation

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Appendices A–G — Concrete contracts](appendices-a-g-concrete-contracts.md) · [Contents](README.md) · [Appendix I — WWAAA runtime profile →](appendix-i-wwaaa-runtime-profile.md)

<a id="page-524"></a>

## Appendix H.1 / Interest-Consult

<sub>[PDF page 524](wwaa-master-specification-v5.6.1.pdf#page=544) · section key `route_envelope`</sub>

**Proposed v5.6.1 application** · [279a / Decide what a receipt can establish](21-cooperative-compute.md#page-279a)

An origin-signed request expresses constraints; an authenticated hop wrapper carries mutable forwarding state.

**ILLUSTRATIVE SIGNED CONTENT / LIMITS ARE EXAMPLE POLICY**

```
{
  "profile": "wwap-route-reference-0.1",
  "request_id": "e7a1d62f-34ac-4be1-8f13-924b2a8a0c50",
  "mesh_id": "aps-pilot",
  "namespace_id": "org-policy-v1",
  "name_components": ["org", "example", "lab", "beamline-ops"],
  "query_digest": "sha256:<canonical-plaintext-query>",
  "payload_ref": "opaque:caller-authorized-query",
  "semantic_profile": null,
  "required_proof": ["signed-assertion-v1"],
  "trust_policy_digest": "sha256:<local-policy>",
  "rights_policy_digest": "sha256:<audience-and-purpose>",
  "max_total": {"asset_id": "fiat:USD",
                "amount": "15000", "exponent": 6},
  "max_route_fee": {"asset_id": "fiat:USD",
                    "amount": "0", "exponent": 6},
  "max_status_age_seconds": 30,
  "max_hops": 6,
  "max_contact_attempts": 8,
  "expires_at": "2026-11-19T20:30:00Z",
  "nonce": "<unpredictable-one-use-value>",
  "mode": "rendezvous",
  "coalescing_profile": "free-public-read-v1",
  "caller_authority_ref": "opaque:scoped-credential"
}
```

The request digest excludes only its enclosing self-digest and signature. Query, rights, trust-policy and all other nested digest values remain covered. Responses bind that request digest; changed-body reuse conflicts. This public-query example uses a plain query hash. Private profiles need a scoped commitment or encrypted payload to limit guessing.

| Hop wrapper | Validation |
| --- | --- |
| attempt_id, incoming face, remaining_hops, reply capability | Authenticated per hop; decrement within the signed origin cap. Detect replay/loops and expire reply rights. A nonce alone is not complete replay protection. |
| discovery quota / delegation | A trusted coordinator enforces global contact/fee budgets. Branches receive disjoint allowances; do not replicate the full budget into every branch. |
| referral or quote response | Bind publisher identity, exact endpoint, audience, capabilities, quote terms, request digest and expiry. Authenticate the publisher under local policy before acceptance. |

Illustrative expiry is a schema example. Absolute times require a defined clock-skew policy; use local monotonic time for elapsed deadlines. Anonymous discovery, delegated authorization and paid consultation are separate negotiated profiles.

> Crypto scope: legacy remains legacy; Chapters 36/38 govern selected assurance and migration.

<a id="page-525"></a>

## Appendix H.2 / EFIB storage

<sub>[PDF page 525](wwaa-master-specification-v5.6.1.pdf#page=545) · section key `route_efib_sql`</sub>

PostgreSQL with optional ltree. Preserve signed evidence separately from mutable local routing observations.

**SCHEMA SKETCH / TENANT ROLES, RLS AND VALIDATION REQUIRED**

```
CREATE EXTENSION IF NOT EXISTS ltree;

CREATE TABLE route_face (
  tenant_id uuid NOT NULL, mesh_id text NOT NULL,
  face_id uuid NOT NULL,
  peer_id text NOT NULL,
  endpoint text NOT NULL,
  state text NOT NULL CHECK (state IN ('ready','blocked','unknown')),
  srtt_ms double precision CHECK (srtt_ms >= 0),
  measured_at timestamptz,
  PRIMARY KEY (tenant_id, mesh_id, face_id)
);

CREATE TABLE route_advert (
  tenant_id uuid NOT NULL, mesh_id text NOT NULL,
  advert_id uuid NOT NULL,
  face_id uuid NOT NULL,
  issuer_id text NOT NULL,
  namespace_id text NOT NULL,
  prefix ltree NOT NULL,
  sequence bigint NOT NULL CHECK (sequence >= 0),
  expires_at timestamptz NOT NULL,
  evidence_digest bytea NOT NULL,
  evidence_ref text NOT NULL,
  verify_state text NOT NULL,
  verifier_policy_digest bytea NOT NULL,
  PRIMARY KEY (tenant_id, mesh_id, advert_id),
  FOREIGN KEY (tenant_id, mesh_id, face_id)
    REFERENCES route_face (tenant_id, mesh_id, face_id)
);
CREATE INDEX route_advert_prefix
  ON route_advert USING gist (prefix);
CREATE INDEX route_advert_scope
  ON route_advert (tenant_id, mesh_id, namespace_id, expires_at);
```

The sketch stores one locally admitted next-hop candidate per advertisement row. A production schema normalizes immutable origin advertisements from multiple peer paths and records tombstones/high-water sequences independently, so deleting an expired candidate cannot permit replay of an older advertisement. Enforce digest length, signed-schema limits, signer authorization and sequence conflict rules before admission.

Encode path components reversibly into ltree labels under a pinned canonicalization profile; never substitute dots for slashes without escaping. Scope lookup and current admission by tenant, mesh and namespace. Configure row-level security and separate router roles: routing cannot write State heads or financial postings. ltree supplies hierarchy operators/indexes, not namespace trust. \[[63](references.md#ref-63)\]

The HTTP handler uses bound parameters and short transactions. Network calls, signature retrieval and model inference run outside database locks. PostgreSQL 17 is the reference baseline here; pin tested extension and driver versions.

<a id="page-526"></a>

## Appendix H.3 / prefix and vector lookup

<sub>[PDF page 526](wwaa-master-specification-v5.6.1.pdf#page=546) · section key `route_query_sql`</sub>

Optional local vector search accelerates candidate generation; every returned candidate still passes current policy.

**POSTGRESQL OPTIONAL INDEX PROFILE / PARAMETERIZED SQL**

```
-- Parameters: tenant, mesh, namespace, encoded name, limit.
SELECT a.advert_id, a.issuer_id, a.face_id, nlevel(a.prefix) AS depth
FROM route_advert a
JOIN route_face f USING (tenant_id, mesh_id, face_id)
WHERE a.tenant_id = $1 AND a.mesh_id = $2 AND a.namespace_id = $3
  AND a.prefix @> $4::ltree
  AND a.expires_at > CURRENT_TIMESTAMP
  AND a.verify_state = 'eligible' AND f.state = 'ready'
ORDER BY depth DESC, a.advert_id
LIMIT $5;

-- Optional synopsis profile; 384 is an illustrative dimension.
CREATE EXTENSION IF NOT EXISTS vector;
CREATE TABLE route_synopsis (
  tenant_id uuid NOT NULL, mesh_id text NOT NULL,
  advert_id uuid NOT NULL,
  ordinal integer NOT NULL CHECK (ordinal >= 0),
  profile_id text NOT NULL,
  centroid vector(384) NOT NULL,
  PRIMARY KEY (tenant_id, mesh_id, advert_id, ordinal),
  FOREIGN KEY (tenant_id, mesh_id, advert_id)
    REFERENCES route_advert (tenant_id, mesh_id, advert_id)
);
CREATE INDEX route_synopsis_public384
  ON route_synopsis USING hnsw (centroid vector_cosine_ops)
  WHERE profile_id = 'public384-v1';

SELECT advert_id, centroid <=> $3::vector AS distance
FROM route_synopsis
WHERE tenant_id = $1 AND mesh_id = $2 AND profile_id = 'public384-v1'
ORDER BY centroid <=> $3::vector
LIMIT $4;
```

The profile identifier resolves to a signed model/preprocessing/dimension/metric definition. Reject wrong dimensions, NaN/infinite values and zero-norm vectors for cosine search. Do not mix incompatible embedding spaces in one ranking. Separate publication and query authorization from this index.

After retrieval, join current advertisement status, issuer policy and rights; apply hard gates and select the longest eligible prefix or approved semantic candidates. A bounded LIMIT can miss eligible alternatives: use keyset continuation or report exhaustion of the candidate budget. Never claim that a truncated shortlist proves NO_EXPERTISE.

pgvector uses exact search by default; HNSW trades recall for speed, and filtering can reduce an approximate shortlist. Retain an exact qualified-candidate baseline, measure post-filter recall and use an explicit retry/fallback policy. For an initial small mesh, exact local search may be sufficient. \[[64](references.md#ref-64)\]

This SQL is illustrative. It does not implement VecDHT membership, learned model epochs, remote synopsis exchange or ZeroRAG topology adaptation.

<a id="page-527"></a>

## Appendix H.4 / pending work and waiters

<sub>[PDF page 527](wwaa-master-specification-v5.6.1.pdf#page=547) · section key `route_pct_sql`</sub>

A durable group owner coordinates computation; each caller retains its own request identity and delivery rights.

**ILLUSTRATIVE RELATIONAL CORE / EXISTING LEDGER AND OUTBOX REUSED**

```
CREATE TABLE route_pending (
  tenant_id uuid NOT NULL, mesh_id text NOT NULL,
  group_id uuid NOT NULL,
  coalescing_key bytea NOT NULL, group_digest bytea NOT NULL,
  phase text NOT NULL CHECK (phase IN
    ('OPEN','DISPATCHED','UNKNOWN','RESULT_READY','CLOSED')),
  lease_owner uuid, lease_generation bigint NOT NULL DEFAULT 0,
  lease_until timestamptz, deadline timestamptz NOT NULL,
  upstream_operation_id text, result_ref text,
  PRIMARY KEY (tenant_id, mesh_id, group_id)
);
CREATE UNIQUE INDEX route_one_active_group
  ON route_pending (tenant_id, mesh_id, coalescing_key)
  WHERE phase IN ('OPEN','DISPATCHED','UNKNOWN','RESULT_READY');

CREATE TABLE route_waiter (
  tenant_id uuid NOT NULL, mesh_id text NOT NULL,
  request_id uuid NOT NULL,
  group_id uuid NOT NULL, request_digest bytea NOT NULL,
  principal_ref text NOT NULL, reply_capability_hash bytea NOT NULL,
  deadline timestamptz NOT NULL,
  state text NOT NULL, hold_id uuid,
  PRIMARY KEY (tenant_id, request_id),
  FOREIGN KEY (tenant_id, mesh_id, group_id)
    REFERENCES route_pending (tenant_id, mesh_id, group_id)
);

CREATE TABLE route_attempt (
  tenant_id uuid NOT NULL, mesh_id text NOT NULL,
  attempt_id uuid NOT NULL,
  group_id uuid NOT NULL, face_id uuid NOT NULL,
  economic_operation_id text, outcome text NOT NULL,
  deadline timestamptz NOT NULL,
  PRIMARY KEY (tenant_id, attempt_id),
  FOREIGN KEY (tenant_id, mesh_id, group_id)
    REFERENCES route_pending (tenant_id, mesh_id, group_id),
  FOREIGN KEY (tenant_id, mesh_id, face_id)
    REFERENCES route_face (tenant_id, mesh_id, face_id)
);
```

Atomically join/create the group and add an authorized waiter. A prior request ID must match its digest/principal. Uniqueness conflicts retry the join transaction. Reconcile uncertainty before closing or releasing holds; retain idempotency history beyond the remote retry horizon.

Lease takeover increments a fencing generation. Persist an attempt plus outbox command before dispatch; workers use a stable upstream idempotency key. Database fencing alone cannot stop an old remote worker, so the publisher must deduplicate effects. If it cannot, mark the attempt UNKNOWN and reconcile instead of assuming a safe retry.

The reused operation journal preserves publisher identity, immutable request/contract digest and stable upstream key/provider reference. A face is only a next hop. Cache/status, admission and paid-allocation records are additional. VOUCH alone authorizes holds, captures, reversals and royalties.

<a id="page-528"></a>

## Appendix H.5 / forwarding coordinator

<sub>[PDF page 528](wwaa-master-specification-v5.6.1.pdf#page=548) · section key `route_algorithm`</sub>

Pseudocode separates admission, routing, economic acceptance and local evidence ingestion.

**REFERENCE PSEUDOCODE / ALL ERROR PATHS REQUIRE DURABLE OUTCOMES**

```
def route_interest(req, peer):
    authenticate_and_validate_scope_policy_limits(req, peer)
    with db.short_transaction():
        op = claim_id_digest_principal_or_conflict(req, peer)
    if op.completed:
        return redeliver_recorded_outcome_with_current_checks(op)
    if op.has_group:
        return resume_authenticated_group_status(op)
    cached = lookup_exact_cache_candidate(req)
    if cached and verify_current_rights_status(cached, req):
        with db.short_transaction():
            winner = commit_cache_outcome_CAS(op, cached)
        return redeliver_recorded_outcome_with_current_checks(winner)

    with db.short_transaction():
        group, waiter = join_or_resume_group(op, strict_key(req))
        fence = claim_lease_generation(group)
    if fence is None:
        return authenticated_operation_status(waiter)
    candidates = get_candidates_and_apply_current_hard_gates(req)
    for candidate in bounded_policy_order(candidates, req):
        with db.short_transaction():
            require_fence_phase_and_no_uncertain_effect(group, fence)
            attempt = insert_fenced_attempt_outbox(group, fence, candidate)
        reply = dispatch_stable_key_outside_transaction(attempt)
        verify_origin_response_and_request_binding(reply)
        with db.short_transaction():
            require_current_fence_and_phase(group, fence)
            outcome = record_fenced_reply_and_deliveries(group, fence, reply)
        if outcome.is_unknown:
            return reconcile_original_operation(attempt)
        if outcome.is_referral_or_quote:
            return resolve_per_waiter_offers(group, reply)
        if outcome.has_permitted_shared_result:
            return current_waiter_delivery(waiter)
    with db.short_transaction():
        return record_fenced_bounded_failure(group, fence)

# Every fenced write checks expected generation/phase and row count.
# Lost replies become UNKNOWN; no new purchase follows a timeout.
```

The group digest covers reusable work; each waiter retains its own request digest. A caller-specific quote cannot satisfy other waiters: shared discovery supplies a verified publisher candidate, then each caller obtains its own bound offer. A reusable result has an origin-authorized audience and separate delivery bindings. Private work and paid groups use separate authorized paths.

All helpers recheck current operation/phase and return a winning concurrent outcome instead of overwriting it. Every coordinator transition uses its fencing generation; zero affected rows means lease loss. Late remote observations enter a deduplicating inbox for the current owner to reconcile. Publisher idempotency remains necessary because database fencing cannot stop dispatched work.

Required fixtures include duplicate concurrent waiters, changed-body replay, owner crash before/after dispatch, a late response after failover, unlicensed cache reuse, stale/withdrawn result, wrong embedding profile, fake prefix delegation and retry after paid acceptance.

[← Appendices A–G — Concrete contracts](appendices-a-g-concrete-contracts.md) · [Contents](README.md) · [Appendix I — WWAAA runtime profile →](appendix-i-wwaaa-runtime-profile.md)
