# Chapter 20 — Routing and discovery

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Chapter 19 — Multiple ledgers and compartments](19-multiple-ledgers-and-compartments.md) · [Contents](README.md) · [Chapter 21 — Cooperative compute →](21-cooperative-compute.md)

<a id="page-262"></a>

## WWAP-ROUTE / discover expertise

<sub>[PDF page 262](wwaa-master-specification-v5.6.1.pdf#page=275) · section key `route_overview`</sub>

Route a capability or topic to candidate publishers before negotiating access, payment or local use.

WWAP-ROUTE/1.0 is the proposed routing and discovery family added by this update. It closes the bootstrap gap between knowing what expertise is needed and knowing a publisher origin. The reference profile is an application overlay: named capabilities, bounded forwarding and signed referrals carried over HTTPS. NDN supplies design precedents; this profile does not implement the NDN packet protocol. \[[50](references.md#ref-50), [51](references.md#ref-51), [52](references.md#ref-52)\]

<a id="figure-17"></a>

**[View figure in the PDF](wwaa-master-specification-v5.6.1.pdf#page=275)** · Figure 17. Routing finds candidates. Publisher verification, quote acceptance, clearing and local admission remain separate decisions.

A router combines an Attested Answer Store (AAS), Pending Consultation Table (PCT) and Expertise Forwarding Base (EFIB). These are logical responsibilities, not a promise of three physical tables. The EFIB can rank structured prefixes and optional public topic synopses; it never supplies authority to mutate SPINE.

> **THE ROUTING CONTRACT**
>
> Return a permitted cached result, a verifiable publisher referral/quote, or an explicit bounded failure. Discovering a route cannot lower the requested proof, trust, rights, freshness or budget constraints. A fully isolated partition can discover only what its reachable peers or permitted local caches know.

<a id="page-263"></a>

## Precedents and evidence boundaries

<sub>[PDF page 263](wwaa-master-specification-v5.6.1.pdf#page=276) · section key `route_sources`</sub>

Borrow mechanisms with their assumptions intact; research results do not become WWAA service guarantees.

| Precedent | Useful mechanism | Limit retained in this design |
| --- | --- | --- |
| NDN / NLSR / ASF / SVS \[[51](references.md#ref-51)-[55](references.md#ref-55)\] | Named Interests, pending-request aggregation, prefix routing, RTT feedback and dataset synchronization. | An HTTPS adaptation needs its own wire format, trust rules, state machine and recovery behavior. |
| IPFS DHT / IPNI \[[56](references.md#ref-56), [57](references.md#ref-57)\] | Exact provider discovery and optional accelerated indexers. | Exact content/provider lookup does not answer arbitrary semantic expertise queries. An indexer is a discovery dependency. |
| ZeroRAG, Nov. 2026 \[[58](references.md#ref-58)\] | Decentralized semantic neighborhoods, query referrals and adaptation from successful lookups. | Permissioned, non-Byzantine model; reported simulations and bounded contacts do not establish open-mesh robustness. |
| Semord / VecDHT, Sep. 2026 \[[59](references.md#ref-59)\] | Semantic-preserving placement and decentralized vector-search routing. | Data placement and shared vector-space assumptions need adaptation to sovereign publishers that retain their own corpora. |
| DAWN / ANS / ANP \[[60](references.md#ref-60)-[62](references.md#ref-62)\] | Agent descriptions, identity and deployment-specific discovery integration. | They have different governance and status. Treat adapters as optional; no common claim of standardization is implied. |

ZeroRAG reports a 100,000-peer simulation and a recovery experiment after a one-time 50% crash, with replacement and learning over subsequent queries. Its tested contact budget is finite; the results are not an O(log N) hop guarantee or an instantaneous partition-recovery promise. Its threat model excludes Sybil, eclipse and Byzantine blackhole defenses. \[[58](references.md#ref-58)\]

Semord reports over 60% fewer contacted peers against the paper's decentralized baselines. That result belongs to its vector workloads and evaluated system. A WWAA adaptation must separately measure publisher recall, authorization filtering, metadata disclosure, cost and adversarial routing. \[[59](references.md#ref-59)\]

DAWN framework revision -09, dated 20 October 2026, supersedes the earlier -05 reference. It is an individual informational Internet-Draft; semantic matchmaking is outside its stated scope. ANP community work is not a W3C Recommendation. \[[60](references.md#ref-60), [62](references.md#ref-62), [66](references.md#ref-66)\]

<a id="page-264"></a>

## Bootstrap and namespace authority

<sub>[PDF page 264](wwaa-master-specification-v5.6.1.pdf#page=277) · section key `route_bootstrap`</sub>

A mesh can avoid a central runtime registry while retaining explicit initial trust and connectivity.

Provision each enclave with a signed bootstrap bundle: mesh identifier, authorized policy roots, several independently operated seed peers, permitted transport locators, namespace delegations, current epochs and a recovery contact procedure. Distribute it through existing organizational provisioning or an approved offline import. A node with no peers, no reachable locator and no trusted introduction cannot discover a global mesh.

| Name class | Authority meaning | Admission rule |
| --- | --- | --- |
| Organizational namespace | An authority delegates /org/example/lab to a publisher or subordinate namespace owner. | Validate the delegation chain, permitted prefix, signer scope, expiry and revocation before installing an authoritative route. |
| Public topic namespace | /science/materials/cryo is a non-exclusive expertise claim. | Verify advertiser identity and apply local evidence/rate limits; similarity does not establish ownership or truth. |
| Local enclave alias | An administrator maps an internal name to approved publishers. | Keep alias policy and export rules local; do not silently make the mapping global. |
| Self-certifying peer identity | A cryptographic peer identity can identify a key holder. | Require a policy binding for an organization, role or capability; key possession alone grants none. |

A signed advertisement proves that its issuer made the statement. Namespace authorization is an additional check. Store issuer identity independently from its current key so rotation cannot erase sequence or withdrawal history. Use monotonic advertisement revisions and signed tombstones; reject an old revision even when its transport cache is fresh.

DNS and public web search are optional bootstrap sources in the deployment profile. DNS-free operation requires preconfigured addresses or another permitted locator mechanism plus a compatible private identity/TLS profile. Removing a global registrar does not remove the need for addressing, certificates, time assumptions or reachability.

> **PARTITION SEMANTICS**
>
> Within a disconnected enclave, retain local routes and approved cached data under the enclave's freshness policy. Mark remote reachability and external status as unknown when they cannot be checked. Do not advertise global discovery or current external revocation as available.

<a id="page-265"></a>

## Structured prefix control plane

<sub>[PDF page 265](wwaa-master-specification-v5.6.1.pdf#page=278) · section key `route_prefix`</sub>

Separate signed capability publication from next-hop reachability and fast per-request selection.

<a id="figure-18"></a>

**[View figure in the PDF](wwaa-master-specification-v5.6.1.pdf#page=278)** · Figure 18. Origin evidence survives propagation; each router derives and expires its own local next-hop candidates.

An advertisement binds mesh, namespace, canonical component path, issuer, authorized branch/key history, sequence, capability/proof profiles, endpoint locators, export audience and expiry. The advertisement is immutable signed evidence. A local candidate additionally records the incoming peer, hop cost, measurement age and validation policy. A forwarded advertisement is not a newly delegated namespace.

Use component-wise longest-prefix matching within an explicitly selected namespace. Define normalization and reject ambiguous encodings; /ops/cryo must not match /ops/cryogenic through a raw string prefix test. If several permitted publishers match the same topic, retain alternatives and apply the forwarding policy. An organization-authority request cannot silently fall back to an unrelated broad topic.

V0 exchanges bounded advertisement deltas and tombstones with configured peers using cursors, leases and periodic repair. Later profiles may adopt an SVS-style synchronization protocol. SVS synchronizes datasets and suppresses redundant updates; it does not create peer connectivity or authorize names, and its state-vector traffic still grows with participants. \[[54](references.md#ref-54)\]

NLSR is a useful precedent for authenticated name-prefix routing. A distributed WWAA profile must specify its own path/loop controls and export policy before claiming NLSR interoperability. Pin the supported wire and synchronization versions. \[[55](references.md#ref-55)\]

Work/stewardship capabilities and approved resource metadata are scoped hints. They confer no physical custody, permission, service reservation or royalty. Repaired/open hardware is eligible under its actual profile; brand, biology and an inferred capital cluster are not quality assertions. Care discovery exposes coarse service capability; identifiable need, diagnoses, home locations and schedules require scoped private dispatch authority.

<a id="page-266"></a>

## Semantic discovery without corpus export

<sub>[PDF page 266](wwaa-master-specification-v5.6.1.pdf#page=279) · section key `route_semantic`</sub>

Publish an explicitly approved description of expertise, then treat similarity as a candidate-generation signal.

Make semantic routing an optional profile. Each publisher selects discoverable metadata and computes a compact Topic Synopsis: public descriptions, approved centroids, optional navigation/referral information, and an audience policy. Keep private SPINE embeddings and source documents outside the published synopsis unless their owner explicitly approves that disclosure.

| Synopsis field | Required meaning |
| --- | --- |
| Embedding profile | Model identifier and digest, tokenizer/preprocessing version, dimension, normalization and distance metric. Only compatible profiles are compared. |
| Publication scope | Metadata revision, topic taxonomy, approved audience, size/centroid limits and signed policy/checkpoint binding. |
| Freshness and history | Issuer sequence, issued/expiry times, superseded synopsis identity and withdrawal reference. |
| Validation state | Signature and authority checks, schema/finite-value checks, local admission policy and measurement provenance. |
| Routing evidence | Observed successful referrals and latency, distinguished from publisher-controlled claims and optional price hints. |

A centroid or simprint is a disclosure, not a privacy proof. Rare topics, scarce strategies, timing and query features can expose value before purchase. Publish only approved metadata; budgets and grants also govern sentinel probes, input transfers and feature indexes. Use authorized channels for detailed consultations. \[[58](references.md#ref-58)\]

An overlay may explore semantic neighborhoods and learn useful shortcuts, but reserve diverse fallback neighbors to avoid a reinforcing clique. Keep separate limits for advertisement bytes, queries, explored peers and topology updates. Signatures authenticate claimed centroids; they do not verify expertise or honest coverage. Semord's placement/VecDHT mechanisms and ZeroRAG's referral learning are distinct research options, not interchangeable mandatory components. \[[58](references.md#ref-58), [59](references.md#ref-59)\]

> **RESEARCH PROFILE**
>
> The 4-16 KB synopsis range, logarithmic routing and high churn tolerance are evaluation targets for the chosen encoding, topology and workload. A compatible local vector index does not by itself implement a decentralized overlay.

<a id="page-267"></a>

## E-ASF / constrain, then rank

<sub>[PDF page 267](wwaa-master-specification-v5.6.1.pdf#page=280) · section key `route_forwarding`</sub>

**Proposed v5.6.1 application** · [279a / Decide what a receipt can establish](21-cooperative-compute.md#page-279a)

Hard policy checks establish eligibility; a bounded utility score orders the remaining choices.

Apply namespace authority, rights/proofs, audience, fresh reachability, transport, capacity, budget and local policy gates first. Rank eligible service quality and complete cost; retain candidate/evidence snapshots for explanation. Task-specific operating authority differs from economic privilege: manufacturer identity and bonded wealth do not establish usefulness.

**PROPOSED UTILITY / PRICE HINTS NEVER AUTHORIZE A CHARGE**

```
eligible = authority_ok and profile_ok and audience_ok
           and freshness_ok and trust_ok and budget_ok
sim = bounded_similarity(query, synopsis)       # [0, 1]
trust = bounded_publisher_evidence(policy)     # [0, 1]
cost = min(1, estimated_all_in_units / max(1, budget_units))
lat = min(1, srtt_ms / max(1, latency_reference_ms))
U = w_sim*sim + w_trust*trust - w_cost*cost - w_lat*lat
# Dimensionless weights and scales are versioned local policy.
```

Measure hop transport reliability separately from end-to-end publisher quality. Router SRTT does not include all inference or payment latency; retain consultation completion metrics as another field. Missing observations remain unknown with a configured exploration policy. A sender-provided promotion rate or a cheap advertised price is untrusted until supported by local evidence or a binding quote.

Forward to an eligible preferred peer with a signed request deadline and maximum hop count. The per-hop wrapper carries remaining hops, an attempt ID and duplicate/loop detection state; the origin request digest remains stable. Cap branch fan-out and total exploration, not only depth. Distinct request instances can share computation only under the PCT rules.

Probe alternatives within separate request, byte, compute and monetary budgets. V0 probes advertisements or free quotes; it does not launch speculative paid work. An example 5% exploration rate is a tunable WWAA experiment, not a standard NDN ASF setting. ASF documents periodic SRTT probing, with interval configuration. \[[53](references.md#ref-53)\]

> **NO SILENT DOWNGRADE**
>
> A BUDGET_TOO_LOW or TRUST_FLOOR_UNMET result may invite caller renegotiation. It cannot lower the trust floor, change the proof profile, widen the audience or increase max_total without new authorized consent.

<a id="page-268"></a>

## AAS / rights and freshness at the edge

<sub>[PDF page 268](wwaa-master-specification-v5.6.1.pdf#page=281) · section key `route_cache`</sub>

Cache reuse is an independently authorized delivery of an exact signed result.

| Check before serving | Reference behavior |
| --- | --- |
| Exact reusable object | Bind exact result/snapshot, grant/audience/actions, lineage and current policy; include scarcity allocation identity where required. Preserve the origin signature. |
| Audience and commercial rights | Require explicit reuse rights. A paid body, buyer-specific canary or scarce seat is not a transferable entitlement or public cache license. |
| Cryptographic evidence | Validate signature/key history, required checkpoint/inclusion evidence and the binding to the served bytes. Signature validity is separate from current status. |
| Freshness and withdrawal | Verify signed absolute validity and the required status generation/age. Reject locally known withdrawal immediately; revalidate dependencies under consumer policy. |
| Access and poisoning controls | Partition by tenant/audience, bound object and proof sizes, quarantine failures, and reject metadata that attempts to widen rights. |

A receiver-bound answer must not be repackaged as if it were signed for every waiter. For reusable answers, define an origin-signed content envelope with a permitted audience and separate request-bound delivery/receipt envelopes. Each consumer still appends its own Episode and makes its own promotion decision. Cached reuse earns another upstream share only under an accepted unit contract. Material/installation observations retain status and uncertainty; stale evidence is no current physical guarantee.

Use the signed status-distribution profile from the hyperscale addendum. A W3C bitstring is not intrinsically a fixed 4 KB object: its baseline one-bit list is at least 131,072 entries, or 16 KiB before compression. Compression, fetching frequency and status age are workload-dependent. \[[44](references.md#ref-44)\]

A cache cannot guarantee that an unseen withdrawal is never served during an allowed freshness interval or a partition. Set maximum accepted status age per use; deny or return an explicitly stale, non-actionable result when that bound cannot be met. For strict action freshness, consult an authoritative status barrier through a reachable trusted path.

NDN Data freshness measures time since arrival at a cache; it is not the WWAA withdrawal contract. Absolute signed timestamps, sequence rollback checks and consumer dependency guards remain required. \[[65](references.md#ref-65)\]

<a id="page-269"></a>

## PCT / coalesce work, preserve obligations

<sub>[PDF page 269](wwaa-master-specification-v5.6.1.pdf#page=282) · section key `route_pct`</sub>

Identical query text is insufficient to merge identities, licenses, budgets or economic effects.

V0 collapses only free, public, read-equivalent work with shared-result permission. Bind inputs, audience, grant/actions, freshness and profiles. Separately licensed seats, buyer-specific canaries and bookings cannot merge by text equality. Compute/freight batching uses its own capacity and price contract.

Persist separate waiter rows with original request ID/digest, authorized principal, deadline, reply capability and any hold reference. One fenced owner performs upstream work; other waiters subscribe. Limit waiter count as well as pending groups. A canceled or expired waiter cannot cancel work still owned by others, and an expired worker lease does not prove that remote execution stopped.

| Paid group profile / optional | Explicit contract |
| --- | --- |
| Audience and price | The publisher quotes one defined reusable result for an explicit closed group; it agrees that this is one economic purchase. |
| Frozen acceptance | Member intents -&gt; frozen manifest -&gt; publisher quote -&gt; allocation vector -&gt; payer acceptances -&gt; group contract. Bind rights, liabilities and failure/refund terms; no silent late join or charge increase. |
| Conservation | Sum of accepted payer shares plus funded subsidy equals the quoted group total. Separate routing charges require their own disclosed allocation. |
| Result and reputation | One upstream result and funded value; separate deliveries/admission outcomes. Do not multiply spending evidence by the number of waiters. |

**WORKED GROUP PURCHASE / NOT AN AUTOMATIC PCT PROPERTY**

```
group_price = 15000        # USD units, exponent 6 = $0.015
participants = 50
share_per_participant = 300 # $0.000300; 50 * 300 = 15000
publisher = 10500; upstream = 4200; audit = 300
# 70/28/2 is allocated once from the 15000-unit purchase.
# Illustration assumes a permitted group license and no extra fees.
```

Paid coalescing remains a later profile. V0 does not move a private or separately licensed consultation into a public pool. Cross-tenant pooling needs a trusted coordinator or independently accepted funding commitments; a router cannot manufacture spending authority by collecting requests.

<a id="page-270"></a>

## Relay, rendezvous and recovery

<sub>[PDF page 270](wwaa-master-specification-v5.6.1.pdf#page=283) · section key `route_transport`</sub>

The first useful overlay discovers a publisher; the consultation can then follow the permitted delivery mode.

<a id="figure-19"></a>

**[View figure in the PDF](wwaa-master-specification-v5.6.1.pdf#page=283)** · Figure 19. Both modes preserve an origin-signed request/response binding. The rendezvous path exposes the direct endpoint relationship.

| Mode | Behavior and limits |
| --- | --- |
| Direct rendezvous / v0 default | Return a signed publisher referral or quote bound to request digest, endpoint, audience, profiles, expiry and nonce. The caller verifies and accepts it before direct HTTPS consultation. |
| In-band relay / optional | Carry responses along authenticated pending-request state. Use scoped reply capabilities and end-to-end payload encryption where required; intermediaries need only permitted routing metadata. |
| Long work / restart | Persist operation identity before dispatch. Return 202 with an authenticated status resource when needed; reconnect without holding an unbounded HTTP request or database transaction. |

Relaying can hide a caller's direct network address from the publisher, but does not establish anonymity. Adjacent peers see locators; query metadata, credentials, payment, timing and collusion can correlate a caller. A stronger privacy mode requires its own threat model and implementation. DPoP proofs bind the HTTP URI and method, so a proof for a router is not replayed as authorization at a different publisher. \[[12](references.md#ref-12)\]

Before paid acceptance, route failures may select another eligible candidate within the budget/deadline. After acceptance or PAYMENT_UNKNOWN, reconcile the original operation. A second paid consultation needs explicit authorization; retain the first liability and reserve both possible charges within the authorized aggregate cap. A new quote alone does not cancel the first purchase.

<a id="page-271"></a>

## Routing failures and adversarial controls

<sub>[PDF page 271](wwaa-master-specification-v5.6.1.pdf#page=284) · section key `route_failures`</sub>

Bound availability loss and resource exposure without claiming that signatures prevent censorship or eclipse.

| Condition / typed code | Required response |
| --- | --- |
| NO_ROUTE / NO_EXPERTISE | Return a bounded negative result with scope and age; try independent permitted peers if any remain. Do not treat this as proof that expertise does not exist. |
| STALE_ADVERTISEMENT / LOOP / HOP_LIMIT | Expire or penalize the local path, suppress duplicate attempts and stop at the caller's deadline/fan-out limit. |
| BUDGET_TOO_LOW / TRUST_FLOOR_UNMET | Return the unmet constraint. A caller may authorize changed terms; the router may not change them. |
| CONSISTENCY_LAG_EXCEEDED / PROVENANCE_WITHDRAWN | Do not serve a violating cached answer. Before acceptance, seek another eligible candidate; after an economic effect, reconcile first. |
| QUOTA_LIMIT / OVERLOADED | Apply bounded backoff and Retry-After where appropriate; protect per-face, per-identity and tenant-wide pending capacity. |
| PAYMENT_UNKNOWN / EXECUTION_UNKNOWN | Persist uncertainty and recover by original operation ID. Do not release potentially spent rights or launch an unapproved replacement. |

Encode routing NACK semantics as signed application results or RFC 9457 problem details, not invented HTTP codes. HTTP 402 remains the proposed quote/payment profile; 412 applies to actual request preconditions, 429 to rate limits, and 503 to temporary unavailability. The application code states the precise routing condition. \[[9](references.md#ref-9)-[11](references.md#ref-11)\]

Limit advertisement count/size, namespace breadth, candidate fan-out, PCT groups, waiter rows, bytes, CPU and held value. Admit unvouched peers into a bounded discovery pool with explicit graduation evidence. Trust or a funded deposit can affect admission, but neither proves expertise. Any bond penalty needs an accepted proof, adjudication and enforcement contract.

Hashcash may price admission under an optional challenge profile; it does not eliminate flooding and verification itself needs a bound. A refundable hold imposes liquidity/state costs, not necessarily a net attack cost. Preserve independent bootstrap peers and periodic diversity probes against eclipse. Malicious routers can drop, replay, delay, correlate and bias discovery indefinitely when all available paths are compromised. \[[42](references.md#ref-42)\]

<a id="page-272"></a>

## Optional search and DNS bridges

<sub>[PDF page 272](wwaa-master-specification-v5.6.1.pdf#page=285) · section key `route_bridge`</sub>

Treat external discovery as untrusted candidate introduction, then apply the same publisher and route validation.

Search engines, enterprise catalogs, DNS/ANS/DAWN adapters and IPNI-style indexers may accelerate cold starts. An adapter returns a candidate origin and provenance of the hint; it does not return trusted answer text, establish namespace authority or create an EigenVouch endorsement. A hint remains UNKNOWN until the relevant local policy checks pass. \[[56](references.md#ref-56), [57](references.md#ref-57), [60](references.md#ref-60)-[62](references.md#ref-62)\]

| Bridge stage | Guard |
| --- | --- |
| Accept a hint | Normalize and validate origin, discovery profile, size and source. Bound redirects, lookup count, deadline and response bytes. |
| Fetch a manifest | Use a restricted egress client; block unintended private/link-local/metadata destinations and recheck redirect/resolution changes. Internal origins require explicit local policy. |
| Validate a publisher | Verify an authorized identity/key chain, manifest freshness, allowed endpoints and required profiles. A self-signed manifest is only a claim until trusted. |
| Install a candidate | Store source and expiry separately from verified origin evidence. Use the same namespace, trust and budget gates as native advertisements. |
| Accept a result | Verify signed answer/receipt and required provenance, append an Episode, then perform local admission and promotion. |

Keep /wwap/manifest as the reference API and /.well-known/wwap.json as the proposed well-known convention. The path /.well-known/spine.json may be a documented compatibility alias; it does not define a second identity. Registration work remains before public standardization. No promise of automatic indexing follows from adding a short manifest or robots/AIPREF metadata. \[[26](references.md#ref-26), [50](references.md#ref-50)\]

When a bridge fails, continue over already provisioned native peers if a permitted path exists. When DNS, certificates, all seeds or all independent paths are unavailable, report the affected dependency. A mesh with optional public search still needs reachable expertise and an authenticated route to it.

> **NO AUTHORITY TRANSFER**
>
> A search result, DNS record, advertisement, vector match, route success or payment receipt cannot promote a claim into State. Each mechanism contributes a different piece of evidence; the consumer's SPINE boundary remains authoritative.

<a id="page-273"></a>

## Routing rollout and qualification

<sub>[PDF page 273](wwaa-master-specification-v5.6.1.pdf#page=286) · section key `route_release`</sub>

Ship a small deterministic route profile first, then add semantic and economic sophistication independently.

| Stage | Implementation | Completion evidence |
| --- | --- | --- |
| R0 / configured prefix mesh | Signed seed bundle, delegated prefixes, bounded peer exchange, local EFIB, direct rendezvous and free public coalescing. | Cold start with public DNS/search disabled; two independent paths; expiry/rotation/tombstone, loop and crash recovery cases pass. |
| R1 / shared answer service | AAS rights/freshness checks, status barriers, tenant isolation, durable waiters and deterministic metrics. | No unauthorized cross-audience cache hit; a known withdrawal blocks delivery; stale status follows explicit policy. |
| R2 / semantic pilot | Public synopses with pinned embedding profile, exact local baseline, optional pgvector index and bounded referral walks. | Recall@k and policy-qualified discovery measured on labeled questions; hot-topic load, skew, churn and leakage are reported. |
| R3 / federated optimization | Optional topology adaptation, synchronized advertisements, public bridges and specifically licensed paid groups. | Adversarial referrals/eclipses and accounting faults are exercised; no duplicate effect or enlarged liability. |

V0 uses HTTPS over TCP; negotiate HTTP/2 where supported. HTTP/3 over QUIC is optional and needs tested proxy/firewall fallback. One PostgreSQL database can hold routes, pending work, cache metadata and the existing journal. ltree/pgvector are optional indexes; SQLite or plain PostgreSQL can implement R0 with canonical paths and bounded candidates. \[[63](references.md#ref-63), [64](references.md#ref-64)\]

**ROUTING CAPACITY MODEL / MEASURE HOT KEYS AND TAILS**

```
pending_groups ~= group_arrival_rate * mean_pending_seconds
waiter_rows ~= request_arrival_rate * mean_wait_seconds
heartbeat_bytes_per_second ~= peers * bytes_per_delta / interval
# Also count repair, signatures, tombstones and burst retransmission.
work_saved = collapsed_request_count - upstream_execution_count
```

Report successful qualified discovery, recall against a labeled reachable-publisher oracle, hops/contacts, p50/p95/p99 latency, bytes, status age, compute/monetary probe spend and recovery time. Separate overlay control time from model inference. Benchmark absolute candidate recall after authorization filters, not only approximate-neighbor speed.

Appendix H supplies draft envelopes, schema and forwarding pseudocode. These are implementation design artifacts, not a tested routing stack or a claim that an open mesh inherits the performance of its research antecedents. NET adds signed sponsorship/coverage; CLIENT canaries report scoped exit evidence, not universal delisting authority.

[← Chapter 19 — Multiple ledgers and compartments](19-multiple-ledgers-and-compartments.md) · [Contents](README.md) · [Chapter 21 — Cooperative compute →](21-cooperative-compute.md)
