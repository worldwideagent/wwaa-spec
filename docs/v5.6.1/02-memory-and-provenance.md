# Chapter 2 — Memory and provenance

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Chapter 1 — Concept and architecture](01-concept-and-architecture.md) · [Contents](README.md) · [Chapter 3 — Origin evidence and attribution →](03-origin-evidence-and-attribution.md)

<a id="page-100"></a>

## SPINE: five classes of memory

<sub>[PDF page 100](wwaa-master-specification-v5.6.1.pdf#page=108) · section key `memory`</sub>

**Proposed v5.6.1 application** · [102a / Withdrawal races with promotion](02-memory-and-provenance.md#page-102a)

The memory type determines who may write, how revisions change and what a reader may infer.

| Class | Contents and lifecycle | Authority rule |
| --- | --- | --- |
| State | Typed operational facts and approved decisions; immutable revisions with a current head. | Only a privileged promotion can advance a head; scope and expiry remain binding. |
| Procedures | Versioned recipes or executable artifact references; candidate -&gt; canary -&gt; stable. | Release gates and runtime execution permissions are separate. Rollback is recorded. |
| Invariants | Versioned policies that constrain promotion and action. | Restricted policy-owner workflow; evaluate in the authoritative write path. |
| Notes | Curated explanation, hypothesis and synthesis on named branches. | Explicit merge proposal and accepted merge; no ingestion-driven merge to main. |
| Episodes | Observations, received answers, tool results, decisions, withdrawals and evaluations. | Append only during normal operation. Storage does not imply acceptance. |

### Separate service principals

Use at least an ingress principal, an adjudicator, a policy administrator, projection workers and a clearing poster. The ingress principal has no write permission to State heads, Procedures releases or Invariants. Projection workers can update indexes but cannot create authoritative history. A model can propose a promotion; only the adjudicator commits it.

### Retrieval eligibility

An ordinary operational query should search approved and currently eligible memory by default. A research query may include quarantined Episodes, but returns their source and trust status as data. Keep tool authority outside retrieved text and validate actions against current policy after generation.

> **WHAT THE FIREWALL DOES**
>
> Episodes-only ingress prevents a remote write from becoming an authorized memory mutation. It does not, by itself, stop a model from following malicious text that is later placed in its context. Retrieval and action controls complete the boundary.

<a id="page-101"></a>

## Identity, time and lineage

<sub>[PDF page 101](wwaa-master-specification-v5.6.1.pdf#page=109) · section key `temporal`</sub>

**Proposed v5.6.1 application** · [102a / Withdrawal races with promotion](02-memory-and-provenance.md#page-102a)

A citation must identify a revision and its meaning at a particular time, not just a mutable document URL.

Assign an opaque object ID and an immutable revision ID, scoped to the issuing tenant. Store a canonical payload digest, schema version, authoring principal, classification, purpose, license, policy revision and supersession links. A content hash supports integrity; it does not establish authorship or license rights.

| Temporal axis | Definition in this proposal | Example |
| --- | --- | --- |
| Valid time | The interval in the world to which the assertion applies. | A switch configuration was in effect from 10:00 to 10:30. |
| Observation time | When the source claims it observed the event. | Telemetry collected at 10:02. |
| Record time | When this authority durably recorded the revision. | Received after an outage and committed at 10:07. |

These three axes are the proposed SPINE convention. A correction recorded at 11:00 can change the interpretation of the 10:00 interval without changing the historical record that existed at 10:07. Source timestamps are claims; cross-organization clocks do not provide a global order. Use local logical stream positions for ordered events.

### A typed provenance graph

Store immutable revision-to-revision edges such as DERIVED_FROM, SUPPORTS, CONTRADICTS, SUPERSEDES and INVALIDATES. Mark an edge's materiality: essential, corroborating, background or execution-only. Map interoperable lineage to established entity, activity, agent and derivation concepts in W3C PROV. \[[4](references.md#ref-4)\]

Maintain the dependency edge set in the authority, even if Neo4j is used for exploration. Each result carries a manifest digest over its declared dependencies. Keep the commercial allocation graph separate: evidentiary dependence is not automatically a royalty entitlement.

> **PRIVATE IDENTIFIERS**
>
> Use recipient-scoped opaque references and blinded commitments where predictable identifiers expose sensitive facts. SPINE-ORIGIN adds exact source/profile-bound feature records and reviewed temporal evidence; its matches neither establish authorship nor change the commercial allocation graph by themselves.

<a id="page-102"></a>

## Promotion is an explicit transaction

<sub>[PDF page 102](wwaa-master-specification-v5.6.1.pdf#page=110) · section key `promotion`</sub>

**Proposed v5.6.1 application** · [102a / Withdrawal races with promotion](02-memory-and-provenance.md#page-102a) · [105a / Repair a derivative without erasing history](02-memory-and-provenance.md#page-105a)

An Episode is evidence for a new approved object; it is never silently converted into State.

<a id="figure-5"></a>

**[View figure in the PDF](wwaa-master-specification-v5.6.1.pdf#page=110)** · Figure 5. Local admission and promotion. Rejection preserves the received claim and its evaluation history.

Before requesting promotion, the evaluator checks schema validity, signature bindings, purpose, classification, temporal validity, conflicting evidence and required tests. It prepares a decision referencing the exact source Episode, target object, expected head revision and invariant versions.

Inside a short authority transaction, the adjudicator claims the idempotency key, locks the target head and required dependency-status fences, rechecks policy and commits the revision, decision, head and outbox together. Withdrawals update the same fences so promotion cannot race past a committed invalidation. A conflict is explicit; model and remote work run outside the transaction.

Notes use the same principle: a branch revision may be proposed, compared and explicitly merged. Procedures add canary execution with a bounded scope and a release decision. Neither a paid receipt nor a high reputation score waives these controls.

> **CONCURRENCY CONTRACT**
>
> Same idempotency key and same request digest returns the same logical result. The same key with a different body is rejected. Two promotions based on one head cannot both silently overwrite it.

---

<a id="page-102a"></a>

## Withdrawal races with promotion

<sub>Proposed v5.6.1 · Chapter 2 / SPINE · [Folio 102a](wwaa-master-specification-v5.6.1.pdf#page=111) · section key `v561_102a`</sub>

### CORE-101 application / SPINE admission

A worker has evaluated source revision R at policy epoch 7. The admission owner is about to publish candidate P, derived from R. Meanwhile the authorized publisher retracts R. The mere presence of R in a signed history supplies no present authority to use it.

![Revalidate the dependency under the admission fence](figures/promotion.svg)

**Revalidate the dependency under the admission fence**

- Candidate P → Source R at epoch 7 → Review still open
- Withdrawal first → Epoch 8 invalidates R → Block old promotion
- Promotion first → Commit P with lineage → Restrict affected use

### The decisive check

Bind the candidate digest, exact dependency revisions, purpose, grant, policy epoch, expected target head, source status frontier and operation key. Immediately before committing a promotion, the admission writer MUST revalidate these facts under the same serialization boundary as the compare-and-set, provenance edges and eligibility update. Check every required ancestor, including a replacement dependency introduced during review.

A valid source check must remain enforceable until commit. Where a remote authority controls withdrawal, use an agreed conditional admission, fenced interval or equivalent ordered protocol. If a sequence gap, lost channel, expired authority or incomplete dependency graph makes that impossible, withhold the promotion. Re-read after restoring continuity.

> The source owner orders its withdrawal. SPINE owns local admission and serving. A cached answer, old approval or prior scan cannot close the interval between them. An already delivered copy can require notification or a remedy.

Related folios · [100](02-memory-and-provenance.md#page-100) · [101](02-memory-and-provenance.md#page-101) · [102](02-memory-and-provenance.md#page-102) · [103](02-memory-and-provenance.md#page-103) · [104](02-memory-and-provenance.md#page-104) · [105](02-memory-and-provenance.md#page-105) · [105a](02-memory-and-provenance.md#page-105a) · [342](28-wwaaa-edge-application.md#page-342) · [388](32-continuous-mesh-and-streets.md#page-388) · [553a](appendix-p-implementation-audit.md#page-553a)

<a id="page-103"></a>

## Commitment and visibility

<sub>[PDF page 103](wwaa-master-specification-v5.6.1.pdf#page=112) · section key `consistency`</sub>

**Proposed v5.6.1 application** · [102a / Withdrawal races with promotion](02-memory-and-provenance.md#page-102a)

Durable storage, searchable content and a current lineage graph are different observable states.

<a id="figure-6"></a>

**[View figure in the PDF](wwaa-master-specification-v5.6.1.pdf#page=112)** · Figure 6. A read barrier uses a committed stream position. An out-of-date projection cannot satisfy that barrier merely because its time lag is small.

Expose three read modes: authoritative exact-ID reads; at_least(commit_token) reads against a required projection barrier; and eventual discovery with explicit visibility metadata. A strict read waits to its deadline, uses an appropriate authority fallback, or returns a retryable not-ready result. Never silently downgrade the requested guarantee.

Elasticsearch refresh controls its own search visibility; it does not synchronize another index. Qdrant has its own ordering and consistency settings. These engine-specific controls are useful, but the cross-engine contract belongs to the WWAA service. \[[7](references.md#ref-7), [27](references.md#ref-27)\]

Allocate a per-tenant stream position under a transactional counter lock, or use per-operation completion tokens. A watermark means every committed event in a contiguous prefix has been applied. MAX(sequence_id) is not sufficient: allocation gaps and out-of-order commits can make it lie about completeness.

Return durability, revision ID, commit token, per-projection readiness, watermark and lag_ms. A current approximate vector index can still miss a relevant neighbor; freshness and retrieval recall are separate properties.

<a id="page-104"></a>

## Reference storage and authority

<sub>[PDF page 104](wwaa-master-specification-v5.6.1.pdf#page=113) · section key `authority`</sub>

**Proposed v5.6.1 application** · [102a / Withdrawal races with promotion](02-memory-and-provenance.md#page-102a)

Keep SPINE's logical memory model while choosing one explicit authority for durable mutations.

> **ADR-01 / REFERENCE IMPLEMENTATION**
>
> Use PostgreSQL for immutable object revisions, heads, decisions, lineage edges, events and a transactional outbox. Treat Elasticsearch, Qdrant and Neo4j as rebuildable projections. This deliberately changes the original choice of Elasticsearch as the authority. \[[1](references.md#ref-1)\]

The reason is a concrete failure boundary: a promotion needs the new object, policy decision, dependency edges and downstream publication intent to commit together. A relational transaction makes that unit reviewable. Serializable execution still needs whole-transaction retries on serialization failures; remote services remain outside its atomicity. \[[5](references.md#ref-5)\]

| Component | Role in the reference profile | Recovery rule |
| --- | --- | --- |
| PostgreSQL | Authority for memory metadata, mutations, lineage, clearing and ordered work. | Restore a verified backup plus durable journal/WAL; reconcile external side effects. |
| Encrypted object vault | Large immutable payloads and evidence artifacts. | Write and verify blob before publishing its reference; collect unreferenced orphans later. |
| Elasticsearch | Text retrieval, filters and search aggregations. | Rebuild from authorized revisions and events. |
| Qdrant / Neo4j | Optional semantic and graph projections. | Rebuild using pinned model/schema versions and deterministic event handling. |
| Worker queue | Delivery and scheduling; never the only record of work. | Replay a durable outbox; deduplicate every applied event. |

An Elasticsearch-authoritative profile remains possible for an existing deployment, but requires explicit single-object compare-and-set and recovery for separately written audit, lineage and publication records. Bulk indexing is not a multi-document all-or-nothing transaction. Do not describe an Elasticsearch write plus Redis publish as one commit. \[[6](references.md#ref-6)\]

Celery/Redis may transport work, but correctness comes from the durable outbox and idempotent consumers. Celery documents redelivery and the need for idempotent task behavior. \[[8](references.md#ref-8)\]

<a id="page-105"></a>

## Withdrawal and downstream repair

<sub>[PDF page 105](wwaa-master-specification-v5.6.1.pdf#page=114) · section key `withdrawal`</sub>

**Proposed v5.6.1 application** · [102a / Withdrawal races with promotion](02-memory-and-provenance.md#page-102a) · [105a / Repair a derivative without erasing history](02-memory-and-provenance.md#page-105a)

A correction changes the eligibility of recorded knowledge while preserving why earlier decisions were made.

<a id="figure-7"></a>

**[View figure in the PDF](wwaa-master-specification-v5.6.1.pdf#page=114)** · Figure 7. A signed withdrawal propagates through declared lineage. Each recipient decides whether to revise, suspend or reaffirm its own result.

A Withdrawal names the issuer, exact revision, reason, effective time, replacement and notification sequence. Verify and record invalidation before traversal. Critical action/promotion guards synchronously validate the declared dependency closure against authoritative invalidations, or deny while its invalidation barrier is unresolved. A direct tombstone alone does not block every descendant.

Track direct and transitive impact using the durable edge index. Consumers acknowledge receipt and may report revalidation outcomes under their privacy policy. A cursor-based pull feed repairs missed pushes; expiry and freshness limits bound offline use. Record affected, notified, acknowledged and unresolved counts separately.

A descendant becomes stale because its justification changed. It is not automatically false: another source may still support it. Revalidation can retain the conclusion with a new evidence record. Completed physical actions, copied information and unknown downstream users cannot be recalled by a tombstone.

> **CORRECTION AND MONEY**
>
> Scientific withdrawal, attribution correction and payment recovery are distinct events. SPINE-ORIGIN can revise provenance without declaring the science false. Actual factual invalidation triggers dependency repair; refunds and recovered royalties follow accepted terms through new compensating postings. No signed history is erased.

---

<a id="page-105a"></a>

## Repair a derivative without erasing history

<sub>Proposed v5.6.1 · Chapter 2 / SPINE · [Folio 105a](wwaa-master-specification-v5.6.1.pdf#page=115) · section key `v561_105a`</sub>

### CORE-101 application / withdrawal and serving

When withdrawal wins the admitted ordering, the admission writer MUST block promotion using the superseded frontier. When promotion wins, retain the original decision and its provenance. Apply the later withdrawal at its effective scope. Immediately restrict any affected current use that requires that authority. Reopen evaluation using a permitted source or the accepted appeal route.

### Invalidate before the next use

Follow reverse dependencies to materialized views, cached responses, serving indexes, exported procedures and queued publication. A consumer MUST check current eligibility at release. Until a complete affected set is known, guard the relevant dependency scope. Continue independent requests. Respect retention, erasure and disclosure policy when preserving a decision, including a minimal tombstone where the content cannot be kept.

### CMP-SPINE-001 / adverse and recovery cases

Delay withdrawal event 8 and deliver 9. Admit no candidate that depends on the gap. Restore missing authenticated evidence in order. Replay 8 twice and require the same withdrawal and one downstream repair task. A contradictory event at 8 calls for review. Test both admission orders and a retraction arriving during revalidation.

Restore a backup from frontier 7. Fence the former writer and obtain the current frontier independently of that copy. Rebuild reverse edges and eligibility before serving. Crash just before and after admission or invalidation, then compare the head, ancestry, visibility and notification work. A stale worker cannot re-enable a retracted item.

> Distinguish proof of a past decision from permission to republish. The reviewer needs the affected revision, observed gap, blocked purpose, retained obligations, responsible issuer and safe next action.

Related folios · [102](02-memory-and-provenance.md#page-102) · [105](02-memory-and-provenance.md#page-105) · [113](03-origin-evidence-and-attribution.md#page-113) · [126](05-publisher-rights-and-use.md#page-126) · [342](28-wwaaa-edge-application.md#page-342) · [389](32-continuous-mesh-and-streets.md#page-389) · [391](32-continuous-mesh-and-streets.md#page-391) · [611](appendix-ai-client-authority-and-portable-state.md#page-611) · [553a](appendix-p-implementation-audit.md#page-553a)

[← Chapter 1 — Concept and architecture](01-concept-and-architecture.md) · [Contents](README.md) · [Chapter 3 — Origin evidence and attribution →](03-origin-evidence-and-attribution.md)
