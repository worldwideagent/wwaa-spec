# Chapter 31 — Lean Core and hyperscale work

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Chapter 30 — Technical execution](30-technical-execution.md) · [Contents](README.md) · [Chapter 32 — Continuous mesh and STREETS →](32-continuous-mesh-and-streets.md)

<a id="page-365"></a>

## Addendum / prototype to hyperscale

<sub>[PDF page 365](wwaa-master-specification-v5.6.1.pdf#page=381) · section key `lean_comparison`</sub>

**Proposed v5.6.1 application** · [39a / Qualify the enabled combination](00-shared-contracts.md#page-39a)

Adopt a small, explicit core profile, then add expensive capabilities only when a measured requirement justifies them.

The reference architecture already favors one ACID authority and ordinary transport. This addendum turns the proposed simplifications into a backlog and qualification plan. Zero loss applies only to a named set of core invariants, not to every optional proof, retrieval or delivery capability in the full concept. \[[47](references.md#ref-47)\]

| Engineering metric | Full feature target | Lean Core direction | Qualification |
| --- | --- | --- | --- |
| Databases to boot a node | ES, Qdrant, Neo4j and Redis storage roles. | One SQLite or PostgreSQL authority; optional derived indexes. | Local ACID is retained. Search quality and specialized graph/vector performance need separate evaluation. |
| Custom cryptography | Custom ZK relations, circuit-oriented map and advanced client proofs. | Established signatures and SHA-256 commitments; optional standard Privacy Pass. | No custom circuits in core. Private predicate proofs and hidden counters are deferred. |
| Network / settlement infrastructure | Custom URI scheme and a custom rollup profile. | HTTPS adapters, defined MCP/A2A extensions and existing payment rails. | No custom chain required. Proxy, identity and extension compatibility still need tests. |
| Retraction distribution | Per-consumer notification fan-out. | Signed status shards through object storage/CDN plus selective events. | Publisher fan-out can fall sharply; total reads and dependency repair remain. |
| Time to first demonstration | Large distributed/cryptographic build estimate. | An afternoon target for an already packaged constrained demo. | Not a promise to implement or qualify production in one afternoon. |

> **TREAT THE NUMBERS AS TARGETS**
>
> The proposed 0.02 ms verification time, fixed 4 KB status object, zero-leakage proof and universal 0% capability-loss claims are not established measurements. The following work items define what must be built and measured before making those claims.

> Crypto scope: legacy remains legacy; Chapters 36/38 govern selected assurance and migration.

<a id="page-366"></a>

## The Lean Core assurance profile

<sub>[PDF page 366](wwaa-master-specification-v5.6.1.pdf#page=382) · section key `lean_profile`</sub>

**Proposed v5.6.1 application** · [39a / Qualify the enabled combination](00-shared-contracts.md#page-39a)

Make the minimum capability set small enough to implement and precise enough to refuse unsupported assurances.

| Preserved in Lean Core | Deferred or changed |
| --- | --- |
| SPINE classes, immutable revisions, promotion fences, lineage and local ACID accounting. | Dedicated semantic/graph engines are optional; retrieval quality is not assumed equivalent. |
| Signed issuer assertions, request/result binding, Merkle commitments and audit history. | Arbitrary ZK promotion, hidden-lineage and private global-counter predicates. |
| Bounded quotes, one SQL driver, stable idempotency, receipts and correction handling. | Custom rollups, generalized NiPoPoW deployment and automatic multi-bond enforcement. |
| Cached status checks with explicit freshness and retained event history. | Immediate acknowledged delivery to every consumer unless a separate notification path provides it. |

A minimal package has an application service, one persistent authority, an outbox worker, a signer and an existing model endpoint. Store small immutable payloads in the database initially. FastAPI is a reasonable implementation option, not a protocol dependency. PostgreSQL 17 is an eligible pinned target from the brief; select the supported release required by the deployment. SQLite suits an embedded prototype, with its single-writer and same-host WAL constraints. \[[45](references.md#ref-45)\]

RFC 9578 standardizes Privacy Pass issuance using VOPRF or blind-RSA variants. It does not replace arbitrary ZK relations, and it is not solely Ed25519 plus SHA-256. Use vetted implementations and keep the feature optional until issuance, redemption and anti-reuse semantics are specified. \[[43](references.md#ref-43)\]

Privacy Pass redemption and a DPoP-protected consultation use different HTTP authentication schemes. Define a separate redemption endpoint or a complete composition profile. Unlinkable token issuance does not make calls unlinkable when they reuse a stable account or DPoP identity. Redemption services still need appropriate shared anti-reuse state. \[[46](references.md#ref-46)\]

A packaged afternoon demonstration should complete one consult, one receipt, one promotion, one withdrawal and one restart. Identity enrollment, recovery, privacy proofs, high availability and external-rail assurance remain separate acceptance work.

Optional profiles include rights, scarcity, finance, compute, origin, labor, ecology, systemic economics, migration, care, eligibility, HCE, enclaves and PER exports. P1 boots without KNC, biometrics, factory keys, a GPU, public gateway or custom ZK. Enabled profiles need real rights, evidence, resources, funding and recovery. Fresh PQ assurance and legacy boundaries: Chapter 36; care still needs local service capacity.

> Crypto scope: legacy remains legacy; Chapters 36/38 govern selected assurance and migration.

<a id="page-367"></a>

## Cached status, durable revalidation

<sub>[PDF page 367](wwaa-master-specification-v5.6.1.pdf#page=383) · section key `status_distribution`</sub>

**Proposed v5.6.1 application** · [391a / Keep authority current across a handoff](32-continuous-mesh-and-streets.md#page-391a)

Move common status checks toward shared caches while retaining the authoritative correction workflow.

<a id="figure-26"></a>

**[View figure in the PDF](wwaa-master-specification-v5.6.1.pdf#page=383)** · Figure 26. Proposed status distribution profile. A compact eligibility signal complements, rather than replaces, the full Withdrawal event.

W3C Bitstring Status List v1.0 publishes credential status through signed list credentials. Its minimum uncompressed bitstring is 131,072 bits, or 16 KiB for one-bit entries. A 4 KiB compressed body is only a possible size target; density, encoding and signature overhead matter. Pin the Recommendation profile rather than an evolving draft. \[[44](references.md#ref-44)\]

Define a WWAA mapping from each immutable attestation/revision to a stable status slot. Keep reason, replacement, lineage and provenance in the event log. Publish ordered immutable generations and update a protected current pointer only after the object is durable. Do not reuse slots while any issued artifact can still reference them.

Consumers validate signature, issuer, purpose, generation and freshness before a local bit check. A stale-but-signed snapshot is not current authority. For critical actions use a strict freshness budget, direct status check or targeted push channel; if required evidence is unavailable, do not silently continue under a weaker guarantee.

The origin sees fewer per-artifact status queries, but CDN access, timing and stable list membership still expose metadata. Restrict compartment-specific lists and avoid placing private descriptions in public status resources.

<a id="page-368"></a>

## What becomes constant, what still scales

<sub>[PDF page 368](wwaa-master-specification-v5.6.1.pdf#page=384) · section key `scale_model`</sub>

Count publisher work, total network traffic and consumer repair separately.

| Operation | Scaling contract |
| --- | --- |
| Publish one changed fixed-size status shard | One origin object generation relative to subscriber count; encoding/signing still depends on shard size. |
| Check a bit in a verified cached shard | Constant-time lookup after retrieval, decompression and verification. |
| Distribute current status to consumers | Requests and bytes scale with active consumers, active shards and freshness policy. |
| Repair affected knowledge | Traversal/revalidation depends on affected vertices and edges; the bitstring does not eliminate this work. |

**CAPACITY AND FRESHNESS MODEL / DECLARED ASSUMPTIONS**

```
R_requests = active_consumers * active_shards / poll_seconds
bytes_per_day = R_requests * response_bytes * 86400
status_age_budget = build + publish + edge_cache + poll
                    + network + clock_uncertainty
```

Example: 100,000 consumers, one active shard each and a 60-second interval produce about 1,667 requests/second, or 144 million requests/day. If every response carries 4 KiB, payload alone is about 589.8 GB/day; at 16 KiB it is about 2.36 TB/day. These are arithmetic scenarios, excluding headers and transport overhead.

Conditional requests, cache hits, update frequency, jitter, shared gateways and delta strategies can reduce origin load or response bytes. They do not make delivery globally O(1). Eight active shards per consumer multiply the simple scenario by eight; stale caches and outages must be modeled separately from nominal throughput.

For the event journal, 1,000 consultations/second at six 1 KiB records per consultation generate about 530.8 GB/day before replicas, indexes, payloads and backups. The required retention, compaction policy and recoverable archive therefore belong in the design before a hyperscale claim.

The optimization target is reduced synchronous fan-out and better amortization. Report the observed total cost and staleness distribution for a declared workload, not just the size of one compressed object.

<a id="page-369"></a>

## Scale authority before adding engines

<sub>[PDF page 369](wwaa-master-specification-v5.6.1.pdf#page=385) · section key `scale_storage`</sub>

Protect transaction boundaries and remove measured contention before multiplying distributed components.

Keep a fenced writer for each authority or ledger book. Tenant-scoped sharding is a natural first partition when tenants have independent invariants. Payer balance, holds, idempotency, usage reservations and postings for one transaction must remain in the same atomic domain. Record cross-organization royalties as local payables and settle them through explicit asynchronous clearing.

| Likely bottleneck | Optimization with a preserved invariant |
| --- | --- |
| Strict tenant stream counter | Measure contention first. If necessary, introduce authorized independent streams and checkpoint vectors; do not invent a global order from unrelated sequences. |
| One popular payer or pricing group | Assign a home shard; consider bounded reservation blocks with explicit reconciliation and return rules. |
| Shared audit / creator balance rows | Append balanced journal entries and aggregate positive payables in batches. Keep every obligation recorded at the original commit. |
| Large lineage fan-out | Maintain authoritative edges and invalidation barriers; use bounded traversal workers and priority for critical actions. |
| Projection and embedding backlog | Scale idempotent workers independently; preserve per-stream progress and dead-letter visibility. |
| Retention and rebuild time | Separate hot history from verifiable archive; retain stable references and tested restore/replay procedures. |

One database does not imply one machine forever. Add read replicas for eligible reads and explicit failover before sharding. ACID on the primary does not guarantee zero acknowledged loss after asynchronous replica promotion. Choose and test synchronous durability across the failure domains required by the recovery objective. \[[48](references.md#ref-48)\]

A move to a new shard must transfer object history, outstanding holds, idempotency records, quota consumption and external-payment reconciliation state. Fence the old writer, establish a catch-up barrier, verify invariants, then switch routing. Independent multi-primary updates cannot resolve overspending with last-writer-wins semantics.

If one hot account dominates the load, adding unrelated shards will not fix it. Capacity planning must include the busiest invariant domain, not only average requests per node.

<a id="page-370"></a>

## Optimization backlog and sequencing

<sub>[PDF page 370](wwaa-master-specification-v5.6.1.pdf#page=386) · section key `scale_backlog`</sub>

**Proposed v5.6.1 application** · [391a / Keep authority current across a handoff](32-continuous-mesh-and-streets.md#page-391a)

Each work package has a concrete output and a gate that justifies the next level of complexity.

| Work package | Deliverable | Done when |
| --- | --- | --- |
| 1. Freeze Lean Core | Machine-readable schemas, feature/profile negotiation and cross-language signature fixtures. | Unsupported assurances are refused; the same exchange verifies in two implementations. |
| 2. Package the prototype | Compose or embedded profile, WWAAA local ingest/Ask, migrations and seeded mesh. | A prepared environment demonstrates a useful local answer and routed consultation, with crash/retry recovery. |
| 2a. Qualify routing | Prefix-route fixtures, signed advertisements, bounded PCT/AAS and optional semantic baseline. | Bootstrap, permission, loop, cache and retry invariants pass; R2/R3 require measured discovery benefit. |
| 3. Establish authority durability | Backups, restore, fenced failover, outbox/inbox replay and economic reconciliation. | Declared recovery-point/time objectives hold under tested faults. |
| 4. Add status distribution | Stable slot registry, signed generations, CDN adapter, freshness policy and critical-path fallback. | Rollback, stale cache, slot reuse and lost-publication tests pass. |
| 5. Optimize measured hot paths | Indexes, bounded batching, reservation accounting and worker scheduling. | p95/p99 improves without weakening money, quota or memory invariants. |
| 6. Partition authority | Home-shard routing, scoped clocks, migration tooling and per-shard clearing. | Cross-region retries and shard migration produce one logical effect. |
| 7. Add specialist services | Optional search/vector/graph engines and externally qualified rail adapters. | Measured workload benefit exceeds operational and recovery cost. |
| 8. Qualify stronger privacy | Selected Privacy Pass, selective disclosure and a specified PER/ZK relation. | Review exact vectors, metadata leakage, metric/cohort coverage, witness availability and end-to-end cost; qualify hidden-issuer policy separately. |

Measure the new paths before partitioning: utilization dedup, temporal component lookup, protected balances, canonical index advancement, exclusive fee-credit intervals, funded carry, exposure aggregation, quantity slices and custody/closing recovery. Preserve grants, lifetime issuance, installed history, earned liabilities and material allocations through migrations. Federated care requires bounded private deduplication, portable support decisions, local provider failover and explicit program coverage—not a global patient graph.

This is a future-work backlog. The whitepaper does not claim these packages have been implemented, that the afternoon deployment target was tested, or that any hyperscale throughput has been achieved.

> Crypto scope: legacy remains legacy; Chapters 36/38 govern selected assurance and migration.

<a id="page-371"></a>

## Benchmark contract and migration gates

<sub>[PDF page 371](wwaa-master-specification-v5.6.1.pdf#page=387) · section key `scale_benchmarks`</sub>

Replace universal performance assertions with reproducible experiments and explicit failure budgets.

| Benchmark | Required report |
| --- | --- |
| Cryptographic primitive | Algorithm/suite, library/build, CPU, payload/proof size, warm/cold keys, concurrency and p50/p95/p99. A 20-microsecond result applies only to the measured operation. |
| Control path without inference | Quote, reservation, commit and read-barrier latency at increasing load, including hot-key skew and retry rate. |
| Full consultation | Model/version, context/output size, cache behavior, inference time, total cost and time to verified local use. |
| Routing/discovery | Qualified recall, route contacts/hops, bytes, tail latency, pending waiters, probe cost, skew, churn and adversarial advertisements; separate inference time. |
| Status distribution | Compression at multiple revocation densities, bytes/request, cache behavior and observed maximum status age. |
| Fault and recovery | Crash after capture/commit, delayed workers, duplicate events, regional retry, writer fencing and restore reconciliation. |
| Privacy and abuse controls | Linkability assumptions, false-positive/negative rates, user impact, watermark robustness and quota replay tests. |

**ILLUSTRATIVE PLANNING RELATIONS / INPUTS MUST BE MEASURED**

```
shards >= ceil(request_rate / (target_utilization * measured_rate))
# Only for a sufficiently balanced workload.
queue_catchup_seconds = backlog / (drain_rate - arrival_rate)
# Requires drain_rate > arrival_rate.
mean_inflight = arrival_rate * mean_service_seconds
```

Add decisive CDN tests: signed-but-stale replay, an older worker publishing over a newer generation, cache outage, decompression expansion, reused slot indices, and a crash after a committed withdrawal. Add multi-region tests where the same idempotency key or Privacy Pass token arrives concurrently at different gateways.

Promotion to a larger deployment requires demonstrated invariant preservation, a bounded staleness policy, reconciled economic effects and a measured capacity margin. The scalable design is the smallest one that meets those gates for the actual workload; optional engines and proofs remain independently deployable profiles.

The intended optimization result is less custom infrastructure and less synchronous work while preserving the declared core contract. Capability parity must be demonstrated per profile, never expressed as an unqualified 0% loss.

> Crypto scope: legacy remains legacy; Chapters 36/38 govern selected assurance and migration.

[← Chapter 30 — Technical execution](30-technical-execution.md) · [Contents](README.md) · [Chapter 32 — Continuous mesh and STREETS →](32-continuous-mesh-and-streets.md)
