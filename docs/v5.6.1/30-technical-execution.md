# Chapter 30 — Technical execution

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Chapter 29 — Voluntary adoption and transition](29-voluntary-adoption-and-transition.md) · [Contents](README.md) · [Chapter 31 — Lean Core and hyperscale work →](31-lean-core-and-hyperscale-work.md)

<a id="page-356"></a>

## Reference deployment and components

<sub>[PDF page 356](wwaa-master-specification-v5.6.1.pdf#page=372) · section key `deployment`</sub>

Start as a modular service with strong privilege boundaries; split deployments where trust or load requires it.

<a id="figure-24"></a>

**[View figure in the PDF](wwaa-master-specification-v5.6.1.pdf#page=372)** · Figure 24. Reference runtime. Separate trust domains can run separate copies; a consortium does not require one unrestricted shared database.

One authority may host memory, quote, ledger/holds and outbox modules with constrained identities. Optional labor, ecology, migration and systemic services add operational records, measurement inputs and distinct custody/funding authorities. Untrusted sensors, models, registrars or imported evidence cannot reach promotion, policy or posting keys.

Keep model inference behind a bounded adapter. A local model and local embeddings can satisfy a local-only corpus policy when logs, backups and telemetry also stay within that boundary. The protocol itself does not require a GPU, a particular model or a blockchain. Benchmark inference and embedding capacity independently of gateway throughput.

Use PostgreSQL search or an existing Elasticsearch projection initially. Optional ltree/pgvector indexes can serve route candidates in the same database. Add Qdrant or Neo4j only for measured retrieval/traversal needs. Authoritative dependencies and policy checks remain available when projections or semantic routing fail.

Package schemas, signature test vectors, migrations, API contracts and adapters separately. Pin model/embedding versions, index schema and policy revisions in deployment manifests so replay and migration behavior can be explained.

<a id="page-357"></a>

## Worked case: an internal research mesh

<sub>[PDF page 357](wwaa-master-specification-v5.6.1.pdf#page=373) · section key `internal_case`</sub>

A research agent requests operational expertise without importing another division's raw records or authority.

| Step | Concrete behavior and expected record |
| --- | --- |
| 1. Question and quote | R&amp;D asks whether a proposed acquisition workflow fits an operational capacity envelope. The operator service offers a scoped quote for 10 finite FinOps credits. |
| 2. Local computation | The publisher retrieves only permitted telemetry/procedures and returns a bounded recommendation with revision references; underlying host records stay local. |
| 3. Clearing | The SQL driver books 7.0 publisher, 2.8 upstream and 0.2 audit credits under this locally adopted chargeback example. One operation key creates one charge; it is not a mandatory payroll split. |
| 4. Admission | R&amp;D verifies identity, signatures, policy and current evidence, then appends Episode E-41. No workflow setting changes. |
| 5. Evaluation | A local test checks the recommendation against R&amp;D constraints. The adjudicator creates State S@8 using expected head S@7 and cites E-41. |
| 6. Later correction | The operator withdraws a source revision after finding a measurement error. R&amp;D records invalidation and marks S@8 stale. |
| 7. Resolution | R&amp;D reruns the test with corrected evidence, creates S@9 or suspends the dependent action, and records the outcome. |

The three-tenant pilot preserves research, operations and policy authority. Internal credits support chargeback, not automatic cash wages or collateral. ENCLAVE permits separately accepted salary, R&amp;D and surplus policies. Actual task/service evidence and external obligations survive local allocation choices; departmental identity creates no empirical-merit privilege.

Successful demonstration means the full path is observable: quote, receipt, answer, Episode, promotion, dependency, withdrawal and revalidation. The same result can be retrieved after a client timeout, and replay reproduces the authoritative history without a second charge.

> **INTEGRATION POINT**
>
> An MCP tool or A2A task returns the structured envelope to the caller. The client adapter may append it as an Episode, but cannot use its remote service credential to promote it.

<a id="page-358"></a>

## Worked case: a licensed knowledge service

<sub>[PDF page 358](wwaa-master-specification-v5.6.1.pdf#page=374) · section key `external_case`</sub>

A publisher offers ordinary access, reciprocal research use and an explicit bulk license through the same gateway.

A commercial application requests a bounded synthesis. Its enrolled organization receives the illustrative USD 0.012096 quote from the pricing example, with no training permission, an answer-size limit and a fixed expiry. The application accepts within its spending cap, consumes a prepaid balance and receives a signed result and receipt.

The publisher records the actual permitted dependencies and royalty allocation before capture. Upstream balances accrue until payout is economical. The consumer can cite the result within its license and use its own evaluator to decide whether it belongs in State or Notes. A corporate consumer retains these accepted duties inside its enclave; the boundary checks internal-use triggers as well as outbound services.

Later, verified group consumption and broad semantic coverage cause the pricing policy to offer USD 4.467600 for a new consultation, plus a negotiated bulk-license route. The previously accepted quote remains unchanged. The caller can accept the new terms, provide evidence for review, narrow the request or stop.

| Potential evasion | Useful response | Remaining uncertainty |
| --- | --- | --- |
| Many fresh keys | No automatic personal discount; bounded enrollment and allowance policy. | Identity farms and credential proxies still exist. |
| Split sponsored accounts | Aggregate verified sponsor budgets; flag inferred links with confidence. | Public funding ancestry is incomplete and can falsely link users. |
| Human-mediated proxy requests | Bound delegation and output; offer confidential reporting. | Hardware credentials do not reveal the true beneficiary or force funding ownership. |
| Offline reuse outside the license | Retain delivery evidence; review credible attribution reports. | Plaintext reuse cannot be reliably prevented or proven by a receipt alone. |

This is a governable business relationship with measurable abuse controls. Its value does not depend on proving that every extractor loses money, that all sources remain undiscoverable, or that economic penalties execute automatically.

<a id="page-359"></a>

## Failure handling and compensating actions

<sub>[PDF page 359](wwaa-master-specification-v5.6.1.pdf#page=375) · section key `failures`</sub>

**Proposed v5.6.1 application** · [51a / What must still hold at commit?](00-shared-contracts.md#page-51a) · [391a / Keep authority current across a handoff](32-continuous-mesh-and-streets.md#page-391a)

Design recovery from the point where the last durable fact is known.

| Failure point | Required response | Invariant preserved |
| --- | --- | --- |
| Crash after authority commit, before queue publication | Replay the committed outbox entry; worker deduplicates its event ID. | No lost required projection or notification work. |
| Timeout after payment request | Mark unknown; reconcile original intent and provider key. | No second capture to discover the first outcome. |
| Paid result or interval evidence unavailable | Recover the stored answer, or the compute meter/evidence and any promised prefix, through its operation. | Every charge maps to its contract-defined durable evidence. |
| Index worker repeats or arrives out of order | Apply revision/stream guards; do not regress heads or duplicate edges. | Authority and projection remain reconcilable. |
| Withdrawal while graph projection is delayed | Record invalidation in authority, then traverse durable edges. | Known-invalid dependency cannot pass a critical action guard. |
| Quote expires or free quota races | Reject expired acceptance; release unused holds only when no effect is uncertain. Reconcile PAYMENT_UNKNOWN first. | No oversubscribed subsidy, uncovered payment or higher charge. |
| Signing key compromised | Suspend affected grants, publish compromise window, re-evaluate evidence. | Old signatures are not blindly treated as current trust. |
| Provider reversal or chain reorganization | Append economic adjustment; update receipt and reputation eligibility. | History and liabilities remain explainable. |
| Incomplete upstream evidence | Return unknown/truncated or reject the requested assurance profile. | Missing evidence never becomes a successful proof. |

Retries use bounded backoff, a durable next-attempt record and an escalation threshold. Dead-lettering is an unresolved obligation, not success. Dashboards show oldest pending work, affected consumers and the owner responsible for clearing it.

A saga provides durable progress and compensation. It does not provide perfect fair exchange between mutually hostile parties once information has been disclosed. Escrow or a contract may address that residual risk in a selected deployment.

For uncertain checkout, first query status. A replay can execute for the first time. Stop execution retries when the user requests closure. A delayed copy still needs an owner-enforced barrier. See CLS-004–009.

<a id="page-360"></a>

## Operations, capacity and service objectives

<sub>[PDF page 360](wwaa-master-specification-v5.6.1.pdf#page=376) · section key `operations`</sub>

Measure the boundaries separately so a fast cache cannot hide a slow or unsafe authoritative path.

| Signal | Why it matters |
| --- | --- |
| quote / reserve / commit latency | Separates policy and accounting overhead from model execution. |
| result-ready and end-to-end latency | Shows the actual user experience and retrieval/inference bottlenecks. |
| projection watermark and oldest event age | Reveals visibility gaps; time lag alone is insufficient. |
| withdrawal-to-local-invalidation / acknowledgement | Measures containment and notification coverage independently. |
| unknown payments and reconciliation drift | Exposes economic uncertainty and orphan external effects. |
| promotion rejects / conflicts / canary failures | Reveals data quality and concurrent-write pressure. |
| pricing appeals / false positives / subsidy burn | Measures whether abuse defenses harm legitimate access. |

Attach exchange, operation, tenant and revision IDs to traces, while redacting source text, tokens and private evidence. Track publisher output, consumer acceptance and observed outcome as separate events. Use bounded retention for query-level pricing features and restricted access to fraud reports.

### Initial test budgets, to be revised after measurement

For an internal pilot, test a local quote-and-reserve p95 budget of 100 ms excluding model work; 99% of ordinary projection events visible within 5 seconds; and direct authoritative invalidation within 1 second of accepting a verified withdrawal. These are proposed acceptance targets for a declared workload, not established performance. Report queue size, payload size, hardware and failure conditions with every result.

Size storage from event rate times average retained payload and retention, then add replicas, indexes and backup overhead. Keep GPU planning separate: embedding dimensions, model size, batching and concurrency dominate that budget. Measure worst-case lineage fan-out and use traversal quotas so a withdrawal storm cannot starve the authority.

Recovery drills must restore the journal and evidence vault, reconcile external payments, rebuild projections and refresh revocation state before normal publishing resumes. Document operator trust and the chosen recovery-point objective explicitly.

Compute adds job/lease expiry, accepted-token throughput, end-to-end cost and verification coverage. Origin adds extraction lag, search recall, false-positive review load, disclosure audits and aging holds. Report these by profile and tenant.

Retain capacity conflicts, uncertain/prepared holds, remedy aging, denied egress/rights closure, issuance and auction recovery, and outcome population/coverage/censoring. Add installation/use coverage, late accrual, carrying errors, collateral shortfall, quantity recovery, measurement/closing uncertainty and wash-use false positives. Measure actual ecological benefit and voluntary exit. Care adds access/review delays, false exclusion, interrupted service, provider concentration, unpaid work and funded runway; publish only privacy-safe aggregates. Enterprise metrics include policy laundering, border contention, PER delivery gaps, stale status, proof disclosure/cost and reused cover. STREETS metrics: broker, restore, archive, partition, sponsorship and appeals. Attestation metrics: status age, actual cover, claim tails, quota/recovery errors and issuer/access concentration. Chapters 34–39 add branch, crypto, index conservation, carry-cover and fee-credit metrics.

<a id="page-361"></a>

## An executable delivery roadmap

<sub>[PDF page 361](wwaa-master-specification-v5.6.1.pdf#page=377) · section key `roadmap`</sub>

A staged build turns the broad architecture into a demonstrable product before adding its research-heavy features.

<a id="figure-25"></a>

**[View figure in the PDF](wwaa-master-specification-v5.6.1.pdf#page=377)** · Figure 25. An illustrative twelve-week pilot plan. Existing model runtime, identity infrastructure and staff familiarity are assumptions; gate completion controls progress.

| Gate | Concrete deliverable |
| --- | --- |
| Core contract | Schemas, signature vectors, tenant identity, prefix-route R0, idempotent commands, Episodes-only ingress and SQL credits. |
| Memory integrity | Promotion CAS, branch merge, authoritative withdrawals, barrier reads and crash recovery. |
| Pricing and external pilot | Deterministic policy guard, quote reservations, funded free tier, one external rail and reconciliation. |
| Operational release | Restore drill, privacy review, adversarial tests, runbooks and measured workload report; v3.1 gates cover branch rights, repeated anchors and cross-rail quotas. |

Suggested ownership: one engineer for memory and persistence, one for gateway/policy/integration, one for clearing/pricing and test harnesses; add part-time security, domain and accounting review. This is a planning assumption, not a staffing guarantee.

Begin with P1 local utility, prefix discovery and recoverable knowledge service. Add optional compute, mature-debt clearing or physical-commerce pilots after their capability gates. Research verification, public evidence indexes, advanced monetary policy and cross-organization clearing are separate workstreams; Appendix P defines the dependency plan.

<a id="page-362"></a>

## Acceptance gates and adversarial cases

<sub>[PDF page 362](wwaa-master-specification-v5.6.1.pdf#page=378) · section key `acceptance`</sub>

Release on observable invariants and recovery behavior, not on a persuasive architecture diagram.

| Test family | Required pass condition |
| --- | --- |
| Boundary and tenant isolation | Injected external instructions produce no State-head update or unauthorized tool action; foreign-tenant IDs are rejected. |
| Idempotency and concurrency | 100 simultaneous identical operation keys yield one logical effect; a changed body conflicts; concurrent promotions preserve expected-head semantics. |
| Commit and projection faults | Crash after commit, duplicate workers and delayed indexes recover without lost work or false read-barrier success. |
| Payment faults | Capture timeout, duplicate callbacks, reversed payments and result-delivery failure reconcile without duplicate charges. |
| Royalty conservation | Rounding, shared descendants, cycles, missing terms and depth limits preserve balances and explicit suspense. |
| Quotes and free allowance | Parallel reservations cannot exceed quota/subsidy; client max_total holds; accepted quotes never change silently. |
| Trust and lineage | Isolated Sybils, seed-edge attacks, recycled receipts, stale graphs and hidden revoked leaves produce measured, policy-correct outcomes. |
| Classification and extraction | Legitimate broad research, shared exchange users, sponsored users and slow extraction are tested against labeled baselines. |
| Reports and fingerprints | False reports, duplicate reporters and transformed text cannot cause automatic payouts or factual content corruption. |
| Restore and replay | Recovered journal reproduces balances, revisions, allocation liabilities and notification cursors; external effects are reconciled. |

For every test retain input fixture, pinned policy/model/schema versions, expected transitions, actual durable records and an operator-readable result. Signature and canonicalization vectors should be cross-checked by a second implementation before a public interoperability claim.

The production go/no-go criteria are zero known cross-tenant authority violations, zero unbalanced postings, no unexplained duplicate economic effects, and all declared recovery paths exercised. Classifier and retrieval targets require measured error budgets appropriate to the use case.

Compute and origin qualification additionally require Appendices K/L fixtures: denied private egress, uncertain job recovery, exact usage conservation, scoped matching, complete commitment binding and reversible reviewed remedies.

Appendices M–W add uncertain clearing; rights closure/grant attenuation; lifetime issuance/auctions; forecast population/time integrity; booking/dispatch; labor replacement; carrying and control-cluster errors; mass conservation; environmental uncertainty; and authorized migration/exit. These are implementation gates, not certification of physical or institutional outcomes. X–Z add eligibility/key separation, guardian conflict, uncertain care payout, protected program funds, full-cohort bonuses and stress/shortfall recovery. AA–AG add protected claims, gateway races, policy fences, private/public scope, PER delivery/correction, exact metrics, issuer hiding and reserved guarantees. AH–AL add the NET/CLI/RES/DSP/ST fixtures. AM–AP add ATT/PRV/BND/AT scope, privacy, uniqueness and finite-warranty fixtures. AQ–AX add fork/workflow/CRY/MOD fixtures; AY–BF add crypto resilience and indexed-hold fixtures. Retain prior gates.

<a id="page-363"></a>

## V3.1 and concurrency release gates

<sub>[PDF page 363](wwaa-master-specification-v5.6.1.pdf#page=379) · section key `multi_gates`</sub>

These cases make the multi-ledger and compartment extensions concrete enough to test.

| Adversarial fixture | Required outcome |
| --- | --- |
| A withdrawal commits between evaluation and promotion | The promotion fence detects it; no newly eligible revision commits on already-invalidated evidence. |
| One finalized checkpoint anchored to ten ledgers | One checkpoint and one consumption event; ten independent anchor observations. |
| One anchor is reorganized or unconfirmed | Only that observation changes; assessment is recomputed without duplicating or erasing the signed checkpoint. |
| Same coordinate, new key/certificate/schema label | Authorized history and profile schedule are checked; relabeling cannot evade comparison. |
| Clean and poisoned compartments in one OmniRoot | Membership passes only its narrow claim; cross-view policy tests detect unauthorized semantic inconsistency. |
| Authorized offline branches and a late returning holder | Disjoint allowances prevent overspend; unreported rights are not reclaimed merely on expiry. |
| Outbound-only or fully disconnected anchoring | Report exported/pending distinctly from externally verified confirmation. |
| A consumer changes rail or device | The same service quota remains in force; no fresh allowance without an authorized transition. |
| Concurrent duplicate-nullifier redemption | One accepted logical redemption under the online profile; offline limits are explicitly bounded. |
| Fake credit receipts anchored on a strong chain | Timestamp evidence can pass while external economic eligibility remains denied. |

Retain fixtures for proof-size measurements, unsupported algorithms, absent bonds, inconsistent key histories and concurrent claims against several bonds. An implementation claiming a shared maximum must demonstrate its coordination or preallocated enforcement caps under partition.

These are additional gates for enabled profiles. A Lean Core deployment may omit optional mechanisms, but must refuse requests that require their unimplemented assurances.

<a id="page-364"></a>

## Decisions and unresolved research

<sub>[PDF page 364](wwaa-master-specification-v5.6.1.pdf#page=380) · section key `decisions`</sub>

The proposal is strongest when its immediate guarantees and future assurance work are visible side by side.

| Decision | Adopt in the reference build | Work still required |
| --- | --- | --- |
| Storage authority | PostgreSQL journal; rebuildable retrieval projections. | Migration tools for an Elasticsearch-authoritative installation. |
| Routing/discovery | Provisioned peers, authorized prefix routes, direct rendezvous and bounded free sharing. | Semantic overlay adaptation, privacy qualification, open-mesh defenses and paid-group coordination. |
| Attestation | Signed assertions and specified commitments. | Circuit definitions, benchmarks and independent analysis for privacy proofs. |
| Price autonomy | Deterministic evaluator, independent signer, versioned owner-approved bounds. | Calibration on legitimate and adversarial traffic. |
| Multi-ledger trust | Accepted proof profiles and actual funding eligibility. | No universal thermodynamic or dollar-valued forgery scalar is assumed. |
| Compartment roots | Authorized views/branches and portable checkpoint evidence. | Cross-view semantic invariants and witness deployment. |
| Private usage allowance | Publisher-local quota across all drivers. | Federated issuance, unlinkability, recovery and anti-double-spend design. |
| Funded claims / expertise RFKs | Finite pools, historical beneficiary evidence, partial slices and reviewed delivered work. | Actual rights, payout recovery, disputes and empirical usefulness; no biological privilege. |

The composition connects discovery, memory admission, provenance, quote rights, consumption, reputation and correction through durable identities. The success criterion is useful access to another domain's expertise while its owner controls publication and the consumer controls action. Routing evidence introduces a candidate; it never grants either authority.

Choose the first pilot around a concrete workflow with maintained knowledge, real cross-team demand and measurable mistakes. Compare time to a validated answer, correction latency, audit effort, marginal operating cost and user willingness to accept the boundary. Those outcomes determine whether the richer open-market features are worth building.

> **RESEARCH CLAIMS REMAIN LABELED**
>
> No design proves universal Sybil immunity, complete control visibility, ecological valuation, automated title/harm attribution, irresistible decentralization or an end to resource conflict. Stronger profiles need an actual model, funded counterparties, implementation and evidence. Care remains fallible; enduring eligibility does not prove perpetual solvency. Mobility remains a hypothesis. PER needs available authorized evidence; history alone supplies no credit or current validity.

[← Chapter 29 — Voluntary adoption and transition](29-voluntary-adoption-and-transition.md) · [Contents](README.md) · [Chapter 31 — Lean Core and hyperscale work →](31-lean-core-and-hyperscale-work.md)
