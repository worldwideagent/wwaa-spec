# Appendix L — Origin evidence contracts

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Appendix K — Compute contracts](appendix-k-compute-contracts.md) · [Contents](README.md) · [Appendix M — Clearing contracts →](appendix-m-clearing-contracts.md)

<a id="page-538"></a>

## Appendix L.1 / bind the complete claim

<sub>[PDF page 538](wwaa-master-specification-v5.6.1.pdf#page=558) · section key `origin_contract`</sub>

**Proposed v5.6.1 application** · [131a / Who may use the input?](06-information-scarcity-and-supply.md#page-131a)

An opening proves inclusion of a specified claim in a prior commitment. It does not prove that the claimant created the underlying work.

| Sealed header / immutable | Required binding |
| --- | --- |
| Identity and source | Schema; tenant, object and revision; exact source SHA-256 and size; capture event; observed/recorded times; claimed valid time or unknown. |
| Extraction context | Extracted-text and span-map digests; full profile digest covering parser, normalization, model, tokenizer, runtime and parameters; per-modality status and counts. |
| Feature records | Kind and ordinal; source coordinate system/span; complete feature value and context. Bind full facts and citation occurrences, not only retrieval buckets. |
| Tree contract | Header is leaf 0; features occupy a validated deterministic order. Commit leaf count and tree version; the root and detached signature are outside their own hashed inputs. |

**REFERENCE COMMITMENT / INPUT VALIDATION AND PROOF CODE REQUIRED**

```
from hashlib import sha256
from hmac import digest as hmac_digest
from rfc8785 import dumps as jcs  # pinned, conformance-tested
H = lambda b: sha256(b).digest()
U64 = lambda n: n.to_bytes(8, "big", signed=False)

def leaf(K, binding, index, kind, payload):
    salt = hmac_digest(K, b"origin/salt/v0:" + binding
                       + U64(index), "sha256")
    body = {"binding": binding.hex(), "index": index,
            "kind": kind, "payload": payload}
    return H(b"\x00" + jcs(body) + salt)

def tree(xs):  # largest-power split; never duplicate last leaf
    if len(xs) == 1: return xs[0]
    k = 1 << ((len(xs) - 1).bit_length() - 1)
    return H(b"\x01" + tree(xs[:k]) + tree(xs[k:]))

# binding = H(jcs({tenant, revision, source_sha256, profile}))
# xs = [header_leaf] + feature_leaves; validate all counts.
# root = H(b"origin/root/v0:" + U64(len(xs)) + tree(xs))
```

Create one random 32-byte K for the immutable tenant/revision/profile job, persist it encrypted, and reuse it on retries. Never export K. A proof needs the opened body, its salt, index/count and audit path under this tree version. Verify the header binding, signer/checkpoint inclusion and independently verified anchor as separate steps. \[[160](references.md#ref-160), [161](references.md#ref-161)\]

Private checkpoints export only an approved opaque root. Headers, source hashes, spans, counts, feature values and salts remain local unless an authorized reviewer receives a scoped opening. Publication of a public feature index requires separate consent; commitments alone do not eliminate timing or access-pattern leakage.

> Crypto scope: legacy remains legacy; Chapters 36/38 govern selected assurance and migration.

<a id="page-539"></a>

## Appendix L.2 / normalize within a declared domain

<sub>[PDF page 539](wwaa-master-specification-v5.6.1.pdf#page=559) · section key `origin_normalization_contract`</sub>

Preserve exact source evidence and uncertainty. Similarity representations are derived search aids, not replacements for the original claim.

| Layer | Lean Core requirement |
| --- | --- |
| Text and spans | Pin decoding, markup/OCR extraction, NFC and whitespace rules. Offsets refer to the stored normalized UTF-8 text; retain a source map to original bytes or PDF page/bounding boxes. |
| Semantic adapter | Pin the actual SCT return schema, document and granular bit widths, chunk options and model artifacts. Validate every feature length and parallel-array count; no truncation or silent zip. |
| Typed structural AST | V0 accepts a bounded, non-evaluating grammar of declared scalar symbols, exact literals and specified operators. Preserve symbol roles and assumptions; unsupported binders, matrices or algorithm semantics return UNSUPPORTED. |
| Algebra and alpha-renaming | Preserve literal values and noncommutative order. Do not force power identities or erase all names. Scope-aware binders and stable role-based renaming require a separate tested profile; syntax matching is not general equivalence. |
| Fact semantics | Keep signed exact value, relation, quantity kind, UCUM unit/conversion, subject, conditions, uncertainty, reported precision and source span. Nonlinear/affine units need explicit conversion; unsupported units remain unnormalized. |

**BOUNDED DECIMAL INPUT / UNIT CONVERSION AND FULL FACT VALIDATION EXTERNAL**

```
from decimal import Decimal, localcontext, ROUND_HALF_EVEN

def signed_bucket4(v: Decimal):  # candidate key only
    if not v.is_finite(): raise ValueError("NONFINITE")
    if v == 0: return "0", 0
    with localcontext() as ctx:
        ctx.prec = max(32, len(v.as_tuple().digits) + 8)
        e = v.adjusted() - 3
        m = int(v.scaleb(-e).to_integral_value(
            rounding=ROUND_HALF_EVEN))
        if abs(m) == 10000: m //= 10; e += 1
        return str(m), e  # sign retained; JCS-safe decimal string
```

Commit the full fact record, including exact canonical value and uncertainty. A rounded bucket can collide or split nearly equal measurements at a boundary; compare compatible quantities and intervals after retrieval. Temperature differences and absolute Celsius values are distinct. Neither five rare numbers nor a large formula establishes derivation. \[[155](references.md#ref-155)\]

The original code loses the sign of facts and float literals in ASTs, forces invalid power rewrites, and misses legitimate alpha-renamings. Golden fixtures must reject these failures. ISCC Semantic-Code and granular simprints remain experimental extensions; identical outputs require a tested runtime profile, not merely named weights. \[[152](references.md#ref-152), [165](references.md#ref-165)\]

<a id="page-540"></a>

## Appendix L.3 / immutable local storage

<sub>[PDF page 540](wwaa-master-specification-v5.6.1.pdf#page=560) · section key `origin_storage`</sub>

Store sealed fingerprints beside the SPINE authority. Pending extraction jobs and mutable access/status projections are separate records.

**POSTGRESQL 17 EXTENSION SKETCH / POLICIES ON THE NEXT PAGE**

```
CREATE DOMAIN origin_sha256 AS bytea
  CHECK (octet_length(VALUE) = 32);
CREATE TABLE origin_fingerprint (
  tenant uuid NOT NULL, revision_id text NOT NULL,
  profile origin_sha256 NOT NULL,
  source_sha256 origin_sha256 NOT NULL,
  origin_root origin_sha256 NOT NULL,
  canonical_header bytea NOT NULL,
  header_projection jsonb NOT NULL,
  feature_count integer NOT NULL CHECK (feature_count >= 0),
  salt_secret_ref text NOT NULL,
  PRIMARY KEY (tenant, revision_id, profile)
);
CREATE TABLE origin_feature (
  tenant uuid NOT NULL, revision_id text NOT NULL,
  profile origin_sha256 NOT NULL,
  ordinal integer NOT NULL CHECK (ordinal >= 1),
  kind text NOT NULL CHECK (kind IN ('sct','ast','fact','cite')),
  canonical_payload bytea NOT NULL,
  leaf_hash origin_sha256 NOT NULL, sct bit(256),
  PRIMARY KEY (tenant, revision_id, profile, ordinal),
  FOREIGN KEY (tenant, revision_id, profile)
    REFERENCES origin_fingerprint,
  CHECK ((kind = 'sct' AND sct IS NOT NULL) OR
         (kind <> 'sct' AND sct IS NULL))
);
CREATE INDEX origin_feature_scope ON origin_feature
  (tenant, profile, kind, revision_id);
ALTER TABLE origin_fingerprint ENABLE ROW LEVEL SECURITY;
ALTER TABLE origin_fingerprint FORCE ROW LEVEL SECURITY;
ALTER TABLE origin_feature ENABLE ROW LEVEL SECURITY;
ALTER TABLE origin_feature FORCE ROW LEVEL SECURITY;
```

Add a foreign key to the deployment's immutable SPINE revision/capture key and verify that source_sha256 matches it. Finalization validates the header, full feature count, contiguous ordinals, computed root and all projections before inserting the complete set in one transaction. The migration does not infer these cross-row invariants from JSONB.

Canonical bytes are the signing/hashing representation; JSONB is a rebuildable query projection. Restrict update/delete privileges and use controlled retention or withdrawal workflows. A new extractor profile creates a new fingerprint; it cannot overwrite the old evidence. Store private canonical records and salt references only inside the authorized local protection boundary. \[[163](references.md#ref-163)\]

If a fact projection uses an SI array, add explicit checks for one dimension, length 7 and no NULL elements: PostgreSQL does not enforce a declared smallint\[[7](references.md#ref-7)\] size. Check digest lengths, span bounds and decoded 32-byte SCT inputs before SQL casts. The 64-bit ISCC Instance-Code is not a replacement for the full source SHA-256. \[[164](references.md#ref-164)\]

> Crypto scope: legacy remains legacy; Chapters 36/38 govern selected assurance and migration.

<a id="page-541"></a>

## Appendix L.4 / authorized exact-search baseline

<sub>[PDF page 541](wwaa-master-specification-v5.6.1.pdf#page=561) · section key `origin_search`</sub>

An exact Hamming scan is a correct starting point for a bounded local corpus. Index optimization must demonstrate recall parity or declare approximation.

**RLS-RESTRICTED QUERY / NO FOUR-EXACT-BAND PREFILTER**

```
-- auth_tenant() and can_read_origin() are trusted local
-- policy functions bound to the authenticated request.
CREATE POLICY origin_fp_read ON origin_fingerprint
  FOR SELECT TO origin_reader USING
  (tenant = auth_tenant() AND can_read_origin(revision_id));
CREATE POLICY origin_feature_read ON origin_feature
  FOR SELECT TO origin_reader USING
  (tenant = auth_tenant() AND can_read_origin(revision_id));

-- $1 authenticated tenant; $2 compatible profile digest;
-- $3 validated 256-bit query; $4 approved integer radius.
SELECT revision_id, count(*) AS matching_source_chunks,
       min(bit_count(sct # $3::bit(256))) AS min_distance
FROM origin_feature
WHERE tenant = $1 AND profile = $2 AND kind = 'sct'
  AND bit_count(sct # $3::bit(256)) <= $4
GROUP BY revision_id
ORDER BY min_distance, revision_id;
```

Run the read role without ownership, superuser or BYPASSRLS privileges. The two policy functions must use server-established identity and current revision/compartment/mesh grants; a client-set tenant parameter is insufficient. Restrict all child tables and exports, and provide separately authorized writer policies. Public Sentinel indexes contain explicitly approved export records only. \[[162](references.md#ref-162), [159](references.md#ref-159)\]

| Required check | Reason |
| --- | --- |
| Band recall | Flip one bit in each 64-bit band: total distance is 4, but no band is identical. The original four-equality-band query loses this match. |
| Profile and access | Identical bits from incompatible models are incomparable. A cross-tenant or withdrawn-access query must return no private revision, count or feature evidence. |
| Coverage and score | This query scores one query chunk. Document scores need aligned, deduplicated spans and explicit denominators; overlapping chunks cannot multiply evidence. |
| Performance and limits | Benchmark corpus size, latency and candidate count. If a budget truncates scanning, return INCOMPLETE; no result must not be presented as proof of independent work. |

Hamming distance 34/256 means a bit distance under a chosen model, not a calibrated 86.7% probability or semantic-equivalence score. Later ANN or multi-index projections need measured recall, exact reranking and authorization before disclosure. No sub-millisecond guarantee follows from PostgreSQL bit_count().

<a id="page-542"></a>

## Appendix L.5 / capture, extract, fence and attach

<sub>[PDF page 542](wwaa-master-specification-v5.6.1.pdf#page=562) · section key `origin_capture`</sub>

Slow parsers and inference operate on immutable captured bytes outside the database transaction. Publication is a separately authorized outbox action.

**REFERENCE WORKFLOW / HELPERS HAVE THE CONTRACTS BELOW**

```
# Capture already committed exact bytes, policy revision,
# observed/recorded times and a durable extraction job.
job = claim_with_fence(tenant, revision_id, profile)
blob = read_immutable_capture(job.capture_id)
require(sha256(blob) == job.source_sha256)
features = bounded_local_extract(blob, job.pinned_profile)
validate_schema_spans_lengths_counts(features)  # fail closed
K = vault.load(job.stable_salt_secret_ref)
sealed = seal_complete_header_and_features(job, features, K)

with authority.transaction():
    current = lock_job_and_policy(job.key)
    require(current.phase == "EXTRACTING")
    require(current.fence == job.fence and lease_live(current))
    require(source_and_policy_still_match(current, job))
    insert_immutable_fingerprint_and_children(sealed)
    append_origin_attestation_event(sealed.root, job.capture_id)
    n = finish_job_where_fence_and_phase_match(job, "SEALED")
    require(n == 1)  # otherwise roll back every write
    append_outbox_once(job.key, "ORIGIN_SEALED", sealed.root)

# A separate dispatcher checks current export authorization,
# then publishes the permitted checkpoint/root idempotently.
# External anchor receipt is reconciled in a later event.
```

| Helper / invariant | Required behavior |
| --- | --- |
| Capture and profile | Snapshot under approved roots; parser isolation, size/time limits and local-only inference policy apply. Reject stale source/profile/policy jobs; no extraction from a mutable live path. |
| Replay and fencing | Job key binds tenant, revision and profile; salt and capture persist across retries. The finalization transaction locks and checks one current fence, and rolls back all writes on mismatch. |
| Outbox and retraction | Event identity is stable; delivery retries cannot create a second claim. Recheck export authorization at dispatch; later withdrawal stops future serving but cannot erase copies already disclosed. |
| Evidence and time | Append an attestation referring to the original revision; never backdate that revision. Extraction completion, claimed valid time, local observation and verified external anchor time stay distinct. |

A failed or unsupported extractor produces an explicit status, not zero matches. Parsing success and an earlier anchor establish neither correct extraction nor authorship. Promotion, routing consequences, report admission and any monetary hold each require their own policy decision. Exact retries after SEALED read the existing immutable result.

> Crypto scope: legacy remains legacy; Chapters 36/38 govern selected assurance and migration.

[← Appendix K — Compute contracts](appendix-k-compute-contracts.md) · [Contents](README.md) · [Appendix M — Clearing contracts →](appendix-m-clearing-contracts.md)
