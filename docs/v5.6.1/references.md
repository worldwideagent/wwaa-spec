# Reference register

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Reading reference and glossaries](glossary.md) · [Contents](README.md) · [Chapter 40 — Commerce closure and replacement →](40-commerce-closure-and-replacement.md)

<a id="page-669"></a>

## Sources / 1

<sub>[PDF page 669](wwaa-master-specification-v5.6.1.pdf#page=692) · section key `refs_1`</sub>

Numbered publications, WWAA design records and evidence limits.

<a id="ref-1"></a>

**\[1\] WWAA design record / Original architecture**<br>
Project proposal, 19 November 2026. SPINE, WWAP, EigenVouch, VOUCH, the four settlement tiers and creator allocations.

<a id="ref-2"></a>

**\[2\] Model Context Protocol - architecture**<br>
<https://modelcontextprotocol.io/specification/2026-07-28/architecture><br>
Primary specification for the host/client/server model and tools, resources and prompts.

<a id="ref-3"></a>

**\[3\] Agent2Agent Protocol - specification**<br>
<https://a2a-protocol.org/latest/specification/><br>
Primary specification for agent discovery, messages, tasks, artifacts and extensions. Pin an implementation version.

<a id="ref-4"></a>

**\[4\] W3C - PROV-DM: The PROV Data Model (2013)**<br>
<https://www.w3.org/TR/prov-dm/><br>
Entities, activities, agents and derivation as an interoperable provenance vocabulary.

<a id="ref-5"></a>

**\[5\] PostgreSQL 18 - transaction isolation**<br>
<https://www.postgresql.org/docs/18/transaction-iso.html><br>
Serializable execution and transaction-retry obligations; local database guarantees only.

<a id="ref-6"></a>

**\[6\] Elasticsearch 8.19 - Bulk API**<br>
<https://www.elastic.co/guide/en/elasticsearch/reference/8.19/docs-bulk.html><br>
Version-pinned documentation of independently reported bulk item outcomes.

<a id="ref-7"></a>

**\[7\] Elasticsearch - the refresh parameter**<br>
<https://www.elastic.co/docs/reference/elasticsearch/rest-apis/refresh-parameter><br>
The distinction between committed writes and visibility to search.

<a id="page-670"></a>

## Sources / 2

<sub>[PDF page 670](wwaa-master-specification-v5.6.1.pdf#page=693) · section key `refs_2`</sub>

Numbered publications, WWAA design records and evidence limits.

<a id="ref-8"></a>

**\[8\] Celery - tasks and acknowledgement behavior**<br>
<https://docs.celeryq.dev/en/stable/userguide/tasks.html><br>
Task redelivery and the need for idempotent application effects.

<a id="ref-9"></a>

**\[9\] IANA - HTTP Status Code Registry**<br>
<https://www.iana.org/assignments/http-status-codes/><br>
Registered and unassigned HTTP status codes, including the proposed 490, 495 and 496 values discussed in the design.

<a id="ref-10"></a>

**\[10\] RFC 9110 - HTTP Semantics (2022)**<br>
<https://www.rfc-editor.org/rfc/rfc9110.html><br>
Status meanings, conditional requests and the reserved 402 status; it does not define a payment protocol.

<a id="ref-11"></a>

**\[11\] RFC 9457 - Problem Details for HTTP APIs (2023)**<br>
<https://www.rfc-editor.org/rfc/rfc9457.html><br>
Machine-readable application errors with an extensible problem-details body.

<a id="ref-12"></a>

**\[12\] RFC 9449 - OAuth 2.0 DPoP (2023)**<br>
<https://www.rfc-editor.org/rfc/rfc9449.html><br>
Sender-constrained tokens, proof fields, freshness and replay controls.

<a id="ref-13"></a>

**\[13\] RFC 8785 - JSON Canonicalization Scheme (2020)**<br>
<https://www.rfc-editor.org/rfc/rfc8785.html><br>
Deterministic JSON representation for reproducible hashing and signing.

<a id="ref-14"></a>

**\[14\] RFC 7515 - JSON Web Signature (2015)**<br>
<https://www.rfc-editor.org/rfc/rfc7515.html><br>
A standard structured signature format; application semantics remain profile-defined.

<a id="page-671"></a>

## Sources / 3

<sub>[PDF page 671](wwaa-master-specification-v5.6.1.pdf#page=694) · section key `refs_3`</sub>

Numbered publications, WWAA design records and evidence limits.

<a id="ref-15"></a>

**\[15\] RFC 9162 - Certificate Transparency v2 (2021)**<br>
<https://www.rfc-editor.org/rfc/rfc9162.html><br>
Design precedent for signed checkpoints, inclusion/consistency proofs and auditing.

<a id="ref-16"></a>

**\[16\] Goldwasser, Micali and Rackoff - Knowledge Complexity (1989)**<br>
<https://doi.org/10.1137/0218012><br>
The Knowledge Complexity of Interactive Proof Systems, SIAM Journal on Computing 18(1). Formal zero-knowledge antecedent.

<a id="ref-17"></a>

**\[17\] Kamvar, Schlosser and Garcia-Molina - EigenTrust (2003)**<br>
<https://archives.iw3c2.org/www2003/cdrom/papers/refereed/p446/p446-kamvar/index.html><br>
The EigenTrust Algorithm for Reputation Management in P2P Networks. Trust propagation and pretrusted-peer precedent.

<a id="ref-18"></a>

**\[18\] Cao et al. - SybilRank / fake-account detection (2012)**<br>
<https://www.usenix.org/conference/nsdi12/technical-sessions/presentation/cao><br>
Aiding the Detection of Fake Accounts in Large Scale Social Online Services, NSDI. Graph-based detection assumptions.

<a id="ref-19"></a>

**\[19\] Stripe - supported currencies and charge limits**<br>
<https://docs.stripe.com/currencies><br>
Currency amount conventions and published minimum charge amounts.

<a id="ref-20"></a>

**\[20\] Stripe - idempotent requests**<br>
<https://docs.stripe.com/api/idempotent_requests><br>
Provider-side retry safety; the application retains its own durable operation journal.

<a id="ref-21"></a>

**\[21\] Stripe - receive events in a webhook endpoint**<br>
<https://docs.stripe.com/webhooks><br>
Signature checks, duplicate delivery and event-ordering considerations.

<a id="page-672"></a>

## Sources / 4

<sub>[PDF page 672](wwaa-master-specification-v5.6.1.pdf#page=695) · section key `refs_4`</sub>

Numbered publications, WWAA design records and evidence limits.

<a id="ref-22"></a>

**\[22\] Stripe - how disputes work**<br>
<https://docs.stripe.com/disputes/how-disputes-work><br>
Dispute lifecycle and reversal exposure after a payment has been accepted.

<a id="ref-23"></a>

**\[23\] Lightning Labs - L402 protocol specification**<br>
<https://docs.lightning.engineering/the-lightning-network/l402/protocol-specification><br>
Macaroon/preimage credentials and payment-based service entitlements.

<a id="ref-24"></a>

**\[24\] Ethereum developer documentation - proof of stake**<br>
<https://ethereum.org/developers/docs/consensus-mechanisms/pos/><br>
Protocol-specific finality and its distinction from ordinary transaction inclusion.

<a id="ref-25"></a>

**\[25\] Ethereum developer documentation - Validium**<br>
<https://ethereum.org/developers/docs/scaling/validium/><br>
Validity proofs with a separate offchain data-availability assumption.

<a id="ref-26"></a>

**\[26\] RFC 8615 - Well-Known Uniform Resource Identifiers (2019)**<br>
<https://www.rfc-editor.org/rfc/rfc8615.html><br>
Well-known discovery locations and registration procedures.

<a id="ref-27"></a>

**\[27\] Qdrant - consistency guarantees**<br>
<https://qdrant.tech/documentation/scaling/consistency-guarantees/><br>
Engine-specific write ordering and read consistency; not a cross-engine atomicity guarantee.

<a id="ref-28"></a>

**\[28\] RFC 9334 - RATS Architecture (2023)**<br>
<https://www.rfc-editor.org/rfc/rfc9334.html><br>
Attester evidence, verifier appraisal and relying-party policy for execution attestation.

<a id="page-673"></a>

## Sources / 5

<sub>[PDF page 673](wwaa-master-specification-v5.6.1.pdf#page=696) · section key `refs_5`</sub>

Numbered publications, WWAA design records and evidence limits.

<a id="ref-29"></a>

**\[29\] RFC 8037 - CFRG algorithms in JOSE (2017)**<br>
<https://www.rfc-editor.org/rfc/rfc8037.html><br>
Ed25519/Ed448 and related algorithm use in JOSE; select a deployment-approved suite.

<a id="ref-30"></a>

**\[30\] WWAA design record / WWAP-PRICE**<br>
Project proposal, 19 November 2026. Pricing cohorts, convex tariffs, funding and sweep signals, reporting and bounties.

<a id="ref-31"></a>

**\[31\] W3C - Web Authentication Level 3**<br>
<https://www.w3.org/TR/webauthn-3/><br>
Credential authentication, user-verification meaning and authenticator/attestation boundaries.

<a id="ref-32"></a>

**\[32\] Victor - Address Clustering Heuristics for Ethereum (2020)**<br>
<https://ifca.ai/fc20/preproceedings/31.pdf><br>
Primary research into address-association heuristics and their assumptions.

<a id="ref-33"></a>

**\[33\] Kirchenbauer et al. - A Watermark for Large Language Models (2023)**<br>
<https://proceedings.mlr.press/v202/kirchenbauer23a.html><br>
ICML: statistical watermarking and detection under specified generation assumptions.

<a id="ref-34"></a>

**\[34\] Jovanovic, Staab and Vechev - Watermark Stealing (2024)**<br>
<https://proceedings.mlr.press/v235/jovanovic24a.html><br>
ICML: practical spoofing and scrubbing against evaluated text-watermark schemes.

<a id="ref-35"></a>

**\[35\] RFC 9576 - The Privacy Pass Architecture (2024)**<br>
<https://www.rfc-editor.org/rfc/rfc9576.html><br>
Privacy-preserving authorization architecture and deployment assumptions.

<a id="page-674"></a>

## Sources / 6

<sub>[PDF page 674](wwaa-master-specification-v5.6.1.pdf#page=697) · section key `refs_6`</sub>

Numbered publications, WWAA design records and evidence limits.

<a id="ref-36"></a>

**\[36\] WWAA design record / Version 3.1 architecture**<br>
Project proposal, 19 November 2026. VOUCH-MULTI, proof weighting, Colored OmniRoots, partitions and cross-rail usage.

<a id="ref-37"></a>

**\[37\] Nakamoto - Bitcoin: A Peer-to-Peer Electronic Cash System (2008)**<br>
<https://bitcoin.org/bitcoin.pdf><br>
PoW history, timestamping and simplified payment verification assumptions.

<a id="ref-38"></a>

**\[38\] Bitcoin Core - chain.h / nChainWork**<br>
<https://github.com/bitcoin/bitcoin/blob/master/src/chain.h><br>
Implementation describes chainwork as expected hash work. Pin a reviewed commit before implementation.

<a id="ref-39"></a>

**\[39\] Kiayias, Miller and Zindros - Non-Interactive Proofs of Proof-of-Work**<br>
<https://eprint.iacr.org/2017/963><br>
Cryptology ePrint 2017/963. A specific succinct-proof construction, not generic proof compatibility across all chains.

<a id="ref-40"></a>

**\[40\] Ethereum developer documentation - weak subjectivity**<br>
<https://ethereum.org/developers/docs/consensus-mechanisms/pos/weak-subjectivity/><br>
Checkpoint and freshness trust assumptions for PoS verification.

<a id="ref-41"></a>

**\[41\] Ethereum developer documentation - light clients**<br>
<https://ethereum.org/developers/docs/nodes-and-clients/light-clients/><br>
Network-specific lightweight verification and its trust/availability model.

<a id="ref-42"></a>

**\[42\] Back - Hashcash: A Denial of Service Counter-Measure (2002)**<br>
<https://inet.haw-hamburg.de/teaching/ws-2018-19/technik-und-technologie-vernetzter-systeme/papers/hashcash2002.pdf><br>
Original paper, university-hosted copy. Request work as an abuse-throttling cost mechanism.

<a id="page-675"></a>

## Sources / 7

<sub>[PDF page 675](wwaa-master-specification-v5.6.1.pdf#page=698) · section key `refs_7`</sub>

Numbered publications, WWAA design records and evidence limits.

<a id="ref-43"></a>

**\[43\] RFC 9578 - Privacy Pass Issuance Protocols (2024)**<br>
<https://www.rfc-editor.org/rfc/rfc9578.html><br>
Privately verifiable VOPRF and publicly verifiable blind-RSA issuance variants.

<a id="ref-44"></a>

**\[44\] W3C - Bitstring Status List v1.0 (2025)**<br>
<https://www.w3.org/TR/vc-bitstring-status-list/><br>
Recommendation for credential status, list size, encoding, validation and privacy considerations.

<a id="ref-45"></a>

**\[45\] SQLite - Write-Ahead Logging**<br>
<https://sqlite.org/wal.html><br>
Single-writer concurrency and same-host WAL constraints relevant to an embedded prototype.

<a id="ref-46"></a>

**\[46\] RFC 9577 - Privacy Pass HTTP Authentication (2024)**<br>
<https://www.rfc-editor.org/rfc/rfc9577.html><br>
PrivateToken redemption and anti-double-spend state requirements for shared contexts.

<a id="ref-47"></a>

**\[47\] WWAA design record / Lean Core deployment comparison**<br>
Project proposal, 19 November 2026. Database, cryptography and network requirements, CDN status distribution and the proposed one-afternoon prototype target.

<a id="ref-48"></a>

**\[48\] PostgreSQL 17 - High Availability and Replication**<br>
<https://www.postgresql.org/docs/17/high-availability.html><br>
Durability/failover choices must be explicitly configured and tested; local ACID alone is insufficient.

<a id="ref-49"></a>

**\[49\] Bitcoin Developer Guide - operating modes**<br>
<https://developer.bitcoin.org/devguide/operating_modes.html><br>
Full validation and SPV tradeoffs; a header proof is not complete transaction validation.

<a id="page-676"></a>

## Sources / 8

<sub>[PDF page 676](wwaa-master-specification-v5.6.1.pdf#page=699) · section key `refs_8`</sub>

Numbered publications, WWAA design records and evidence limits.

<a id="ref-50"></a>

**\[50\] WWAA design record / WWAP-ROUTE/1.0**<br>
Project proposal, 19 November 2026. NDN-inspired AAS, PCT and EFIB, prefix and semantic overlays, optional legacy bridges and Lean Core integration.

<a id="ref-51"></a>

**\[51\] Named Data Networking - architecture overview**<br>
<https://named-data.net/project/archoverview/><br>
Primary architecture precedent for named data, pending Interests, content stores and component-wise prefix forwarding.

<a id="ref-52"></a>

**\[52\] NDN Packet Format Specification v0.3 - Interest**<br>
<https://docs.named-data.net/NDN-packet-spec/0.3/interest.html><br>
Native TLV Interest fields, nonce, lifetime, hop limit and parameter binding. WWAP-ROUTE is an application adaptation.

<a id="ref-53"></a>

**\[53\] NFD - Adaptive SRTT-based Forwarding strategy**<br>
<https://docs.named-data.net/NFD/current/manpages/nfd-asf-strategy.html><br>
Official ASF description and periodic probing/timeout settings. No standard 5% probing traffic ratio is specified.

<a id="ref-54"></a>

**\[54\] State Vector Sync protocol specification v3**<br>
<https://named-data.github.io/StateVectorSync/Specification.html><br>
Version 3, specification update 17 July 2026. Signed state vectors, periodic synchronization and suppression; not namespace authorization.

<a id="ref-55"></a>

**\[55\] NLSR - name-based link-state routing configuration**<br>
<https://docs.named-data.net/NLSR/current/manpages/nlsr.conf.html><br>
Primary name-prefix routing, neighbor/synchronization settings and trust configuration precedent.

<a id="ref-56"></a>

**\[56\] IPFS - Distributed Hash Tables**<br>
<https://docs.ipfs.tech/concepts/dht/><br>
Kademlia-based peer, provider and exact-key routing. These operations differ from open-ended expertise matching.

<a id="page-677"></a>

## Sources / 9

<sub>[PDF page 677](wwaa-master-specification-v5.6.1.pdf#page=700) · section key `refs_9`</sub>

Numbered publications, WWAA design records and evidence limits.

<a id="ref-57"></a>

**\[57\] IPFS - InterPlanetary Network Indexer (IPNI)**<br>
<https://docs.ipfs.tech/concepts/ipni/><br>
Provider indexing for content-addressed data; an optional discovery accelerator, not content or publisher trust authority.

<a id="ref-58"></a>

**\[58\] Neague et al. - ZeroRAG (2026)**<br>
<https://arxiv.org/abs/2611.07928><br>
Adaptive Semantic Peer Routing for Decentralized Retrieval-Augmented Generation. arXiv:2611.07928v1, 5 November 2026. Primary PDF reviewed; permissioned simulation assumptions and metadata leakage remain material.

<a id="ref-59"></a>

**\[59\] Wang et al. - Semord (2026)**<br>
<https://arxiv.org/abs/2609.25514><br>
Learned Semantic-Preserving Placement and Low-Fanout Routing for Distributed Vector Search. arXiv:2609.25514v1, 22 September 2026. Primary PDF reviewed; testbed and simulated scale results are distinct.

<a id="ref-60"></a>

**\[60\] Zhang et al. - A Framework for Agent Discovery in DAWN**<br>
<https://datatracker.ietf.org/doc/html/draft-zhang-dawn-agent-discovery-framework-09><br>
Individual informational Internet-Draft draft-zhang-dawn-agent-discovery-framework-09, 20 October 2026. This revision supersedes the earlier -05 reference.

<a id="ref-61"></a>

**\[61\] Courtney et al. - Agent Name Service v2**<br>
<https://datatracker.ietf.org/doc/html/draft-narajala-courtney-ansv2-02><br>
draft-narajala-courtney-ansv2-02, 26 October 2026. Domain-anchored agent identity; individual informational Internet-Draft.

<a id="ref-62"></a>

**\[62\] Agent Network Protocol - discovery specification**<br>
<https://github.com/agent-network-protocol/AgentNetworkProtocol/blob/main/08-ANP-Agent-Discovery-Protocol-Specification.md><br>
ANP-08 project specification: public agent descriptions, well-known discovery and passive search registration. Community/project status, not a W3C Recommendation.

<a id="ref-63"></a>

**\[63\] PostgreSQL 17 - ltree**<br>
<https://www.postgresql.org/docs/17/ltree.html><br>
Hierarchical labels, ancestor operators and GiST indexing for a local optional prefix representation.

<a id="page-678"></a>

## Sources / 10

<sub>[PDF page 678](wwaa-master-specification-v5.6.1.pdf#page=701) · section key `refs_10`</sub>

Numbered publications, WWAA design records and evidence limits.

<a id="ref-64"></a>

**\[64\] pgvector - official implementation and documentation**<br>
<https://github.com/pgvector/pgvector><br>
Exact/approximate search, HNSW, vector metrics and filtering behavior. Pin the tested extension version and qualify recall after policy filtering.

<a id="ref-65"></a>

**\[65\] NDN Packet Format Specification v0.3 - Data**<br>
<https://docs.named-data.net/NDN-packet-spec/current/data.html><br>
Origin signature and residence-relative FreshnessPeriod. WWAA absolute status-age and withdrawal rules are separate.

<a id="ref-66"></a>

**\[66\] W3C - AI Agent Protocol Community Group**<br>
<https://www.w3.org/community/agentprotocol/><br>
Primary group mission and status. A Community Group initiative is distinct from a W3C Recommendation.

<a id="ref-67"></a>

**\[67\] WWAA design record / WWAAA/1.0**<br>
Project proposal, 19 November 2026. Local interface and daemon, host ingestion, knowledge organization, recruitment tiers, provenance suspense, creator claims and RFKs.

<a id="ref-68"></a>

**\[68\] RFC 8555 - Automatic Certificate Management Environment (2019)**<br>
<https://www.rfc-editor.org/rfc/rfc8555.html><br>
Exact ACME challenge, account-key binding and domain validation mechanisms; a custom WWAA nonce is a different profile.

<a id="ref-69"></a>

**\[69\] RFC 6376 - DomainKeys Identified Mail Signatures (2011)**<br>
<https://www.rfc-editor.org/rfc/rfc6376.html><br>
DKIM signing-domain responsibility and identity separation. It does not establish a royalty beneficiary.

<a id="ref-70"></a>

**\[70\] ORCID - collecting and sharing authenticated ORCID iDs**<br>
<https://info.orcid.org/documentation/collecting-and-sharing-orcid-ids/><br>
OAuth-based account authentication and collection of an authenticated identifier.

<a id="page-679"></a>

## Sources / 11

<sub>[PDF page 679](wwaa-master-specification-v5.6.1.pdf#page=702) · section key `refs_11`</sub>

Numbered publications, WWAA design records and evidence limits.

<a id="ref-71"></a>

**\[71\] Crossref - REST API**<br>
<https://www.crossref.org/documentation/retrieve-metadata/rest-api/><br>
Scholarly metadata retrieval and work/contributor identification; metadata is not a payment mandate.

<a id="ref-72"></a>

**\[72\] DataCite Metadata Schema 4.6 - Creator**<br>
<https://datacite-metadata-schema.readthedocs.io/en/4.6/properties/creator/><br>
Creator names, identifiers and affiliation schema. An attribution list does not specify economic shares.

<a id="ref-73"></a>

**\[73\] Git - git-tag documentation**<br>
<https://git-scm.com/docs/git-tag><br>
Annotated/signed tags, verification and the documented ability to backdate tags. Historical existence needs independent evidence.

<a id="ref-74"></a>

**\[74\] Linux man-pages - inotify(7)**<br>
<https://man7.org/linux/man-pages/man7/inotify.7.html><br>
Filesystem event monitoring, queue overflow, recursive-watch limitations and required application reconciliation.

<a id="ref-75"></a>

**\[75\] Apple - Using the FSEvents Framework**<br>
<https://developer.apple.com/library/archive/documentation/Darwin/Conceptual/FSEvents_ProgGuide/UsingtheFSEventsFramework/UsingtheFSEventsFramework.html><br>
File System Events Programming Guide: persistent monitoring, event coalescing, dropped-event flags and rescans.

<a id="ref-76"></a>

**\[76\] Manku, Jain and Das Sarma - Detecting Near-Duplicates for Web Crawling (2007)**<br>
<https://research.google.com/pubs/archive/33026.pdf><br>
Primary SimHash near-duplicate research. Similarity is not identity, authorship or authoritative version succession.

<a id="ref-77"></a>

**\[77\] Model Context Protocol - Transports, 2025-11-25 profile**<br>
<https://modelcontextprotocol.io/specification/2025-11-25/basic/transports><br>
Pinned Streamable HTTP transport guidance: Origin validation, local binding and authentication. Implementations must negotiate a supported version.

<a id="page-680"></a>

## Sources / 12

<sub>[PDF page 680](wwaa-master-specification-v5.6.1.pdf#page=703) · section key `refs_12`</sub>

Numbered publications, WWAA design records and evidence limits.

<a id="ref-78"></a>

**\[78\] ORCID - collecting permission via ORCID inbox**<br>
<https://info.orcid.org/documentation/workflows/collecting-permission-via-orcid-inbox-notifications/><br>
Documented permission-request notification workflow; not a general human-expertise solicitation service.

<a id="ref-79"></a>

**\[79\] GitHub - displaying a sponsor button in a repository**<br>
<https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/displaying-a-sponsor-button-in-your-repository><br>
FUNDING.yml configures sponsorship links. It does not itself establish a beneficiary contract or historical ownership.

<a id="ref-80"></a>

**\[80\] Stripe Connect - manual payouts**<br>
<https://docs.stripe.com/connect/manual-payouts><br>
Delayed payouts are not escrow. Maximum holding periods vary by country; the selected payout profile controls the permissible horizon.

<a id="ref-81"></a>

**\[81\] Linux man-pages - openat2(2)**<br>
<https://man7.org/linux/man-pages/man2/openat2.2.html><br>
Resolution constraints for filesystem containment on supported Linux systems; platform-specific implementation option.

<a id="ref-82"></a>

**\[82\] WWAA design record / VOUCH-COMMONS and KNC**<br>
Project proposal, 19 November 2026. Reserve governance, issuance, matching, redemption and monetary precedents.

<a id="ref-83"></a>

**\[83\] WWAA design record / Project NANDA comparison**<br>
Project proposal. Architecture comparison and potential collaborations. The primary sources cited separately govern statements about NANDA.

<a id="ref-84"></a>

**\[84\] WWAA design record / Five-year economic scenarios**<br>
Project proposal. Adoption, commerce, donations, issuance, reserves, cohorts and redemption for 2027–2031. Part IV-B describes the reconstructed inputs and limits of these illustrations.

<a id="page-681"></a>

## Sources / 13

<sub>[PDF page 681](wwaa-master-specification-v5.6.1.pdf#page=704) · section key `refs_13`</sub>

Numbered publications, WWAA design records and evidence limits.

<a id="ref-85"></a>

**\[85\] Project NANDA - current project scope and roadmap**<br>
<https://projectnanda.org/><br>
Current name, discovery foundations, agentic-commerce roadmap and research framing. Reviewed 19 November 2026.

<a id="ref-86"></a>

**\[86\] MIT Media Lab - NANDA research group**<br>
<https://www.media.mit.edu/groups/nanda/overview/><br>
Identity, discovery, privacy, trust, reputation, coordination and commerce research themes. Reviewed 19 November 2026.

<a id="ref-87"></a>

**\[87\] NANDA - Beyond DNS: Unlocking the Internet of AI Agents (2025)**<br>
<https://arxiv.org/pdf/2507.14263><br>
arXiv:2507.14263; registry quilt, AgentFacts and adaptive resolution. A work-in-progress architecture paper; artifact/version limits retained.

<a id="ref-88"></a>

**\[88\] NANDini - dataset and access facts (2026)**<br>
<https://arxiv.org/abs/2606.26211><br>
arXiv:2606.26211. Structured dataset/access descriptors, freshness and authorization context. Does not define SPINE admission or a royalty beneficiary contract.

<a id="ref-89"></a>

**\[89\] Project NANDA - nanda-index-v2**<br>
<https://github.com/projnanda/nanda-index-v2><br>
Current organizational AI-Catalog switchboard, domain identifiers and registry implementation. Pin a reviewed commit before implementation.

<a id="ref-90"></a>

**\[90\] Project NANDA Index v2 - trust contract**<br>
<https://github.com/projnanda/nanda-index-v2/blob/main/server/TRUST_CONTRACT.md><br>
Proposed signed-resolution acceptance criteria and conformance fixtures; reviewed status does not establish deployed signing, expiry and revocation behavior.

<a id="ref-91"></a>

**\[91\] Project NANDA - Nandatown README**<br>
<https://github.com/projnanda/nandatown/blob/main/README.md><br>
Lab mode documents replaceable memory, reputation and balances/escrow; other modes have different boundaries. A testbed is not evidence of an external settlement guarantee.

<a id="page-682"></a>

## Sources / 14

<sub>[PDF page 682](wwaa-master-specification-v5.6.1.pdf#page=705) · section key `refs_14`</sub>

Numbered publications, WWAA design records and evidence limits.

<a id="ref-92"></a>

**\[92\] MIT Media Lab - WebAgentica**<br>
<https://www.media.mit.edu/projects/webagentica/overview/><br>
Portable-agent research separating authoring, hosting and execution; memory, tools and permissions are within its stated scope.

<a id="ref-93"></a>

**\[93\] World Wide Agentic Web - initiative and challenge**<br>
<https://worldwideagenticweb.org/><br>
Published open-agent-web vision and November 2026 challenge. Attributed mission, not an endorsement of WWAA or its proposed manifesto.

<a id="ref-94"></a>

**\[94\] AGNTCY - documentation**<br>
<https://docs.agntcy.org/><br>
Directory, OASF, identity, SLIM, SHADI and observability ecosystem. Integration claims require component/version qualification.

<a id="ref-95"></a>

**\[95\] Linux Foundation - Agent Name Service announcement**<br>
<https://www.linuxfoundation.org/press/linux-foundation-welcomes-agent-name-service-to-bring-verifiable-identity-and-discovery-to-ai-agents><br>
10 November 2026. ANS identity/discovery work and governance context; not evidence of WWAA compatibility.

<a id="ref-96"></a>

**\[96\] x402 Foundation - HTTP protocol specification v2**<br>
<https://github.com/x402-foundation/x402/blob/main/specs/x402-specification-v2.md><br>
PAYMENT-REQUIRED, PAYMENT-SIGNATURE and PAYMENT-RESPONSE signaling. Scheme/network/flow semantics remain separate.

<a id="ref-97"></a>

**\[97\] x402 Foundation - auth-capture scheme**<br>
<https://github.com/x402-foundation/x402/blob/main/specs/schemes/auth-capture/scheme_auth_capture.md><br>
Escrow and authorization flows have different hold/capture/void behavior; map the selected flow to the VOUCH journal and recovery policy.

<a id="ref-98"></a>

**\[98\] x402 Foundation - batch-settlement scheme**<br>
<https://github.com/x402-foundation/x402/blob/main/specs/schemes/batch-settlement/scheme_batch_settlement.md><br>
Commitment and deferred settlement behavior. Pin the exact scheme and network binding before implementation.

<a id="page-683"></a>

## Sources / 15

<sub>[PDF page 683](wwaa-master-specification-v5.6.1.pdf#page=706) · section key `refs_15`</sub>

Numbered publications, WWAA design records and evidence limits.

<a id="ref-99"></a>

**\[99\] Linux Foundation - x402 operational launch**<br>
<https://www.linuxfoundation.org/press/linux-foundation-announces-operational-launch-of-x402-foundation-to-standardize-internet-native-payments-for-ai-agents-and-applications><br>
14 July 2026. Foundation launch and stated ecosystem participation; no WWAA partnership inferred.

<a id="ref-100"></a>

**\[100\] Cloudflare - Monetization Gateway changelog**<br>
<https://developers.cloudflare.com/changelog/product/monetization-gateway/><br>
30 September 2026 closed-beta announcement and x402-based publisher/payment features; availability is qualified.

<a id="ref-101"></a>

**\[101\] Cloudflare - Wallets documentation**<br>
<https://developers.cloudflare.com/wallets/><br>
Reviewed page describes handle reservation and says funding, sending, receiving and holding assets are not yet available. Reviewed 19 November 2026.

<a id="ref-102"></a>

**\[102\] NLWeb - repository and README**<br>
<https://github.com/nlweb-ai/NLWeb><br>
Natural-language website interfaces and MCP integration. Validate the exact supported transport/profile rather than assuming all announced adapters are released.

<a id="ref-103"></a>

**\[103\] Mozilla.ai - introducing Otari**<br>
<https://blog.mozilla.ai/introducing-otari-the-open-source-llm-control-plane/><br>
Open-source LLM gateway/control plane, provider abstraction and deployment context. A self-hosted gateway alone does not ensure all inference stays local.

<a id="ref-104"></a>

**\[104\] US Department of Energy - Genesis Mission Consortium**<br>
<https://www.energy.gov/articles/energy-department-launches-genesis-mission-consortium-accelerate-ai-driven-scientific><br>
9 February 2026. Scientific collaboration context. No deployment agreement is implied.

<a id="ref-105"></a>

**\[105\] Anthropic - Public Benefit Fund**<br>
<https://www.anthropic.com/news/public-benefit-fund><br>
October 2026 announcement: proposed initial equity allocation and purpose. Different from the Long-Term Benefit Trust and from unrestricted reserve cash.

<a id="page-684"></a>

## Sources / 16

<sub>[PDF page 684](wwaa-master-specification-v5.6.1.pdf#page=707) · section key `refs_16`</sub>

Numbered publications, WWAA design records and evidence limits.

<a id="ref-106"></a>

**\[106\] Anthropic PBC - November 2026 prospectus**<br>
<https://www.sec.gov/Archives/edgar/data/2130357/000162828026074944/anthropicpbc-424b4.htm><br>
Public Benefit Fund equity contribution and stated fully diluted basis. Donated equity, liquid cash and nonbinding personal pledges are distinct.

<a id="ref-107"></a>

**\[107\] Anthropic - Economic Futures research agenda**<br>
<https://www.anthropic.com/news/economic-futures-research-fund-agenda><br>
22 July 2026. Announced $200 million external research commitment. Not a WWAA funding commitment or KNC endorsement.

<a id="ref-108"></a>

**\[108\] Delaware Code - Title 12, Chapter 35, Subchapter IV**<br>
<https://www.delcode.delaware.gov/title12/c035/sc04/index.html><br>
Section 3556 noncharitable purpose trusts and enforcer provisions. The governing instrument and selected form determine actual rights.

<a id="ref-109"></a>

**\[109\] Guernsey Financial Services Commission - trust-law discussion**<br>
<https://www.gfsc.gg/sites/default/files/Discussion%20Paper%20-%20Revision%20of%20Laws%2010%20November%202014.pdf><br>
2014 discussion paper, section 12.3, describes purpose trusts and enforcers. Historical structural precedent; not a current tax or licensing opinion.

<a id="ref-110"></a>

**\[110\] Guernsey Financial Services Commission - lending, credit and finance FAQs**<br>
<https://www.gfsc.gg/commission/authorisations/lending-credit-and-finance-applications/faqs><br>
Virtual-asset activity and licensing perimeter. A proposed international vehicle requires activity-specific assessment.

<a id="ref-111"></a>

**\[111\] United States - GENIUS Act, Public Law 119-27**<br>
<https://www.govinfo.gov/content/pkg/PLAW-119publ27/html/PLAW-119publ27.htm><br>
Payment-stablecoin definitions, issuer classes and reserve framework. A floating quote does not create a general exemption from other applicable law.

<a id="ref-112"></a>

**\[112\] OCC Bulletin 2026-50 - payment stablecoins**<br>
<https://www.occ.gov/news-issuances/bulletins/2026/bulletin-2026-50.html><br>
21 October 2026 final-rule announcement with 18 January 2027 effective date. Applicable instrument/activity classification remains a separate question.

<a id="page-685"></a>

## Sources / 17

<sub>[PDF page 685](wwaa-master-specification-v5.6.1.pdf#page=708) · section key `refs_17`</sub>

Numbered publications, WWAA design records and evidence limits.

<a id="ref-113"></a>

**\[113\] FinCEN - convertible virtual currency business models**<br>
<https://www.fincen.gov/resources/statutes-regulations/guidance/application-fincens-regulations-certain-business-models><br>
9 May 2019 guidance on activity-specific money-services obligations; later applicable rules and the actual implementation must also be reviewed.

<a id="ref-114"></a>

**\[114\] Filecoin specification - block reward minting**<br>
<https://spec.filecoin.io/systems/filecoin_token/block_reward_minting/><br>
30/70 time/baseline mixture and continuous exponential six-year half-life. The WWAA annual four-year cap schedule is a different proposed model.

<a id="ref-115"></a>

**\[115\] Lotus - storage-provider economics**<br>
<https://lotus.filecoin.io/storage-providers/get-started/economics/><br>
Documented 25% immediate and 75% linear 180-day release. A precedent for reward timing, not proof of WWAA demand or reserve adequacy.

<a id="ref-116"></a>

**\[116\] Monero - tail emission**<br>
<https://www.getmonero.org/resources/moneropedia/tail-emission.html><br>
Fixed nominal 0.6 XMR or less per block, with block penalties. Distinguish fixed nominal emission from proportional annual inflation.

<a id="ref-117"></a>

**\[117\] CommonsSwarm - augmented bonding curve**<br>
<https://github.com/CommonsSwarm/augmented-bonding-curve><br>
Implementation separates reserve and common-pool beneficiary and defines entry/exit tributes. Curve pricing requires its actual invariant and finite-trade rules.

<a id="ref-118"></a>

**\[118\] Olympus - Range Bound Stability**<br>
<https://docs.olympusdao.finance/main/overview/range-bound><br>
Reviewed documentation describes RBS as disabled/replaced; historical market walls had finite capacity. No unlimited market floor follows.

<a id="ref-119"></a>

**\[119\] Ethereum - EIP-1559**<br>
<https://eips.ethereum.org/EIPS/eip-1559><br>
Base gas fee burn with separate priority fees. Fee burning does not guarantee net deflation or cash redemption.

<a id="page-686"></a>

## Sources / 18

<sub>[PDF page 686](wwaa-master-specification-v5.6.1.pdf#page=709) · section key `refs_18`</sub>

Numbered publications, WWAA design records and evidence limits.

<a id="ref-120"></a>

**\[120\] Akash - AEP-76**<br>
<https://akash.network/roadmap/aep-76/><br>
USD-denominated service credits, AKT vault/burn and release/remint accounting, oracle and circuit-breaker requirements. Price movement can produce net minting.

<a id="ref-121"></a>

**\[121\] Helium - Data Credits**<br>
<https://docs.helium.com/tokens/data-credit/><br>
Nontransferable, USD-priced network service credits created by converting HNT. A service entitlement is not a cash-redeemable reserve claim.

<a id="ref-122"></a>

**\[122\] PayPal - Form S-1 filed 12 June 2002**<br>
<https://www.sec.gov/Archives/edgar/data/1103415/000091205702023923/a2082068zs-1.htm><br>
Funded payment invitations, qualified incentives and 15.4 million accounts at 31 March 2002. Historical mechanism precedent; no WWAA conversion-rate inference.

<a id="ref-123"></a>

**\[123\] Let's Encrypt - 2025 executive-director letter**<br>
<https://letsencrypt.org/2025/12/29/eoy-letter-2025><br>
29 December 2025. 762 million websites, high certificate issuance and region-qualified HTTPS statistics; units are not unique users or new installations.

<a id="ref-124"></a>

**\[124\] Brave - BAT Roadmap 4.0**<br>
<https://brave.com/blog/bat-roadmap-4-0/><br>
9 July 2026. Proposed reward and revenue-linked economic developments. Roadmap statements are not evidence every feature has shipped.

<a id="ref-125"></a>

**\[125\] Akash - 2025 year in review**<br>
<https://akash.network/blog/akash-2025-year-in-review/><br>
9 January 2026. Project-reported deployment, lease and compute-spend quantities. Distinguish these populations when using the adoption precedent.

<a id="ref-126"></a>

**\[126\] TRM Labs - Who's Actually Paying?**<br>
<https://www.trmlabs.com/trm-tech-blog/whos-actually-paying-measuring-ai-agent-payments-onchain><br>
Original onchain payment analysis distinguishing gross settlements from screened commercial activity and uncertain agent attribution. Metric definitions matter.

<a id="page-687"></a>

## Sources / 19

<sub>[PDF page 687](wwaa-master-specification-v5.6.1.pdf#page=710) · section key `refs_19`</sub>

Numbered publications, WWAA design records and evidence limits.

<a id="ref-127"></a>

**\[127\] Cloudflare - AI crawl-to-referral ratio on Radar**<br>
<https://blog.cloudflare.com/ai-search-crawl-refer-ratio-on-radar><br>
Primary measurement methodology distinguishes crawler requests and referred human traffic. This is not a direct estimate of WWAA paid demand.

<a id="ref-128"></a>

**\[128\] WWAA design record / WWAP-COMPUTE and cooperative inference**<br>
Project proposal, 20 November 2026. Four-tier cascade, verification research, compute peering and an illustrative 95/3/2 tariff.

<a id="ref-129"></a>

**\[129\] WWAA design record / Origin evidence and attribution**<br>
Project proposal, 20 November 2026. Multimodal matching, temporal evidence, pedigree, routing and dispute review.

<a id="ref-130"></a>

**\[130\] WWAA design record / SPINE-ORIGIN data and implementation model**<br>
Project proposal. Schema, SQL and Python sketches for fingerprints, salted commitments, normalization, indexing and proposed thresholds. The master documents corrections to these sketches.

<a id="ref-131"></a>

**\[131\] Minions: Cost-efficient Collaboration Between On-device and Cloud Language Models (2025)**<br>
<https://arxiv.org/html/2502.15964v1><br>
Primary paper; MinionS benchmarks, remote-only cost model and explicit exclusion of privacy analysis.

<a id="ref-132"></a>

**\[132\] HazyResearch/minions - author-maintained demonstration repository**<br>
<https://github.com/HazyResearch/minions><br>
Communication protocol implementation and local/runtime integration examples; revision must be pinned for deployment.

<a id="ref-133"></a>

**\[133\] DISCO: Distributed LLM Inference via Communication-Efficient Speculative Decoding (October 2026)**<br>
<https://arxiv.org/abs/2610.35957><br>
arXiv:2610.35957; primary indexed abstract describes the server-side draft replica and compact exchange. Experiments were not reproduced in this review.

<a id="page-688"></a>

## Sources / 20

<sub>[PDF page 688](wwaa-master-specification-v5.6.1.pdf#page=711) · section key `refs_20`</sub>

Numbered publications, WWAA design records and evidence limits.

<a id="ref-134"></a>

**\[134\] Parallax: Efficient Distributed LLM Inference on Heterogeneous Hardware**<br>
<https://gradient.network/parallax.pdf><br>
Author-hosted technical paper; pipeline design and workload-specific Petals comparison, including GPTQ-Int4 models.

<a id="ref-135"></a>

**\[135\] GradientHQ/parallax - distributed model serving repository**<br>
<https://github.com/GradientHQ/parallax><br>
Runtime adapters, model sharding and scheduling implementation; current repository capabilities require version-specific conformance tests.

<a id="ref-136"></a>

**\[136\] TOPLOC: A Locality Sensitive Hashing Scheme for Trustless Verifiable Inference (v2, 2025)**<br>
<https://arxiv.org/html/2501.16007v2><br>
Primary paper; activation encoding and empirical checks, including explicit sampling, FP8 and KV-cache limitations.

<a id="ref-137"></a>

**\[137\] VeriLLM: A Lightweight Framework for Publicly Verifiable Decentralized Inference (v4, January 2026)**<br>
<https://arxiv.org/html/2509.24257v4><br>
Primary protocol paper; segment rerunning, commitment/adjudication assumptions, workload-specific overhead and model/privacy limitations.

<a id="ref-138"></a>

**\[138\] NVIDIA Confidential Computing - Trust and Threat Model (v1.0.0)**<br>
<https://docs.nvidia.com/confidential-computing/virtual-machines/v1.0.0/threat-model><br>
Vendor-defined CPU/GPU/workload and interconnect boundaries, trusted guest software, attestation limitations and availability exclusions.

<a id="ref-139"></a>

**\[139\] NVIDIA Attestation SDK - GPU and switch attestation**<br>
<https://docs.nvidia.com/attestation/attestation-client-tools-sdk/latest/gpu_and_switch_attestation.html><br>
Supported GPU/driver and confidential-VM prerequisites; the page was updated October 6, 2026.

<a id="ref-140"></a>

**\[140\] Fast Inference from Transformers via Speculative Decoding (ICML 2023)**<br>
<https://proceedings.mlr.press/v202/leviathan23a.html><br>
Distribution-preserving speculative sampling is distinct from authenticating the server or proving target-model execution.

<a id="page-689"></a>

## Sources / 21

<sub>[PDF page 689](wwaa-master-specification-v5.6.1.pdf#page=712) · section key `refs_21`</sub>

Numbered publications, WWAA design records and evidence limits.

<a id="ref-141"></a>

**\[141\] 26 U.S.C. 1381 - Organizations to which Subchapter T applies**<br>
<https://uscode.house.gov/us/usc/119-118/t26/s1381/><br>
Official U.S. Code; eligible cooperative organizations and exclusions, including rural electricity/telephone organizations.

<a id="ref-142"></a>

**\[142\] 26 U.S.C. 1388 - Definitions and special rules**<br>
<https://uscode.house.gov/us/usc/119-134/t26/s1388/><br>
Patronage dividend requires qualifying business, a pre-existing obligation and patronage-source net earnings; qualified notices have further conditions.

<a id="ref-143"></a>

**\[143\] 26 U.S.C. 1382 - Taxable income of cooperatives**<br>
<https://uscode.house.gov/us/usc/119-142/t26/s1382/><br>
Qualifying patronage distributions, forms of payment and payment period; special nonpatronage treatment is not a general rule for all co-ops.

<a id="ref-144"></a>

**\[144\] 26 U.S.C. 1385 - Amounts includible in a patron's gross income**<br>
<https://uscode.house.gov/us/usc/119-142/t26/s1385/><br>
Recipient treatment and specified exclusions; cooperative deduction does not imply universal tax-free patron income.

<a id="ref-145"></a>

**\[145\] IRS - Instructions for Form 1120-C (2025)**<br>
<https://www.irs.gov/instructions/i1120c><br>
Schedule G separates patronage/nonpatronage income and expenses; Schedule H describes qualifying distributions.

<a id="ref-146"></a>

**\[146\] IRS Topic 420 - Bartering income**<br>
<https://www.irs.gov/taxtopics/tc420><br>
Noncash exchanges may create taxable income and information-return obligations; exceptions depend on the arrangement.

<a id="ref-147"></a>

**\[147\] Apache License, Version 2.0**<br>
<https://www.apache.org/licenses/LICENSE-2.0><br>
License grants and conditions; a voluntary model-support tariff is separate from underlying license obligations.

<a id="page-690"></a>

## Sources / 22

<sub>[PDF page 690](wwaa-master-specification-v5.6.1.pdf#page=713) · section key `refs_22`</sub>

Numbered publications, WWAA design records and evidence limits.

<a id="ref-148"></a>

**\[148\] Meta - Llama 4 Community License Agreement**<br>
<https://github.com/meta-llama/llama-models/blob/main/models/llama4/LICENSE><br>
Model-specific licensing and use conditions; publicly available weights do not imply uniform rights across models.

<a id="ref-149"></a>

**\[149\] Stanford HAI - Artificial Intelligence Index Report 2025**<br>
<https://hai.stanford.edu/assets/files/hai_ai_index_report_2025.pdf><br>
Research-and-development chapter: benchmark-specific inference price trends; prices use a 3:1 input/output weighting.

<a id="ref-150"></a>

**\[150\] U.S. Copyright Office - Ideas, Methods, or Systems (Circular 31)**<br>
<https://www.copyright.gov/circs/circ31.pdf><br>
Copyright scope distinguishes protected expression from ideas, methods, systems and discoveries.

<a id="ref-151"></a>

**\[151\] ISO 24138:2024 - International Standard Content Code**<br>
<https://www.iso.org/standard/77899.html><br>
Standard syntax/structure and content identification scope. Semantic-Code algorithms are not standardized by this first edition.

<a id="ref-152"></a>

**\[152\] ISCC Foundation - iscc-sct reference implementation**<br>
<https://github.com/iscc/iscc-sct><br>
Experimental Semantic-Code Text, model/option and granular-output documentation; pre-1.0 compatibility limitations. Pin the exact version and adapter.

<a id="ref-153"></a>

**\[153\] PAN at CLEF 2026 - Generative Plagiarism Detection**<br>
<https://pan.webis.de/clef26/pan26-web/generated-plagiarism-detection.html><br>
Source-retrieval task and reported results. Numeral matching is a limited baseline, not proof of unavoidable numerical invariance or authorship.

<a id="ref-154"></a>

**\[154\] GippLab - CitePlag / Citation-based Plagiarism Detection**<br>
<https://gipplab.uni-goettingen.de/projects/hyplag/citeplag/><br>
Primary project description: citation-pattern analysis complements text-based detection and requires citations; similarity remains evidence for review.

<a id="page-691"></a>

## Sources / 23

<sub>[PDF page 691](wwaa-master-specification-v5.6.1.pdf#page=714) · section key `refs_23`</sub>

Numbered publications, WWAA design records and evidence limits.

<a id="ref-155"></a>

**\[155\] UCUM Specification 2.2**<br>
<https://ucum.org/ucum><br>
Unit semantics, special units on non-ratio scales and arbitrary units; not every measurement can be reduced to one scalar and a dimension vector.

<a id="ref-156"></a>

**\[156\] OpenTimestamps - timestamp proof standard**<br>
<https://opentimestamps.org/><br>
Evidence that committed data existed before a verified time; timestamping does not establish authorship, originality or beneficiary rights.

<a id="ref-157"></a>

**\[157\] C2PA 2.4 Implementation Guidance - soft bindings**<br>
<https://spec.c2pa.org/specifications/specifications/2.4/guidance/Guidance.html><br>
Soft bindings support manifest recovery; matching may be erroneous or adversarial and must be checked. They do not replace hard content bindings.

<a id="ref-158"></a>

**\[158\] C2PA - Soft Binding Algorithm List**<br>
<https://github.com/c2pa-org/softbinding-algorithm-list/blob/main/softbinding-algorithm-list.json><br>
Official list includes io.iscc.v0. Registration identifies the algorithm for manifest recovery; it does not certify authorship or standardize experimental SCT behavior.

<a id="ref-159"></a>

**\[159\] PostgreSQL 17 - Bit String Functions and Operators**<br>
<https://www.postgresql.org/docs/17/functions-bitstring.html><br>
Equal-width bitwise XOR and bit_count supply exact Hamming distance. No indexed recall or latency guarantee is implied.

<a id="ref-160"></a>

**\[160\] RFC 8785 - JSON Canonicalization Scheme**<br>
<https://www.rfc-editor.org/rfc/rfc8785.html><br>
I-JSON validation, ECMAScript number serialization and UTF-16 property ordering. Python json.dumps(sort_keys=True) is not a general JCS implementation.

<a id="ref-161"></a>

**\[161\] Trail of Bits - rfc8785.py**<br>
<https://github.com/trailofbits/rfc8785.py><br>
Primary documentation for the example RFC 8785 serializer returning canonical UTF-8 bytes; pin and verify the selected dependency version.

<a id="page-692"></a>

## Sources / 24

<sub>[PDF page 692](wwaa-master-specification-v5.6.1.pdf#page=715) · section key `refs_24`</sub>

Numbered publications, WWAA design records and evidence limits.

<a id="ref-162"></a>

**\[162\] PostgreSQL 17 - Row Security Policies**<br>
<https://www.postgresql.org/docs/17/ddl-rowsecurity.html><br>
RLS default-deny behavior, policy checks, owner exceptions, FORCE ROW LEVEL SECURITY and BYPASSRLS limits.

<a id="ref-163"></a>

**\[163\] PostgreSQL 17 - JSON Types**<br>
<https://www.postgresql.org/docs/17/datatype-json.html><br>
JSONB is a decomposed representation and does not retain original key order or duplicate keys; preserve canonical bytes for cryptographic inputs.

<a id="ref-164"></a>

**\[164\] PostgreSQL 17 - Arrays**<br>
<https://www.postgresql.org/docs/17/arrays.html><br>
Declared array sizes and dimensionality are not enforced; use explicit validation and CHECK constraints for SI dimension vectors.

<a id="ref-165"></a>

**\[165\] SymPy - simplification reference**<br>
<https://docs.sympy.org/latest/modules/simplify/simplify.html><br>
force=True can combine powers without checking assumptions. Structural normalization must retain domains and avoid unproven equivalences.

<a id="ref-166"></a>

**\[166\] WWAA design record / WWAP-COMMERCE and WWAP-LOGISTICS**<br>
Project proposal, 20 November 2026. Buyer intent, physical item evidence, logistics, historical conduct evidence and coordinated-reporting controls. The master qualifies the proposed guarantees.

<a id="ref-167"></a>

**\[167\] WWAA design record / VOUCH-CLEAR and the v5.0 suite**<br>
Project proposal, 20 November 2026. Obligation circulation, residual funding, draft SQL, module boundaries, deployment bundles and execution plan.

<a id="ref-168"></a>

**\[168\] WWAA design record / EIGENVOUCH-CONSENSUS/2.0**<br>
Project proposal, 20 November 2026. Outcome ladder, peer prediction, guild aggregation and house-equity incentives.

<a id="page-693"></a>

## Sources / 25

<sub>[PDF page 693](wwaa-master-specification-v5.6.1.pdf#page=716) · section key `refs_25`</sub>

**Proposed v5.6.1 application** · [37a / CORE-COMPOSITION](00-shared-contracts.md#page-37a)

Numbered publications, WWAA design records and evidence limits.

<a id="ref-169"></a>

**\[169\] RFC 8174 - Ambiguity of Uppercase vs Lowercase in RFC 2119 Key Words**<br>
<https://www.rfc-editor.org/rfc/rfc8174.html><br>
BCP 14 convention for capitalized requirement language; used here for proposed draft requirements, not a claim of RFC status.

<a id="ref-170"></a>

**\[170\] JSON Schema Draft 2020-12 - specifications and vocabularies**<br>
<https://json-schema.org/draft/2020-12><br>
Core/validation vocabularies and distinction between format annotation and assertion; schema validation does not prove application or transaction invariants.

<a id="ref-171"></a>

**\[171\] AJPES / mandatory multilateral set-off explanation**<br>
<https://www.ajpes.si/bonitetne_storitve/vecstranski_pobot/obvezni/splosno><br>
Operator rules distinguish mandatory and voluntary rounds, enrollment, submission and accounting reports. Reviewed 20 November 2026.

<a id="ref-172"></a>

**\[172\] AJPES / multilateral set-off results**<br>
<https://www.ajpes.si/bonitetne_storitve/vecstranski_pobot/porocila><br>
Official 2025 totals distinguish submitted, considered and set-off amounts: EUR 57,853,839 set off, 2.4% of submitted and 14.2% of considered obligations.

<a id="ref-173"></a>

**\[173\] Fleischman, Dini and Littera / Liquidity-Saving through Obligation-Clearing and Mutual Credit (2020)**<br>
<https://www.mdpi.com/1911-8074/13/12/295><br>
Primary research using Sardex data and simulations; includes authors from Be Solutions and Sardex. Does not establish production use of this proposed WWAA protocol.

<a id="ref-174"></a>

**\[174\] Fleischman and Dini / Mathematical Foundations for Balancing the Payment System in the Trade Credit Market (2021)**<br>
<https://www.mdpi.com/1911-8074/14/9/452><br>
Primary minimum-cost-flow formulation, cycle-removal discussion and explicit nonuniqueness of optimal solutions.

<a id="ref-175"></a>

**\[175\] SardexPay / the circuit credit unit**<br>
<https://www.sardexpay.net/knowledge-base-web/la-valuta-del-circuito-il-credito-sardex/><br>
Official operator description: nominal one-euro unit reference, with no conversion of account credits into ordinary currency.

<a id="page-694"></a>

## Sources / 26

<sub>[PDF page 694](wwaa-master-specification-v5.6.1.pdf#page=717) · section key `refs_26`</sub>

Numbered publications, WWAA design records and evidence limits.

<a id="ref-176"></a>

**\[176\] Goldberg and Tarjan / Finding Minimum-Cost Circulations by Successive Approximation (1990)**<br>
<https://pubsonline.informs.org/doi/10.1287/moor.15.3.430><br>
Primary cost-scaling algorithm paper. Its complexity bounds do not verify the proposed 150 ms target for 50,000 nodes and 250,000 edges.

<a id="ref-177"></a>

**\[177\] PostgreSQL 17 / PREPARE TRANSACTION**<br>
<https://www.postgresql.org/docs/17/sql-prepare-transaction.html><br>
Official documentation on transaction-manager use, durability and retained locks; not equivalent to a self-expiring application lease.

<a id="ref-178"></a>

**\[178\] Gray and Lamport / Consensus on Transaction Commit**<br>
<https://www.microsoft.com/en-us/research/publication/consensus-on-transaction-commit/><br>
Primary comparison of two-phase commit and Paxos Commit, including fault and progress assumptions; published in ACM TODS 31(1), 2006.

<a id="ref-179"></a>

**\[179\] RFC 9334 - Remote ATtestation procedureS (RATS) Architecture**<br>
<https://www.rfc-editor.org/rfc/rfc9334.html><br>
Evidence appraisal, relying parties and policy boundaries; attestation does not establish real-world answer truth.

<a id="ref-180"></a>

**\[180\] Blanchard et al. - Machine Learning with Adversaries: Byzantine Tolerant Gradient Descent (NIPS 2017)**<br>
<https://proceedings.neurips.cc/paper_files/paper/2017/hash/f4b9ec30ad9f68f89b29639786cb62ef-Abstract.html><br>
Krum studies Byzantine-resilient distributed SGD under defined assumptions, not natural-language answer consensus.

<a id="ref-181"></a>

**\[181\] El-Mhamdi, Guerraoui and Rouault - The Hidden Vulnerability of Distributed Learning in Byzantium (ICML 2018)**<br>
<https://proceedings.mlr.press/v80/mhamdi18a.html><br>
High-dimensional poisoning and the Bulyan gradient-aggregation construction; retain its training model and assumptions.

<a id="ref-182"></a>

**\[182\] Baruch, Baruch and Goldberg - A Little Is Enough: Circumventing Defenses for Distributed Learning (NeurIPS 2019)**<br>
<https://proceedings.neurips.cc/paper_files/paper/2019/file/ec1c59141046cd1866bbbcdfb6ae31d4-Paper.pdf><br>
Primary experiments with small coordinated parameter attacks and backdoors against evaluated distributed-training defenses.

<a id="page-695"></a>

## Sources / 27

<sub>[PDF page 695](wwaa-master-specification-v5.6.1.pdf#page=718) · section key `refs_27`</sub>

Numbered publications, WWAA design records and evidence limits.

<a id="ref-183"></a>

**\[183\] Hernan and Robins - Causal Inference: What If**<br>
<https://miguelhernan.org/whatifbook><br>
Author-hosted textbook and materials; counterfactuals, confounding, measurement, censoring and longitudinal inference.

<a id="ref-184"></a>

**\[184\] Zhang, Xu, Pennock and Schoenebeck - Stochastically Dominant Peer Prediction**<br>
<https://arxiv.org/html/2506.02259v2><br>
NeurIPS 2025 paper; arXiv v2 dated 20 March 2026. Equilibrium/signal assumptions and binary enforced-agreement result are explicit.

<a id="ref-185"></a>

**\[185\] Luu et al. - Demystifying Incentives in the Consensus Computer (CCS 2015)**<br>
<https://eprint.iacr.org/2015/702><br>
Primary definition and analysis of the verifier's dilemma for costly computation checking.

<a id="ref-186"></a>

**\[186\] Zhao, Chen and Zhou - It Takes Two: A Peer-Prediction Solution for Blockchain Verifier's Dilemma**<br>
<https://arxiv.org/html/2406.01794v5><br>
arXiv:2406.01794v5, 20 August 2025; modeled costly verification, information assumptions and bounded Byzantine/collusion robustness.

<a id="ref-187"></a>

**\[187\] Eigen Foundation - ELIP-002: Slashing, Unique Stake and Operator Sets**<br>
<https://github.com/eigenfoundation/ELIPs/blob/main/ELIPs/ELIP-002.md><br>
Official design precedent for explicitly allocated slashable exposure and operator-set duties; not a WWAA security certification.

<a id="ref-188"></a>

**\[188\] RFC 8785 - JSON Canonicalization Scheme (JCS)**<br>
<https://www.rfc-editor.org/rfc/rfc8785.html><br>
Canonical JSON serialization for the proposed commitment preimage; reference profile still requires interoperable test vectors.

<a id="ref-189"></a>

**\[189\] Beckn / v2 communication protocol**<br>
<https://github.com/beckn/protocol-specifications-v2/blob/main/docs/Communication_Protocol.md><br>
Primary specification: asynchronous request/callback flow; synchronous ACK accepts processing and is distinct from the business response. Pin the applicable implementation version.

<a id="page-696"></a>

## Sources / 28

<sub>[PDF page 696](wwaa-master-specification-v5.6.1.pdf#page=719) · section key `refs_28`</sub>

Numbered publications, WWAA design records and evidence limits.

<a id="ref-190"></a>

**\[190\] ONDC / Network Policy**<br>
<https://resources.ondc.org/ondc-network-policy><br>
Official participation, roles, onboarding and network-governance policies. Protocol openness does not remove network agreements or eligibility requirements.

<a id="ref-191"></a>

**\[191\] Agentic Commerce Protocol / official specification repository**<br>
<https://github.com/agentic-commerce-protocol/agentic-commerce-protocol><br>
OpenAI/Stripe-maintained protocol repository; reviewed stable snapshot 2026-04-17. Version and merchant capability must be checked by each adapter.

<a id="ref-192"></a>

**\[192\] UCP / Checkout, 2026-08-25**<br>
<https://ucp.dev/2026-08-25/specification/shopping/checkout/><br>
Primary versioned checkout capability: structured checkout states, terms and buyer action/continuation requirements. No claim that every named merchant supports UCP.

<a id="ref-193"></a>

**\[193\] UCP / Buyer Consent extension, 2026-08-25**<br>
<https://ucp.dev/2026-08-25/specification/shopping/extensions/buyer-consent/><br>
Data-use and communication preferences, including marketing, analytics and sharing; distinct from financial spending authority.

<a id="ref-194"></a>

**\[194\] RFC 9449 / OAuth 2.0 Demonstrating Proof of Possession**<br>
<https://www.rfc-editor.org/rfc/rfc9449.html><br>
Sender-constrained OAuth tokens. Section 11.7 excludes HTTP body/header integrity; custody requires a separately defined complete-payload signature profile.

<a id="ref-195"></a>

**\[195\] RFC 6376 / DomainKeys Identified Mail**<br>
<https://www.rfc-editor.org/rfc/rfc6376.html><br>
Signing-domain responsibility and selected header/body coverage. The h= and optional l= fields matter; section 8.2 discusses unsigned body additions. Domain responsibility is not a physical-outcome or breach proof.

<a id="ref-196"></a>

**\[196\] ZK Email / DKIM verification architecture**<br>
<https://docs.zk.email/architecture/dkim-verification><br>
Primary implementation documentation for proving DKIM-derived claims. Apply RFC 6376 coverage and domain-role limits; a proof is bounded by its circuit, parser and key validation profile.

<a id="page-697"></a>

## Sources / 29

<sub>[PDF page 697](wwaa-master-specification-v5.6.1.pdf#page=720) · section key `refs_29`</sub>

Numbered publications, WWAA design records and evidence limits.

<a id="ref-197"></a>

**\[197\] ZK Email / frequently asked questions**<br>
<https://docs.zk.email/frequently-asked-questions><br>
Client/server proof-generation distinction: a server producing a proof receives the private inputs. Prover privacy must be assessed separately from selective verifier disclosure.

<a id="ref-198"></a>

**\[198\] TLSNotary / FAQ and protocol assumptions**<br>
<https://tlsnotary.org/docs/faq/><br>
Ordinary TLS is not transferable response authentication. MPC verification, delegated notary trust, selective disclosure, observable metadata and proxy-mode differences require a pinned deployment profile.

<a id="ref-199"></a>

**\[199\] FMCSA / operating authority and who needs it**<br>
<https://www.fmcsa.dot.gov/faq/what-operating-authority-mc-number-and-who-needs-it><br>
Official U.S. guidance on interstate for-hire authority and exceptions. Apply the actual carrier, commodity, jurisdiction and role scope.

<a id="ref-200"></a>

**\[200\] FMCSA / insurance filing requirements**<br>
<https://www.fmcsa.dot.gov/registration/insurance-filing-requirements><br>
Required financial-responsibility filings vary by authority, entity role and cargo; current applicable requirements must be checked at deployment and operation.

<a id="ref-201"></a>

**\[201\] FMCSA / types of operating authority**<br>
<https://www.fmcsa.dot.gov/registration/types-operating-authority><br>
Distinguishes general-property, household-goods, broker and other roles. General-property authority does not universally require a cargo-insurance filing; household-goods requirements differ.

<a id="ref-202"></a>

**\[202\] WWAA design record / WWAP-RIGHTS**<br>
Project proposal, 20 November 2026. Discovery, grants, resale, egress, royalties, sentinel review and illustrative SQL.

<a id="ref-203"></a>

**\[203\] WWAA design record / WWAP-SCARCITY**<br>
Project proposal, 20 November 2026. Finite editions, tariffs, embargoes, issuer covenants and reservation designs.

<a id="page-698"></a>

## Sources / 30

<sub>[PDF page 698](wwaa-master-specification-v5.6.1.pdf#page=721) · section key `refs_30`</sub>

Numbered publications, WWAA design records and evidence limits.

<a id="ref-204"></a>

**\[204\] WWAA design record / FINANCE-EVAL/1.0**<br>
Project proposal, 20 November 2026. Point-in-time forecasts, delayed outcomes and evaluation rules.

<a id="ref-205"></a>

**\[205\] WWAA design record / Open platform manifesto**<br>
Project proposal, 20 November 2026. Economic aims, hospitality, mobility, commerce, cooperatives and migration. DEC-19–34 qualify the proposed mechanisms.

<a id="ref-206"></a>

**\[206\] R. H. Coase — The Nature of the Firm (1937)**<br>
<https://onlinelibrary.wiley.com/doi/10.1111/j.1468-0335.1937.tb00002.x><br>
Economica 4(16),386–405. Transaction costs and organization; the WWAA application is a design inference.

<a id="ref-207"></a>

**\[207\] Airbnb — Airbnb service fees**<br>
<https://www.airbnb.com/help/article/1857><br>
Official transition, rates, scope and exceptions. Reviewed 20 November 2026; inspect actual booking terms.

<a id="ref-208"></a>

**\[208\] Uber — Understanding Uber's fees**<br>
<https://help.uber.com/en/driving-and-delivering/article/what-is-the-uber-service-fee-?nodeId=5704e643-6df8-47ce-bcb2-a3968a445bcc><br>
Variable service fee, insurance/operations, third-party amounts and driver earnings. Reviewed 20 November 2026.

<a id="ref-209"></a>

**\[209\] Amazon — Selling plans and referral fees**<br>
<https://sell.amazon.com/pricing/><br>
Category fees, fulfillment and optional-service components. Reviewed 20 November 2026.

<a id="ref-210"></a>

**\[210\] DoorDash — US merchant pricing**<br>
<https://merchants.doordash.com/en-us/pricing><br>
Basic/Plus/Premier commission, scope, eligibility and direct-ordering differences. Reviewed 20 November 2026.

<a id="page-699"></a>

## Sources / 31

<sub>[PDF page 699](wwaa-master-specification-v5.6.1.pdf#page=722) · section key `refs_31`</sub>

Numbered publications, WWAA design records and evidence limits.

<a id="ref-211"></a>

**\[211\] W3C / ODRL Information Model 2.2**<br>
<https://www.w3.org/TR/odrl-model/><br>
W3C Recommendation, 15 February 2018. Policy permissions, prohibitions, duties, constraints, conflict strategies and explicit profile semantics; unknown profiles stop processing.

<a id="ref-212"></a>

**\[212\] IETF / AI Preferences working-group documents**<br>
<https://datatracker.ietf.org/group/aipref/documents/><br>
Reviewed 20 November 2026: vocabulary-08 and attachment-05 are active Internet-Drafts. Intended standards-track status is not publication as an RFC.

<a id="ref-213"></a>

**\[213\] IETF / draft-ietf-aipref-vocab-08**<br>
<https://datatracker.ietf.org/doc/html/draft-ietf-aipref-vocab-08><br>
September 2026 work in progress; the Note to Readers explicitly disclaims WG consensus. Preference categories and more-specific arrangements are distinct from a complete licensing protocol.

<a id="ref-214"></a>

**\[214\] IETF / draft-ietf-aipref-attach-05**<br>
<https://datatracker.ietf.org/doc/html/draft-ietf-aipref-attach-05><br>
August 2026 work in progress on Content-Usage transport through HTTP and robots. The WWAA aipref_bridge string is a separate proposal.

<a id="ref-215"></a>

**\[215\] RFC 9309 / Robots Exclusion Protocol**<br>
<https://www.rfc-editor.org/rfc/rfc9309.html><br>
Section 1 explicitly distinguishes crawler rules from access authorization. Use separate authentication and authorization controls.

<a id="ref-216"></a>

**\[216\] RFC 9421 / HTTP Message Signatures**<br>
<https://www.rfc-editor.org/rfc/rfc9421.html><br>
Application profiles must specify covered components, keys and algorithms. Sections 1.4 and 7.2.8 require appropriate content-digest coverage and verification; signatures do not supply confidentiality.

<a id="ref-217"></a>

**\[217\] PostgreSQL 17 / aggregate functions**<br>
<https://www.postgresql.org/docs/17/functions-aggregate.html><br>
Aggregate null/no-input semantics make a missing boolean result unsuitable as implicit permission. Completeness and explicit authorization need separate checks.

<a id="page-700"></a>

## Sources / 32

<sub>[PDF page 700](wwaa-master-specification-v5.6.1.pdf#page=723) · section key `refs_32`</sub>

Numbered publications, WWAA design records and evidence limits.

<a id="ref-218"></a>

**\[218\] PostgreSQL 17 / recursive WITH queries**<br>
<https://www.postgresql.org/docs/17/queries-with.html><br>
Recursive traversal and cycle handling require deliberate design. A fixed recursion cut is not proof that every dependency was checked.

<a id="ref-219"></a>

**\[219\] PostgreSQL 17 — SELECT locking clauses**<br>
<https://www.postgresql.org/docs/17/sql-select.html><br>
Official documentation: SKIP LOCKED skips unavailable row locks and gives an inconsistent view; row locking is not a complete reservation transaction.

<a id="ref-220"></a>

**\[220\] PostgreSQL 17 — Transaction isolation**<br>
<https://www.postgresql.org/docs/17/transaction-iso.html><br>
Official serializable semantics and whole-transaction retry requirements; committed outcomes, not observed intermediate rows, establish the guarantee.

<a id="ref-221"></a>

**\[221\] PostgreSQL 17 — Constraints**<br>
<https://www.postgresql.org/docs/17/ddl-constraints.html><br>
Official limitation on cross-row CHECK expressions and use of foreign-key/unique constraints; activation/cardinality needs an additional transaction.

<a id="ref-222"></a>

**\[222\] TreasuryDirect — Additional auction-related FAQs**<br>
<https://www.treasurydirect.gov/help-center/faqs/additional-auction-related-faqs/><br>
Primary operational example of uniform pricing with its own accepted-rate and proration rules; not the proposed WWAP highest-rejected-bid algorithm.

<a id="ref-223"></a>

**\[223\] Ausubel and Cramton — Demand Reduction and Inefficiency in Multi-Unit Auctions (2002 working paper)**<br>
<https://ausubel.com/auction-papers/demand-reduction-2002.pdf><br>
Author-hosted primary research on strategic demand reduction; multiunit uniform auctions have no unconditional efficiency or truthful-bidding guarantee.

<a id="ref-224"></a>

**\[224\] RFC 9162 — Certificate Transparency Version 2.0**<br>
<https://www.rfc-editor.org/rfc/rfc9162.html><br>
Experimental CT protocol distinguishes inclusion and consistency proofs and discusses log auditing; it does not implement this proposed fixed edition map.

<a id="page-701"></a>

## Sources / 33

<sub>[PDF page 701](wwaa-master-specification-v5.6.1.pdf#page=724) · section key `refs_33`</sub>

Numbered publications, WWAA design records and evidence limits.

<a id="ref-225"></a>

**\[225\] RFC 3161 — Internet X.509 Public Key Infrastructure Time-Stamp Protocol**<br>
<https://www.rfc-editor.org/rfc/rfc3161.html><br>
A timestamp supports existence before a time; it does not establish discovery, authorship, forecast accuracy or completeness of a track record.

<a id="ref-226"></a>

**\[226\] Federal Reserve Bank of St. Louis — FRED API Real-Time Periods / ALFRED**<br>
<https://fred.stlouisfed.org/docs/api/fred/realtime_period.html><br>
Historical availability periods and data revisions. Date-level vintages are not proof of an exact intraday release time.

<a id="ref-227"></a>

**\[227\] CRSP — US Stock Databases: identifiers and corporate-action history**<br>
<https://www.crsp.org/research/crsp-us-stock-databases-2025-layout/><br>
Primary product documentation describes permanent identifiers, active/inactive securities and corporate actions; not a guarantee for the proposed pipeline.

<a id="ref-228"></a>

**\[228\] RFC 3161 — Internet X.509 Public Key Infrastructure Time-Stamp Protocol**<br>
<https://www.rfc-editor.org/rfc/rfc3161.html><br>
Timestamp evidence supports existence by a time under TSA assumptions; it does not establish authorship, discovery or complete reporting.

<a id="ref-229"></a>

**\[229\] RFC 9162 — Certificate Transparency Version 2.0**<br>
<https://www.rfc-editor.org/rfc/rfc9162.html><br>
Experimental CT protocol; Merkle inclusion/consistency mechanisms illustrate scoped log checks, not completeness of unsubmitted forecasts.

<a id="ref-230"></a>

**\[230\] Gneiting and Raftery — Strictly Proper Scoring Rules, Prediction, and Estimation**<br>
<https://sites.stat.washington.edu/raftery/Research/PDF/Gneiting2007jasa.pdf><br>
Journal of the American Statistical Association 102(477), 2007, pp. 359–378. Probability scoring and assumptions; no investment-return guarantee.

<a id="ref-231"></a>

**\[231\] Andrew W. Lo — The Statistics of Sharpe Ratios**<br>
<https://www.tandfonline.com/doi/full/10.2469/faj.v58.n4.2453><br>
Financial Analysts Journal 58(4), 2002, pp. 36–52. Estimation uncertainty, serial dependence and time aggregation.

<a id="page-702"></a>

## Sources / 34

<sub>[PDF page 702](wwaa-master-specification-v5.6.1.pdf#page=725) · section key `refs_34`</sub>

Numbered publications, WWAA design records and evidence limits.

<a id="ref-232"></a>

**\[232\] Bailey, Borwein, López de Prado and Zhu — The Probability of Backtest Overfitting**<br>
<https://www.davidhbailey.com/dhbpapers/backtest-prob.pdf><br>
Author manuscript, February 2015; published in Journal of Computational Finance 20(4), 2017. Strategy-selection and backtest-overfitting limits.

<a id="ref-233"></a>

**\[233\] Federal Reserve Bank of St. Louis — FRED Services Terms of Use**<br>
<https://fred.stlouisfed.org/legal/terms/><br>
API availability does not override third-party data copyrights or usage restrictions; rights must be checked for the actual source and output.

<a id="ref-234"></a>

**\[234\] 15 U.S.C. § 80b–2(a)(11) — Investment adviser definition and exclusions**<br>
<https://uscode.house.gov/us/usc/119-120/t15/s80b-2/><br>
Official U.S. Code text through Public Law 119-120, 7 October 2026. Activity and exclusions have conditions; a research-only field is not a legal determination.

<a id="ref-235"></a>

**\[235\] SEC — Guide to Broker-Dealer Registration**<br>
<https://www.sec.gov/divisions/marketreg/bdguide.htm><br>
Official SEC staff guide explains transaction-related activities and fact-dependent registration questions; not a classification of this proposal.

<a id="ref-236"></a>

**\[236\] SEC Release IA-6961 — Rule 205-3 inflation adjustment order**<br>
<https://www.sec.gov/files/rules/ia/2026/ia-6961.pdf><br>
28 April 2026, effective 29 June 2026. Explains the performance-compensation restriction and qualified-client exception; this profile does not assert eligibility.

<a id="ref-237"></a>

**\[237\] SEC Division of Investment Management — Marketing Compliance FAQs**<br>
<https://www.sec.gov/rules-regulations/staff-guidance/division-investment-management-frequently-asked-questions/marketing-compliance-frequently-asked-questions><br>
Updated 15 January 2026. Staff views on gross/net performance and audience fee assumptions; FAQs are not a rule or Commission approval.

<a id="ref-238"></a>

**\[238\] SEC — Investment Adviser Marketing: official compliance guide**<br>
<https://www.sec.gov/resources-small-businesses/small-business-compliance-guides/investment-adviser-marketing><br>
Scope and conditions for performance advertising, including hypothetical and gross/net presentations. A concise primary guide to Rule 206(4)-1.

<a id="page-703"></a>

## Sources / 35

<sub>[PDF page 703](wwaa-master-specification-v5.6.1.pdf#page=726) · section key `refs_35`</sub>

Numbered publications, WWAA design records and evidence limits.

<a id="ref-239"></a>

**\[239\] WWAA design record / Labor, systemic risk and planetary stewardship**<br>
Project proposal, 20 November 2026. Four design principles, state-bound labor, embodied skill, demurrage, concentration, Layer-0 custody, ecology, materials and voluntary migration. DEC-35–58 define implementation limits.

<a id="ref-240"></a>

**\[240\] 24 CFR 92.302 — Housing education and organizational support**<br>
<https://www.ecfr.gov/current/title-24/subtitle-A/part-92/subpart-G/section-92.302><br>
US housing-program conditions for community land trusts, long-term ground leases, structural improvements and formula repurchase. A specific legal precedent, not a universal land-title model. Reviewed 20 November 2026.

<a id="ref-241"></a>

**\[241\] USDA NRCS — Easements**<br>
<https://www.nrcs.usda.gov/programs-initiatives/easements><br>
Official description of voluntary conservation easement programs, technical/financial assistance and local participation. Program-specific eligibility remains applicable.

<a id="ref-242"></a>

**\[242\] United Nations — Declaration on the Rights of Indigenous Peoples**<br>
<https://mandates.un.org/mandate/A/RES/61/295><br>
A/RES/61/295; land/resource rights, consultation/consent-related provisions and redress, including Articles 10, 26–29 and 32. The declaration is not a token conveyancing instrument.

<a id="ref-243"></a>

**\[243\] Elinor Ostrom — Beyond Markets and States: Polycentric Governance of Complex Economic Systems**<br>
<https://www.nobelprize.org/uploads/2018/06/ostrom_lecture.pdf><br>
Nobel Prize lecture, 8 December 2009. Empirical institutional arrangements for common-pool resources. The WWAA migration application is a design inference, not a tested result of that research.

<a id="ref-244"></a>

**\[244\] W3C — PROV-DM: The PROV Data Model**<br>
<https://www.w3.org/TR/prov-dm/><br>
Recommendation, 30 April 2013. Entities, activities, agents and derivations; provenance is evidence for assessment, not automatic payment entitlement.

<a id="ref-245"></a>

**\[245\] W3C / OGC — Semantic Sensor Network Ontology**<br>
<https://www.w3.org/TR/2017/REC-vocab-ssn-20171019/><br>
Pinned W3C Recommendation, 19 October 2017. SOSA/SSN observation, procedure, feature, phenomenon and result-time distinctions; no claim that every later draft is adopted.

<a id="page-704"></a>

## Sources / 36

<sub>[PDF page 704](wwaa-master-specification-v5.6.1.pdf#page=727) · section key `refs_36`</sub>

Numbered publications, WWAA design records and evidence limits.

<a id="ref-246"></a>

**\[246\] NIST — Metrological Traceability: Frequently Asked Questions and NIST Policy**<br>
<https://www.nist.gov/metrology/metrological-traceability><br>
NIST Technical Note 2156 and policy discussion. Traceability does not by itself establish fitness for purpose, adequate uncertainty or absence of mistakes. Reviewed 20 November 2026.

<a id="ref-247"></a>

**\[247\] NIST — TN 1297, Appendix A: Law of Propagation of Uncertainty**<br>
<https://www.nist.gov/pml/nist-technical-note-1297/nist-tn-1297-appendix-law-propagation-uncertainty><br>
Measurement-process model, contributing quantities and covariance. Used to motivate explicit uncertainty/correlation rather than counting signatures.

<a id="ref-248"></a>

**\[248\] IETF — RFC 9334: Remote ATtestation procedureS Architecture**<br>
<https://www.rfc-editor.org/rfc/rfc9334.html><br>
Informational RFC, January 2023. Evidence, appraisal policies/results and relying-party decisions; architecture neutral toward processor architectures.

<a id="ref-249"></a>

**\[249\] Open X-Embodiment Collaboration — Robotic Learning Datasets and RT-X Models**<br>
<https://arxiv.org/abs/2310.08864><br>
arXiv:2310.08864, v9, 14 May 2025. Cross-embodiment data/model research; supports transfer as an evaluated possibility, not per-action attribution or royalty law.

<a id="ref-250"></a>

**\[250\] Agia et al. — CUPID: Curating Data your Robot Loves with Influence Functions**<br>
<https://proceedings.mlr.press/v305/agia25a.html><br>
CoRL 2025, PMLR 305:2907–2932. Estimates demonstration influence on expected return using evaluation rollouts. Its evaluated method is not a universal exact per-movement attribution oracle.

<a id="ref-251"></a>

**\[251\] PostgreSQL 17 — Transaction Isolation**<br>
<https://www.postgresql.org/docs/17/transaction-iso.html><br>
Pinned reference database documentation: isolation, serialization conflicts and retry requirements. These database guarantees do not establish distributed physical atomicity.

<a id="ref-252"></a>

**\[252\] United Nations — SEEA Ecosystem Accounting**<br>
<https://seea.un.org/en/methodology/ecosystem-accounting><br>
Official framework: distinguish extent, condition, physical service flows and monetary accounts. This profile uses the distinctions as a design precedent.

<a id="page-705"></a>

## Sources / 37

<sub>[PDF page 705](wwaa-master-specification-v5.6.1.pdf#page=728) · section key `refs_37`</sub>

Numbered publications, WWAA design records and evidence limits.

<a id="ref-253"></a>

**\[253\] FAO — Voluntary Guidelines on Responsible Governance of Tenure**<br>
<https://www.fao.org/4/i2801e/i2801e.pdf><br>
2012 guidelines. Legitimate tenure and customary/Indigenous/community rights; no claim that WWAA changes existing title.

<a id="ref-254"></a>

**\[254\] ORNL DAAC / NASA — GEDI L4A Aboveground Biomass Density, Version 3**<br>
<https://daac.ornl.gov/GEDI/guides/GEDI_L4A_AGB_Density_V3.html><br>
Primary dataset guide: footprint biomass predictions, standard errors, coverage and quality fields. Reviewed 20 November 2026.

<a id="ref-255"></a>

**\[255\] USGS — eDNA Standards and Validation**<br>
<https://www.usgs.gov/centers/upper-midwest-environmental-sciences-center/science/standards-and-validation-resource><br>
Primary field/assay guidance: contamination controls, repeated sampling and limits on interpreting detected genetic material.

<a id="ref-256"></a>

**\[256\] IPCC AR6 WGII — Terrestrial and Freshwater Ecosystems and Their Services**<br>
<https://www.ipcc.ch/report/ar6/wg2/chapter/chapter-2/><br>
Chapter 2 assessment of ecosystem-specific risks, persistence and irreversibility; does not supply one universal regeneration half-life.

<a id="ref-257"></a>

**\[257\] GS1 — EPCIS 2.0.1 and TransformationEvent**<br>
<https://ref.gs1.org/epcis/TransformationEvent><br>
Primary visibility-event model and input/output semantics. A schema is not a physical provenance or balance proof.

<a id="ref-258"></a>

**\[258\] European Union — Regulation (EU) 2023/1542, Annex XII**<br>
<https://eur-lex.europa.eu/eli/reg/2023/1542/ojn><br>
Official battery framework separates recycling efficiency from material-specific recovery. The example is a proposed copper bond, not a statutory target or compliance assessment.

<a id="ref-259"></a>

**\[259\] USGS — Mineral Commodity Summaries 2026**<br>
<https://pubs.usgs.gov/periodicals/mcs2026/mcs2026.pdf><br>
Appendix on resource/reserve definitions and changing inventory estimates; a reserve is not a fixed global remaining-atom count.

<a id="page-706"></a>

## Sources / 38

<sub>[PDF page 706](wwaa-master-specification-v5.6.1.pdf#page=729) · section key `refs_38`</sub>

Numbered publications, WWAA design records and evidence limits.

<a id="ref-260"></a>

**\[260\] US EPA — Overview of Total Maximum Daily Loads**<br>
<https://www.epa.gov/tmdl/overview-total-maximum-daily-loads-tmdls><br>
Primary explanation of point/nonpoint/background sources, seasonal variation and margin of safety for uncertainty.

<a id="ref-261"></a>

**\[261\] World Economic Forum / Biodiversity Credit Alliance and collaborators — High-Level Principles to Guide the Biodiversity Credit Market**<br>
<https://www.biodiversitycreditalliance.org/wp-content/uploads/2025/05/377455_High_Level_Principles_to_Guide_the_Biodiversity_Credit_Market_En_v7.pdf><br>
March 2025 collaborative issuer guidance on integrity, rights and governance. Used as a proposed-program design precedent, not universal certification.

<a id="ref-262"></a>

**\[262\] John R. Douceur — The Sybil Attack (2002)**<br>
<https://www.microsoft.com/en-us/research/wp-content/uploads/2002/01/IPTPS2002.pdf><br>
Primary research on identity multiplicity and independence assumptions. It does not establish an economic ownership oracle.

<a id="ref-263"></a>

**\[263\] Meiklejohn et al. — A Fistful of Bitcoins (IMC 2013)**<br>
<https://conferences2.sigcomm.org/imc/2013/papers/imc182-meiklejohnA.pdf><br>
Primary empirical research on heuristic address clustering and re-identification under Bitcoin-specific observations.

<a id="ref-264"></a>

**\[264\] Brin and Page — The anatomy of a large-scale hypertextual Web search engine (1998)**<br>
<https://snap.stanford.edu/class/cs224w-readings/Brin98Anatomy.pdf><br>
Primary description of link-based PageRank and web search. Using graph ranking as ownership or responsibility proof would require additional evidence.

<a id="ref-265"></a>

**\[265\] Claude E. Shannon — A Mathematical Theory of Communication (1948)**<br>
<https://web.mit.edu/6.441/spring05/reading/shannon1948.pdf><br>
Primary information-theory paper. Statistical information and semantic/task utility are different concepts.

<a id="ref-266"></a>

**\[266\] Basel Committee — Large exposures, LEX10: Definitions and application**<br>
<https://www.bis.org/committees/bcbs/basel-framework/standard/lex/10/inforce/2023-01-01/published/2020-03-27><br>
Official treatment of connected counterparties and economic interdependence. A banking precedent, not a WWAA legal or calibration rule. Reviewed 20 November 2026.

<a id="page-707"></a>

## Sources / 39

<sub>[PDF page 707](wwaa-master-specification-v5.6.1.pdf#page=730) · section key `refs_39`</sub>

Numbered publications, WWAA design records and evidence limits.

<a id="ref-267"></a>

**\[267\] Basel Committee — Principles for operational resilience (2021)**<br>
<https://www.bis.org/publications/202103-guidelines-principles-operational-resilience><br>
Official principles addressing critical operations, interdependencies, third-party continuity and exit. Applied here only as an architectural precedent.

<a id="ref-268"></a>

**\[268\] PostgreSQL 17 — Numeric types**<br>
<https://www.postgresql.org/docs/17/datatype-numeric.html><br>
Official distinction between exact numeric/integer and inexact floating arithmetic; finite money types and explicit validation remain application requirements.

<a id="ref-269"></a>

**\[269\] PostgreSQL 17 — Transaction isolation**<br>
<https://www.postgresql.org/docs/17/transaction-iso.html><br>
Official serializable isolation and retry semantics; no implication of atomicity across separate authorities.

<a id="ref-270"></a>

**\[270\] WWAA design record / Human Continuity Endowment and care**<br>
Project proposal, 20 November 2026. Automation-linked Commons funding, care dispatch, bootstrap and enduring-support tracks, fraud incentives and eligibility. DEC-59–74 record the design decisions.

<a id="ref-271"></a>

**\[271\] WHO — Integrated care for older people: guidance for person-centred assessment and pathways in primary care, second edition**<br>
<https://www.who.int/publications/i/item/9789240103726><br>
Official ICOPE handbook, 2025. Assessment, personalized planning, implementation and monitoring; a care-design precedent, not evidence that the proposed endowment funds itself.

<a id="ref-272"></a>

**\[272\] 42 CFR 441.301 — Person-centered home and community-based service planning**<br>
<https://www.ecfr.gov/current/title-42/chapter-IV/subchapter-C/part-441/subpart-G/section-441.301><br>
US Medicaid waiver provisions, including recipient direction, accessibility, conflict protections and provider/case-management separation with defined exceptions. Scope-specific precedent; reviewed 20 November 2026.

<a id="ref-273"></a>

**\[273\] CMS — Electronic Visit Verification: Frequently Asked Questions**<br>
<https://www.medicaid.gov/federal-policy-guidance/downloads/faq051618.pdf><br>
May 2018 primary guidance. Visit-data elements, technology choices and alternatives without recipient-owned equipment or required GPS. Electronic records do not establish every care-quality predicate.

<a id="page-708"></a>

## Sources / 40

<sub>[PDF page 708](wwaa-master-specification-v5.6.1.pdf#page=731) · section key `refs_40`</sub>

Numbered publications, WWAA design records and evidence limits.

<a id="ref-274"></a>

**\[274\] W3C — Web Content Accessibility Guidelines 2.2**<br>
<https://www.w3.org/TR/2024/REC-WCAG22-20241212/><br>
Pinned Recommendation, 12 December 2024; includes Accessible Authentication (Minimum). Web conformance alone does not provide every physical-service accommodation.

<a id="ref-275"></a>

**\[275\] HHS — Minimum Necessary Requirement**<br>
<https://www.hhs.gov/hipaa/for-professionals/privacy/guidance/minimum-necessary-requirement/index.html><br>
Official HIPAA guidance for covered entities, including exceptions and role-based policies. Used as a limited privacy-design precedent, not universal legal applicability. Reviewed 20 November 2026.

<a id="ref-276"></a>

**\[276\] HHS-OIG — General Compliance Program Guidance**<br>
<https://oig.hhs.gov/compliance/general-compliance-program-guidance/><br>
November 2023 voluntary, nonbinding guidance on health-care compliance infrastructure, risk, monitoring, auditing and response; no endorsement or certification of WWAA.

<a id="ref-277"></a>

**\[277\] WHO — International Classification of Functioning, Disability and Health (ICF)**<br>
<https://www.who.int/classifications/international-classification-of-functioning-disability-and-health><br>
Official classification overview: functioning and disability in context, including environmental factors. Used as a conceptual distinction, not an automatic eligibility score. Reviewed 20 November 2026.

<a id="ref-278"></a>

**\[278\] WHO — ICOPE: guidance for person-centred assessment and pathways in primary care, second edition**<br>
<https://www.who.int/publications/i/item/9789240103726><br>
22 September 2025 handbook. Locally adapted care pathways, social/support needs and personalized care planning; it does not validate the proposed WWAA benefit-decision algorithm.

<a id="ref-279"></a>

**\[279\] United Nations — CRPD Article 12: Equal recognition before the law**<br>
<https://www.un.org/development/desa/disabilities/convention-on-the-rights-of-persons-with-disabilities/article-12-equal-recognition-before-the-law.html><br>
Equal legal capacity, support and safeguards respecting will/preferences, conflicts and undue influence. Domestic implementation and actual representative authority remain separate.

<a id="ref-280"></a>

**\[280\] United Nations — CRPD Article 19: Living independently and being included in the community**<br>
<https://www.un.org/development/desa/disabilities/convention-on-the-rights-of-persons-with-disabilities/article-19-living-independently-and-being-included-in-the-community.html><br>
Community living, choice of arrangements and access to support services. Used as a design reference for recipient-directed support, not a protocol-issued legal status.

<a id="page-709"></a>

## Sources / 41

<sub>[PDF page 709](wwaa-master-specification-v5.6.1.pdf#page=732) · section key `refs_41`</sub>

Numbered publications, WWAA design records and evidence limits.

<a id="ref-281"></a>

**\[281\] WHO — Guidance on community mental health services: promoting person-centred and rights-based approaches**<br>
<https://www.who.int/publications/i/item/9789240025707><br>
9 June 2021 guidance and technical packages, including community outreach, peer support and supported living. WWAA policy choices remain proposed rather than WHO-certified.

<a id="ref-282"></a>

**\[282\] 42 CFR 441.301 — Person-centered planning and community-service conditions**<br>
<https://www.ecfr.gov/current/title-42/chapter-IV/subchapter-C/part-441/subpart-G/section-441.301><br>
Specific US HCBS waiver rules on participant-directed planning, conflicts, provider choice and plan review. Reviewed 20 November 2026; not a universal WWAA eligibility or review schedule.

<a id="ref-283"></a>

**\[283\] NIST SP 800-63A-4 — Identity Proofing Requirements**<br>
<https://pages.nist.gov/800-63-4/sp800-63a/ial-general/><br>
Official 2025 guidance on documented proofing, exceptions, trusted referees, privacy and redress. Cited as a process precedent; no wholesale adoption of all assurance or biometric requirements.

<a id="ref-284"></a>

**\[284\] Social Security Administration — Summary of the 2026 Trustees Reports**<br>
<https://www.ssa.gov/oact/trsum/><br>
Official 2026 summary: statutory funding sources, separate trust funds, assumption-dependent projections and continued income after projected reserve depletion. Reviewed 20 November 2026.

<a id="ref-285"></a>

**\[285\] Social Security Administration — Fast Facts &amp; Figures About Social Security, 2026**<br>
<https://www.ssa.gov/policy/docs/chartbooks/fast_facts/2026/fast_facts26.html><br>
Official financing description and 2025 receipts/expenditure categories. Pay-as-you-go financing is distinguished from a claim of inevitable automation-driven failure.

<a id="ref-286"></a>

**\[286\] BBB Wise Giving Alliance — Standards for Charity Accountability**<br>
<https://give.org/bbb-standards-for-charity-accountability><br>
Issuer standards for governance, effectiveness, finances and reporting. The 65% program-expense criterion is a normative benchmark, not observed sector-wide overhead.

<a id="ref-287"></a>

**\[287\] Internal Revenue Service — Instructions for Schedule D (Form 990)**<br>
<https://www.irs.gov/instructions/i990sd><br>
Continuous-use instructions, revised December 2024: endowments, donor restrictions, board designations and custodial arrangements. A US reporting precedent, not universal legal advice.

<a id="page-710"></a>

## Sources / 42

<sub>[PDF page 710](wwaa-master-specification-v5.6.1.pdf#page=733) · section key `refs_42`</sub>

Numbered publications, WWAA design records and evidence limits.

<a id="ref-288"></a>

**\[288\] New York Not-for-Profit Corporation Law §553 — Endowment appropriation**<br>
<https://www.nysenate.gov/legislation/laws/NPC/553><br>
Actual jurisdiction-specific prudence and donor-intent requirements, including duration, inflation, economic conditions and investment policy. No statutory spending rate is imported into WWAA.

<a id="ref-289"></a>

**\[289\] Actuarial Standards Board — ASOP No. 56: Modeling**<br>
<https://www.actuarialstandardsboard.org/asops/modeling-3/><br>
Adopted December 2019, effective October 2020. Intended purpose, assumptions, testing, governance and model risk; used as design discipline, not as a certification of this proposal.

<a id="ref-290"></a>

**\[290\] OECD — Is Care Affordable for Older People? (2024)**<br>
<https://www.oecd.org/en/publications/is-care-affordable-for-older-people_450ea778-en/full-report.html><br>
Primary comparative analysis of long-term care needs, service costs, affordability and financial protection. The $1,000 monthly service basket is a WWAA illustration without validation from this source.

<a id="ref-291"></a>

**\[291\] WWAA design record / Enterprise enclaves and border accountability**<br>
Project proposal, 20 November 2026. Internal compensation discretion, protected external dependencies, enterprise responsibility and portable execution evidence. DEC-75–90 distinguish proposed adoption, authority, liability and proof properties from observed results.

<a id="ref-292"></a>

**\[292\] IETF RFC 4271 — A Border Gateway Protocol 4 (BGP-4)**<br>
<https://www.rfc-editor.org/rfc/rfc4271.html><br>
Primary routing precedent for autonomous-system administration, internal/external peers and policy-controlled inter-AS reachability. Used only as an architectural analogy; it does not specify WWAA economic or employment rules.

<a id="ref-293"></a>

**\[293\] IETF RFC 2328 — OSPF Version 2**<br>
<https://www.rfc-editor.org/rfc/rfc2328.html><br>
Primary intra-domain routing precedent. Its routing areas and external-route mechanisms do not implement private compensation policy, sovereign economic law or a WWAA border gateway.

<a id="ref-294"></a>

**\[294\] IETF RFC 9162 — Certificate Transparency Version 2.0**<br>
<https://www.rfc-editor.org/rfc/rfc9162.html><br>
Primary precedent for append-only Merkle logging, monitoring and inconsistent-view limits. Certificate logs do not establish the correctness of every logged assertion; any WWAA evidence-log adaptation needs separate qualification.

<a id="page-711"></a>

## Sources / 43

<sub>[PDF page 711](wwaa-master-specification-v5.6.1.pdf#page=734) · section key `refs_43`</sub>

Numbered publications, WWAA design records and evidence limits.

<a id="ref-295"></a>

**\[295\] ILO Convention No. 95 — Protection of Wages Convention, 1949**<br>
<https://normlex.ilo.org/dyn/nrmlx_en/f?p=NORMLEXPUB%3A12100%3A0%3A%3ANO%3A%3AP12100_INSTRUMENT_ID%3A312240><br>
Primary international labor instrument, particularly Articles 8–11 on deductions, attachment and wage claims. Applicability depends on actual jurisdiction, ratification and implementation; cited as a scoped wage-protection precedent, not a globally executable protocol rule.

<a id="ref-296"></a>

**\[296\] NIST SP 800-207 — Zero Trust Architecture**<br>
<https://csrc.nist.gov/pubs/sp/800/207/final><br>
August 2020 primary architecture. Authentication and authorization are not supplied by network location or enterprise ownership. Used only as a security-boundary precedent, not economic or legal validation of WWAA. Reviewed 20 November 2026.

<a id="ref-297"></a>

**\[297\] W3C — Verifiable Credentials Data Model v2.0 (Recommendation, 15 May 2025)**<br>
<https://www.w3.org/TR/2025/REC-vc-data-model-2.0-20250515/><br>
Issuer-holder-verifier data model, secured claims and verification/privacy boundaries. A proposed WWAA envelope needs an explicit conforming mapping.

<a id="ref-298"></a>

**\[298\] RFC 9901 — Selective Disclosure for JSON Web Tokens (November 2025)**<br>
<https://www.rfc-editor.org/rfc/rfc9901.html><br>
Standards Track mechanism for selective disclosure of issuer-signed JSON claims, with key binding and correlation considerations. It is not a general hidden-arithmetic proof.

<a id="ref-299"></a>

**\[299\] W3C — Data Integrity BBS Cryptosuites v1.0 (Candidate Recommendation Draft, 10 September 2026)**<br>
<https://www.w3.org/TR/2026/CRD-vc-di-bbs-20260910/><br>
Pinned work-in-progress cryptosuite for selective disclosure and unlinkable derived proofs, including holder-binding and metadata/privacy considerations. Not a final W3C Recommendation.

<a id="ref-300"></a>

**\[300\] ZKProof Community Reference v0.3 (July 2022)**<br>
<https://docs.zkproof.org/pages/reference/versions/ZkpComRef-0-3.pdf><br>
Primary community reference on statements, witnesses, soundness, knowledge and zero knowledge. The publication describes itself as an incomplete draft; no WWAA circuit certification is implied.

<a id="ref-301"></a>

**\[301\] RFC 9162 — Certificate Transparency Version 2.0 (December 2021)**<br>
<https://www.rfc-editor.org/rfc/rfc9162.html><br>
Experimental CT specification; narrow precedent for signed Merkle-tree inclusion and consistency evidence. A private work log is not a certificate-transparency deployment.

<a id="page-712"></a>

## Sources / 44

<sub>[PDF page 712](wwaa-master-specification-v5.6.1.pdf#page=735) · section key `refs_44`</sub>

Numbered publications, WWAA design records and evidence limits.

<a id="ref-302"></a>

**\[302\] WWAA design record / ZK-PER and contributor portability**<br>
Project proposal, 20 November 2026. Epoch receipts, contributor-held witnesses, independent exit, throughput, service reliability, dependency position and economic reliance. DEC-91–104 limit what the illustrative claims establish.

<a id="ref-303"></a>

**\[303\] RFC 9180 - Hybrid Public Key Encryption (February 2022)**<br>
<https://www.rfc-editor.org/rfc/rfc9180.html><br>
IRTF Informational RFC. Optional building block for recipient encryption; application encoding, replay/delivery, length privacy and recipient-key compromise remain separate concerns. No mandatory WWAA cipher suite or receipt-delivery guarantee is inferred.

<a id="ref-304"></a>

**\[304\] NIST Dataplot — Exact Binomial Confidence Limits**<br>
<https://www.itl.nist.gov/div898/software/dataplot/refman2/auxillar/exacbino.htm><br>
Primary statistical reference for exact one-sided and two-sided binomial confidence limits, especially when observed failures are few. The zero-failure illustration is derived under independent, representative, fixed-probability Bernoulli assumptions; it cannot be inferred from absence of slashing decisions.

<a id="ref-305"></a>

**\[305\] WWAA design record / STREETS continuous mesh**<br>
Project proposal, 21 November 2026. Seven hardening topics, a shared live mesh, the v5.1 matrix and first-contact trust display. The earlier audit mentioned in this proposal lacks a separate report in the register. DEC-105–120 qualify proposed guarantees and penalties.

<a id="ref-306"></a>

**\[306\] Levien and Aiken - Attack-Resistant Trust Metrics for Public Key Certification (USENIX Security 1998)**<br>
<https://www.usenix.org/legacy/publications/library/proceedings/sec98/full_papers/levien/levien.pdf><br>
Original network-flow trust analysis for a specified public-key certification model. It is a design precedent, not a security proof for fee-derived capacity, economic independence or WWAA.

<a id="ref-307"></a>

**\[307\] W3C - Decentralized Identifiers (DIDs) v1.0, Recommendation, 19 July 2022**<br>
<https://www.w3.org/TR/2022/REC-did-core-20220719/><br>
Primary DID syntax, method-operation, verification-relationship, rotation and recovery reference. It does not standardize the proposed did:wwaa method or establish real-world uniqueness/anonymity.

<a id="ref-308"></a>

**\[308\] Linux Kernel documentation - Seccomp BPF**<br>
<https://docs.kernel.org/userspace-api/seccomp_filter.html><br>
Primary kernel documentation: syscall filtering reduces exposed kernel attack surface but is not a complete sandbox or information-flow policy. Used as a narrow implementation-boundary precedent; reviewed 21 November 2026.

<a id="page-713"></a>

## Sources / 45

<sub>[PDF page 713](wwaa-master-specification-v5.6.1.pdf#page=736) · section key `refs_45`</sub>

Numbered publications, WWAA design records and evidence limits.

<a id="ref-309"></a>

**\[309\] RFC 9396 - OAuth 2.0 Rich Authorization Requests (May 2023)**<br>
<https://www.rfc-editor.org/rfc/rfc9396.html><br>
Standards Track authorization-details vocabulary, including actions, resources and fine-grained transaction scope. It does not supply the proposed WWAA mandate, money reservation or principal-consent implementation.

<a id="ref-310"></a>

**\[310\] XTerm - Control Sequences (Patch 411, 23 August 2026)**<br>
<https://invisible-island.net/xterm/ctlseqs/ctlseqs.html><br>
Primary terminal documentation for control parsing, cursor/window effects and selection/clipboard mechanisms. Exact terminal implementations and configuration require separate tests.

<a id="ref-311"></a>

**\[311\] Unicode Technical Standard #39 - Unicode Security Mechanisms (Revision 34, 27 August 2026)**<br>
<https://www.unicode.org/reports/tr39/tr39-34.html><br>
Pinned stable Unicode 18.0.0 security mechanism specification. Confusable and bidirectional detection does not make distinct identifiers equal; skeletons are not display or normalization replacements.

<a id="ref-312"></a>

**\[312\] Ari Juels and Burton S. Kaliski Jr. - PORs: Proofs of Retrievability for Large Files (CCS 2007)**<br>
<https://www.arijuels.com/wp-content/uploads/2013/09/JK07.pdf><br>
Original PoR paper, author-hosted preprint. Retrieval assurance is defined through a specified prover interface; later refusal and protocol assumptions remain. It does not prove physical replica independence or key recoverability.

<a id="ref-313"></a>

**\[313\] Michael J. Fischer, Nancy A. Lynch and Michael S. Paterson - Impossibility of Distributed Consensus with One Faulty Process (JACM, 1985)**<br>
<https://groups.csail.mit.edu/tds/papers/Lynch/jacm85.pdf><br>
Original asynchronous-consensus impossibility result under its precise deterministic timing/failure model. Used to require explicit liveness assumptions, not to claim that practical recovery or randomized protocols cannot work.

<a id="ref-314"></a>

**\[314\] Seth Gilbert and Nancy Lynch - Brewer's Conjecture and the Feasibility of Consistent, Available, Partition-Tolerant Web Services (2002)**<br>
<https://groups.csail.mit.edu/tds/papers/Gilbert/Brewer6.pdf><br>
Author-hosted formal partition/consistency/availability model. Supports declaring which operations require coordination or preallocated rights; not a theorem that every disconnected financial loss is bounded.

<a id="ref-315"></a>

**\[315\] RFC 9381 - Verifiable Random Functions (August 2023)**<br>
<https://www.rfc-editor.org/rfc/rfc9381.html><br>
IRTF Informational specification for VRF constructions and security properties. A VRF alone is not a complete unbiased, available or Sybil-resistant panel-selection service.

<a id="page-714"></a>

## Sources / 46

<sub>[PDF page 714](wwaa-master-specification-v5.6.1.pdf#page=737) · section key `refs_46`</sub>

Numbered publications, WWAA design records and evidence limits.

<a id="ref-316"></a>

**\[316\] Richard Cleve - Limits on the Security of Coin Flips When Half the Processors Are Faulty (STOC 1986)**<br>
<https://courses.grainger.illinois.edu/cs598dk/fa2019/Files/cleve1986.pdf><br>
Original paper on fault-model-dependent coin-flipping bias limits. A precedent for qualifying selection and selective-abort assumptions; it is not a proof of this dispute system or of bribery-resistant voting.

<a id="ref-317"></a>

**\[317\] WWAA design record / SPINE-ATTEST and finite VouchBond warranties**<br>
Project proposal, 21 November 2026. Community identity, bonded signatures, use fees, private presentations, scoped nullifiers, portable custody and time-limited signer exposure. DEC-121–136 qualify uniqueness, anonymity and enforcement claims.

<a id="ref-318"></a>

**\[318\] RFC 9580 - OpenPGP (July 2024)**<br>
<https://www.rfc-editor.org/rfc/rfc9580.html><br>
Primary Standards Track specification. Sections 5.2.3.21-22 describe trust signatures, delegation levels and scope restrictions; it does not establish a historical causal explanation for PGP adoption or failure. Used to keep the proposed WWAA contribution separate from existing trust mechanisms.

<a id="ref-319"></a>

**\[319\] WWAA design record / v5.2 fork conservation and inter-branch continuity**<br>
Project proposal, 22 November 2026. Sections 1–3 cover replay, principal allocation, ClaimAndSpend, proof-carrying royalty exchange, physical custody and endowment continuity. DEC-137–156 qualify atomicity, uniqueness, solvency and enforcement.

<a id="ref-320"></a>

**\[320\] IBC Interchain Standards — ICS 2 Client Semantics (v1 specification path)**<br>
<https://github.com/lfdt-ibc/ibc/blob/main/spec/core/ics-002-client-semantics/README.md><br>
Primary protocol specification reviewed 22 November 2026. Precedent for trusted consensus state, validity and misbehaviour predicates, finality assumptions and client recovery. The repository contains evolving v1/v2 material; an implementation must pin a version/commit. No WWAA wire compatibility is asserted.

<a id="ref-321"></a>

**\[321\] IBC Interchain Standards — ICS 4 Channel and Packet Semantics (v1 specification path)**<br>
<https://github.com/lfdt-ibc/ibc/blob/main/spec/core/ics-004-channel-and-packet-semantics/README.md><br>
Primary specification reviewed 22 November 2026. Precedent for source commitments, destination receipts, acknowledgements, module scope and proof-qualified timeout under independent ledgers. It does not certify WWAA application rights, funding, cross-rail atomicity or relayer availability.

<a id="ref-322"></a>

**\[322\] IBC Interchain Standards — ICS 20 Fungible Token Transfer**<br>
<https://github.com/lfdt-ibc/ibc/blob/main/spec/app/ics-020-fungible-token-transfer/README.md><br>
Primary application specification reviewed 22 November 2026. Precedent for denomination traces and escrow/burn/mint handling of source tokens and remote representations. Shared token names do not establish equivalent claims; WWAA requires its own supported asset, finality and redemption mapping.

<a id="page-715"></a>

## Sources / 47

<sub>[PDF page 715](wwaa-master-specification-v5.6.1.pdf#page=738) · section key `refs_47`</sub>

Numbered publications, WWAA design records and evidence limits.

<a id="ref-323"></a>

**\[323\] Ben-Sasson, Bentov, Horesh and Riabzev — Scalable, transparent, and post-quantum secure computational integrity (2018)**<br>
<https://eprint.iacr.org/2018/046><br>
Original STARK research, cited for computational-integrity proof relations and assumptions. A precedent for optional protocol-validity proofs, not a completed WWAA circuit, source-finality mechanism, data-availability guarantee or proof of external-world truth.

<a id="ref-324"></a>

**\[324\] H3 — Introduction and hierarchical geospatial indexing (4.x documentation)**<br>
<https://h3geo.org/docs/><br>
Official documentation, reviewed 22 November 2026. H3 is a geospatial index with exact logical but approximate geometric containment across its hierarchy. Used as an indexing precedent; cells do not establish physical exclusivity, authority or land title.

<a id="ref-325"></a>

**\[325\] WWAA design record / v5.3 HIA workflows and post-quantum architecture**<br>
Project proposal, 26 November 2026. HIA, HireTenure and Virideon workflows, NLI and EBR checks, discovery, economics, stateless signatures, STARKs, account recovery and a proposed website integration. DEC-157–182 define scope. The design record establishes no live deployment.

<a id="ref-326"></a>

**\[326\] The Higher Intelligence Agency — historical website review**<br>
<https://thehigherintelligenceagency.com/><br>
On 26 November 2026 the review could not retrieve the root, www or /research pages or corroborate them by exact-domain search. The workflow proposal is the source of the homepage and product descriptions. The review establishes neither route absence nor service availability.

<a id="ref-327"></a>

**\[327\] Chen et al. — Energy-Based Reasoners: Your Recurrent Reasoner Should Be an Energy-Based Model**<br>
<https://arxiv.org/abs/2611.08977><br>
arXiv:2611.08977v1, submitted 6 November 2026; reviewed 26 November. Learned-energy recurrent reasoning on algorithmic benchmarks. Used as a research adaptation candidate, not evidence of universal hard-constraint or business-workflow verification.

<a id="ref-328"></a>

**\[328\] wwillchen/ebr — official Energy-Based Reasoners reference implementation**<br>
<https://github.com/wwillchen/ebr><br>
README reviewed 26 November 2026 describes benchmark training/evaluation and ongoing construction. No commit or executable deployment was qualified in this document audit. Pin and review the actual revision before adoption.

<a id="ref-329"></a>

**\[329\] Zha et al. — AlignScore: Evaluating Factual Consistency with A Unified Alignment Function**<br>
<https://aclanthology.org/2023.acl-long.634/><br>
ACL 2023 primary paper. Empirical text-alignment/factual-consistency evaluation; supports treating learned faithfulness measures as task-dependent evidence, not cryptographic authority or a proof of source truth.

<a id="page-716"></a>

## Sources / 48

<sub>[PDF page 716](wwaa-master-specification-v5.6.1.pdf#page=739) · section key `refs_48`</sub>

Numbered publications, WWAA design records and evidence limits.

<a id="ref-330"></a>

**\[330\] Model Context Protocol — Authorization, 2026-07-28 specification**<br>
<https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization><br>
Pinned primary HTTP authorization profile, reviewed 26 November 2026. Resource-server, client and authorization-server roles, intended resource audience and token handling. WWAA effects still require their own mandates, rights and owner checks.

<a id="ref-331"></a>

**\[331\] Ethereum Foundation — PQAI #0: Preparing Ethereum for a post-quantum, post-AI world**<br>
<https://blog.ethereum.org/en/2026/11/23/pqai-0><br>
Kev Wedderburn, 23 November 2026; inspected 26 November 2026. Research/engineering direction and proposed transition; not proof of an existing ECC break or completed deployment. The cited post explicitly separates AI progress from an immediate break of cryptographic assumptions.

<a id="ref-332"></a>

**\[332\] Ethereum Foundation — PQAI #1: One hash to rule them all — Keccak-256 for Ethereum’s post-quantum, post-AI era**<br>
<https://blog.ethereum.org/2026/11/24/pqai-1><br>
24 November 2026; inspected 26 November 2026. Recommends Keccak-256, Keccak-duplex and SHAKE256 and discusses reduced-round cryptanalysis and proving costs. Those comparisons are attributed rationale, not normalized failure probabilities, full-round breaks or WWAA benchmarks.

<a id="ref-333"></a>

**\[333\] NIST FIPS 203 — Module-Lattice-Based Key-Encapsulation Mechanism Standard**<br>
<https://doi.org/10.6028/NIST.FIPS.203><br>
Final 13 August 2024. Defines ML-KEM and parameter sets; used to distinguish secret establishment from signatures. Authentication, KDF, key confirmation, record protection and the complete session need separate qualification.

<a id="ref-334"></a>

**\[334\] NIST FIPS 204 — Module-Lattice-Based Digital Signature Standard**<br>
<https://doi.org/10.6028/NIST.FIPS.204><br>
Final 13 August 2024; current publication/errata landing page checked 26 November 2026. Table 2 gives ML-DSA-65 public key 1,952/signature 3,309 bytes and ML-DSA-87 public key 2,592/signature 4,627 bytes. Preserve exact standard context, mode and internal functions; no implementation-validation claim.

<a id="ref-335"></a>

**\[335\] NIST FIPS 205 — Stateless Hash-Based Digital Signature Standard**<br>
<https://doi.org/10.6028/NIST.FIPS.205><br>
Final 13 August 2024. SLH-DSA parameter table gives SHAKE-256s public key 64/signature 29,792 bytes. Used for a concrete candidate stateless profile, not a claim that every hash-based implementation or composite is certified.

<a id="ref-336"></a>

**\[336\] NIST FIPS 202 — SHA-3 Standard: Permutation-Based Hash and Extendable-Output Functions**<br>
<https://doi.org/10.6028/NIST.FIPS.202><br>
2015 standard; Appendix A distinguishes output length from security strength. Used for exact SHAKE construction/length identification; a 512-bit XOF output is not 512-bit security.

<a id="page-717"></a>

## Sources / 49

<sub>[PDF page 717](wwaa-master-specification-v5.6.1.pdf#page=740) · section key `refs_49`</sub>

Numbered publications, WWAA design records and evidence limits.

<a id="ref-337"></a>

**\[337\] NIST SP 800-185 — SHA-3 Derived Functions: cSHAKE, KMAC, TupleHash, and ParallelHash**<br>
<https://doi.org/10.6028/NIST.SP.800-185><br>
Primary standardized constructions for keyed/structured Keccak-family use. A reference to the underlying permutation alone does not define a secure channel, KDF or transcript protocol.

<a id="ref-338"></a>

**\[338\] NIST SP 800-208 — Recommendation for Stateful Hash-Based Signature Schemes**<br>
<https://doi.org/10.6028/NIST.SP.800-208><br>
October 2020. Stateful LMS/XMSS qualification and signing-state discipline. Motivates excluding cloneable stateful agent authority; not a claim that all correctly managed stateful signers inevitably fail.

<a id="ref-339"></a>

**\[339\] IETF RFC 10073 — Composite Module-Lattice-Based Digital Signature Algorithm (ML-DSA) for Use in X.509 Public Key Infrastructure**<br>
<https://www.rfc-editor.org/rfc/rfc10073.html><br>
Standards Track / Proposed Standard, published November 2026; verified 26 November 2026 against RFC Editor and Datatracker. Supersedes draft-ietf-lamps-pq-composite-sigs-19. Defines ML-DSA combined with RSASSA-PKCS1-v1_5, RSASSA-PSS, ECDSA, Ed25519 or Ed448 for X.509/PKIX; it does not standardize this document’s SLH-DSA + ML-DSA AND profile.

<a id="ref-340"></a>

**\[340\] EIP-8292 — Post-Quantum Attestation Aggregators**<br>
<https://eips.ethereum.org/EIPS/eip-8292><br>
Draft created 7 June 2026; inspected 26 November 2026. Specifies aggregator role and delegates cryptographic/wire details to leanSpec. Describes large signatures/proofs and proving costs; no universal 250x performance claim is adopted.

<a id="ref-341"></a>

**\[341\] EIP-8141 — Frame Transaction**<br>
<https://eips.ethereum.org/EIPS/eip-8141><br>
Draft created 29 January 2026; inspected 26 November 2026. Account-abstraction/validation and gas-payment precedent. Does not standardize did:wwaa or the WWAA authorization policy tree.

<a id="ref-342"></a>

**\[342\] EIP-8184 — LUCID encrypted mempool**<br>
<https://eips.ethereum.org/EIPS/eip-8184><br>
Draft created 4 March 2026; inspected 26 November 2026. Commit-before-reveal scheduling design without one enshrined encryption scheme; explicitly discusses unresolved construction requirements and a ChaCha20-Poly1305 DEM. Not a universal PQ confidentiality, MEV or finality guarantee.

<a id="ref-343"></a>

**\[343\] Bitcoin BIP-360 — Pay-to-Merkle-Root (P2MR)**<br>
<https://github.com/bitcoin/bips/blob/master/bip-0360.mediawiki><br>
Draft version 0.12.1 inspected 26 November 2026. Distinguishes long-exposure mitigation from short-exposure protection requiring future PQ signatures. A Bitcoin proposal, not a WWAA DID or installed network rule.

<a id="page-718"></a>

## Sources / 50

<sub>[PDF page 718](wwaa-master-specification-v5.6.1.pdf#page=741) · section key `refs_50`</sub>

Numbered publications, WWAA design records and evidence limits.

<a id="ref-344"></a>

**\[344\] Bitcoin BIP-361 — Post Quantum Migration and Legacy Signature Sunset**<br>
<https://github.com/bitcoin/bips/blob/master/bip-0361.mediawiki><br>
Draft informational proposal assigned 11 February 2026; inspected 26 November 2026. Requires a future PQ signature proposal and discusses a proposed sunset/rescue path. No schedule or confiscation rule is imported into WWAA.

<a id="ref-345"></a>

**\[345\] Ben-Sasson, Bentov, Horesh and Riabzev — Fast Reed-Solomon Interactive Oracle Proofs of Proximity**<br>
<https://doi.org/10.4230/LIPIcs.ICALP.2018.14><br>
ICALP 2018 primary FRI research. A proximity-testing component; use requires a specified complete argument, parameters, transcript and verifier.

<a id="ref-346"></a>

**\[346\] Arnon, Chiesa, Fenzi and Yogev — WHIR: Reed–Solomon Proximity Testing with Super-Fast Verification**<br>
<https://eprint.iacr.org/2024/1586><br>
2024 primary research/revised preprint. Hash-based commitment and IOPP precedent. Published example timings belong to the evaluated parameters; not transferred to WWAA or treated as a universal PQ security claim.

<a id="ref-347"></a>

**\[347\] Don, Fehr, Majenz and Schaffner — Security of the Fiat-Shamir Transformation in the Quantum Random-Oracle Model**<br>
<https://arxiv.org/abs/1902.07556><br>
CRYPTO 2019 primary research. Conditional quantum reductions for specified interactive protocols; cited to require an applicable argument and parameter analysis rather than infer PQ security from hash use alone.

<a id="ref-348"></a>

**\[348\] Dantzig and Fulkerson — On the Max Flow Min Cut Theorem of Networks (1955)**<br>
<https://www.rand.org/pubs/papers/P826.html><br>
Primary RAND publication record P-826, reviewed 26 November 2026. The graph-theoretic capacity-cut precedent does not validate WWAA evidence admission, Sybil resistance or collateral allocation.

<a id="ref-349"></a>

**\[349\] Lean Language Reference — Validating a Lean Proof**<br>
<https://lean-lang.org/doc/reference/latest/ValidatingProofs/><br>
Official guidance reviewed 26 November 2026 on intended theorem statements, axiom dependencies, proof replay and checking unreviewed submissions. Pin the toolchain and supported checker workflow for an actual implementation.

<a id="ref-350"></a>

**\[350\] WWAA design record / v5.4 cryptographic resilience**<br>
Project proposal, 30 November 2026. Research implications, ephemeral signing, alternative key establishment, border-suite migration and device enrollment. DEC-183–196 qualify the proposal. The project summary is editorial. Separate citations identify external publications.

<a id="page-719"></a>

## Sources / 51

<sub>[PDF page 719](wwaa-master-specification-v5.6.1.pdf#page=742) · section key `refs_51`</sub>

Numbered publications, WWAA design records and evidence limits.

<a id="ref-351"></a>

**\[351\] Anthropic — Four papers on lattices: Lean 4 formalization and release documentation**<br>
<https://raw.githubusercontent.com/anthropics/formal-math/main/lattices/README.md><br>
The 30 November 2026 review identified four papers, a sample theorem and formalization limits in the release documentation. The review did not obtain the full papers or departures material or rerun the Lean build.

<a id="ref-352"></a>

**\[352\] Cryptography Incident Review Group — Initial Assessment of Anthropic’s Findings on Lattice Cryptography**<br>
<https://cirg.org/statements/1/><br>
30 November 2026 primary expert-group statement. Assesses present cost as far beyond practical attacks, distinguishes fixed-degree standardized parameters from degree asymptotics, and recommends continued PQ migration, supported strength, diversity and agility. It does not establish a future compromise date.

<a id="ref-353"></a>

**\[353\] Anthropic formal-math — repository checking and project-status documentation**<br>
<https://github.com/anthropics/formal-math><br>
The 30 November 2026 repository documentation describes pinned projects and Comparator, Lean and nanoda checks. It lists lattices as manual-only CI and excludes it from Palomar submissions. The review did not independently execute the checks.

<a id="ref-354"></a>

**\[354\] Bai et al. — CRYSTALS-Dilithium algorithm specifications and supporting documentation, v3.1**<br>
<https://pq-crystals.org/dilithium/data/dilithium-specification-round3-20210208.pdf><br>
8 February 2021 primary design analysis, especially Section 6. Distinguishes MLWE key recovery and SIS-family signature assumptions. Historical Dilithium analysis supplies context; FIPS 204 remains the actual ML-DSA specification and exact modern attack mapping needs separate review.

<a id="ref-355"></a>

**\[355\] Grover — A fast quantum mechanical algorithm for database search**<br>
<https://arxiv.org/abs/quant-ph/9605043><br>
1996 primary quantum-search result. Used to distinguish ideal unstructured search query scaling from construction-specific security and physical execution cost; not a measured attack on the proposed WWAA hashes.

<a id="ref-356"></a>

**\[356\] Brassard, Høyer and Tapp — Quantum Algorithm for the Collision Problem**<br>
<https://arxiv.org/abs/quant-ph/9705002><br>
1997 preprint / LATIN 1998 primary collision result and space-time tradeoff. Demonstrates why quantum collision budgets cannot simply reuse Grover preimage exponents; assumptions and resource costs remain explicit.

<a id="ref-357"></a>

**\[357\] IETF RFC 10033 - Hash-Based Signatures: State and Backup Management**<br>
<https://www.rfc-editor.org/rfc/rfc10033.html><br>
Informational RFC, September 2026; inspected 30 November 2026. Discusses one-time state, VM/process cloning, backup, reservation and controlled signing. It does not certify WWAA's proposed optional service.

<a id="page-720"></a>

## Sources / 52

<sub>[PDF page 720](wwaa-master-specification-v5.6.1.pdf#page=743) · section key `refs_52`</sub>

Numbered publications, WWAA design records and evidence limits.

<a id="ref-358"></a>

**\[358\] IRTF RFC 9858 - Additional Parameter Sets for HSS/LMS Hash-Based Signatures**<br>
<https://www.rfc-editor.org/rfc/rfc9858.html><br>
Informational RFC, October 2025; inspected 30 November 2026. Specifies exact SHAKE256/192 and SHAKE256/256 HSS/LMS parameter identifiers. Does not turn arbitrary Keccak implementations or WOTS+ batches into a standard protocol.

<a id="ref-359"></a>

**\[359\] NIST - Nine Candidates Advance to the Third Round of the Additional Digital Signatures Process**<br>
<https://csrc.nist.gov/news/2026/nist-advances-9-candidates-to-the-3rd-round-of-pqc><br>
14 May 2026 announcement, inspected 30 November 2026. The nine-candidate list includes MAYO and excludes CROSS. Advancement means further evaluation, not a final signature standard.

<a id="ref-360"></a>

**\[360\] MAYO project - Current specification and research resources**<br>
<https://pqmayo.org/resources/><br>
Primary submitter page inspected 30 November 2026; lists round-three specification updated 31 August 2026 and oil-and-vinegar research. Used only for research-family and revision status, not a production acceptance decision.

<a id="ref-361"></a>

**\[361\] CROSS - Algorithm Specifications and Supporting Documentation, version 2**<br>
<https://www.cross-crypto.com/CROSS_Specification_v2.0.pdf><br>
31 January 2025 primary submission, inspected 30 November 2026. Restricted-decoding/Fiat-Shamir signature design; this document does not adopt its parameter sets or infer standardization from the submission.

<a id="ref-362"></a>

**\[362\] AMD - SEV Secure Nested Paging Firmware ABI Specification, revision 1.58**<br>
<https://www.amd.com/content/dam/amd/en/documents/developer/56860.pdf><br>
May 2025, exact retrieved revision inspected 30 November 2026. Defines ECDSA P-384/SHA-384 signing in its report format. This observation is revision-scoped; the newer ABI1.59 link was not retrievable in this review.

<a id="ref-363"></a>

**\[363\] AMD - Secure Encrypted Virtualization: generation-specific capabilities and specifications**<br>
<https://www.amd.com/en/developer/sev.html><br>
Inspected 30 November 2026. Lists LMS-only PQ support for EPYC9006 and links ABI1.59 (August2026). A capability listing does not establish the actual attestation chain of a deployed processor, TPM, TDX platform or HSM.

<a id="ref-364"></a>

**\[364\] IETF RFC 10024 - Post-Quantum Traditional Hybrid Key Agreement Mechanisms for TLS 1.3**<br>
<https://www.rfc-editor.org/rfc/rfc10024.html><br>
Proposed Standard, August 2026; checked 30 November 2026. Defines X25519MLKEM768 and two NIST-curve/ML-KEM groups. Security depends on the full TLS transcript and key schedule; the document explicitly does not transfer that analysis to arbitrary protocols.

<a id="page-721"></a>

## Sources / 53

<sub>[PDF page 721](wwaa-master-specification-v5.6.1.pdf#page=744) · section key `refs_53`</sub>

Numbered publications, WWAA design records and evidence limits.

<a id="ref-365"></a>

**\[365\] Longa, Bos, Ehlen and Stebila - FrodoKEM: key encapsulation from learning with errors, revision 03**<br>
<https://datatracker.ietf.org/doc/html/draft-longa-cfrg-frodokem-03><br>
Individual Internet-Draft, 22 June 2026, checked 30 November 2026. Exact algorithms, SHAKE128 matrix expansion, parameter sets and standard/ephemeral sizes. The current salted standard ciphertext differs from older and eFrodo encodings; not a WWAA integration approval.

<a id="ref-366"></a>

**\[366\] Longa, Bos, Ehlen and Stebila - Security Considerations for FrodoKEM, revision 00**<br>
<https://datatracker.ietf.org/doc/html/draft-irtf-cfrg-frodokem-security-considerations-00><br>
IRTF Internet-Draft, 18 November 2026, checked 30 November 2026. Standard versus limited-reuse eFrodo, exact decoding, protocol composition, side channels and key compromise. Requires fewer than 2^8 ciphertexts per eFrodo public key; reusable-key safety is distinct from forward secrecy.

<a id="ref-367"></a>

**\[367\] ISO/IEC 18033-2:2006/Amd 2:2026 - Asymmetric ciphers, Amendment 2**<br>
<https://www.iso.org/standard/86890.html><br>
ISO catalog marks the standard published June 2026. The Frodo specification/security guidance and Classic McEliece team identify their included parameter sets; this bibliographic status does not establish software validation or a qualified WWAA channel.

<a id="ref-368"></a>

**\[368\] Classic McEliece team - ISO standardization and included parameter sets**<br>
<https://classic.mceliece.org/iso.html><br>
Official team page, version 15 June 2026, retrieved through primary-page search 30 November 2026 after direct fetch errors. Reports June 2026 ISO standardization and included mceliece4/6/8 parameter families. No claim of immunity or NIST FIPS status is imported.

<a id="ref-369"></a>

**\[369\] Classic McEliece team - implementation sizes and variant definitions**<br>
<https://classic.mceliece.org/impl.html><br>
Official team implementation page, primary-page search retrieved 30 November 2026 after direct fetch errors. mceliece6688128: public key 1,044,992 bytes, private key 13,932, ciphertext 208, session key 32; f variants preserve sizes and pc adds 32 ciphertext bytes. Amortization in this master is a stated arithmetic scenario.

<a id="ref-370"></a>

**\[370\] WWAA design record / v5.5 private share decay and protected carry**<br>
Project proposal, 13 December 2026. Private share-index decay, principal protection, carry buffers, seller restitution liens, limited Commons exemptions and fee offsets. DEC-197–214 record the accounting decisions.

<a id="ref-371"></a>

**\[371\] ERC-4626 — Tokenized Vaults**<br>
<https://eips.ethereum.org/EIPS/eip-4626><br>
Final ERC; created 22 December 2021, checked 13 December 2026. Primary precedent for distinguishing assets from shares and specifying conversion rounding directions. WWAA does not adopt its EVM/token dependencies or claim that this vault standard proves the proposed decay system.

<a id="page-722"></a>

## Sources / 54

<sub>[PDF page 722](wwaa-master-specification-v5.6.1.pdf#page=745) · section key `refs_54`</sub>

Numbered publications, WWAA design records and evidence limits.

<a id="ref-372"></a>

**\[372\] WWAA v5.5 — decay, carry and conservation vectors**<br>
The v5.5 reference model covers deterministic integer arithmetic, worked outputs and scoped property checks. The results do not qualify a live ledger, external rail or actuarial model and do not constitute a formal proof.

<a id="ref-373"></a>

**\[373\] WWAA v5.5 — share-index derivation and arithmetic checks**<br>
13 December 2026. The analysis compares the v5.5 design with the v5.4 contracts. It covers continuous and effective rates, integer rounding, fractional backing and protected refund references. The v5.5 model reported 15 passing arithmetic checks. Production ledger behavior, formal correctness and economic equilibrium remain unverified.

[← Reading reference and glossaries](glossary.md) · [Contents](README.md) · [Chapter 40 — Commerce closure and replacement →](40-commerce-closure-and-replacement.md)
