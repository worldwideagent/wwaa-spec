# Chapter 28 — WWAAA edge application

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Chapter 27 — Planetary stewardship and resources](27-planetary-stewardship-and-resources.md) · [Contents](README.md) · [Chapter 29 — Voluntary adoption and transition →](29-voluntary-adoption-and-transition.md)

<a id="page-341"></a>

## WWAAA / the deployable edge application

<sub>[PDF page 341](wwaa-master-specification-v5.6.1.pdf#page=357) · section key `edge_product`</sub>

World Wide Agent Architecture Agent is the proposed host daemon and user interface for the WWAA contracts.

WWAAA/1.0 turns the architecture into an application on a workstation, lab server or VM: controlled host ingestion, draft knowledge organization, local question answering, mesh access, a ledger view and demand matching. It implements the existing memory, routing, exchange and clearing boundaries; it does not create another independent authority plane. \[[67](references.md#ref-67)\]

| Application responsibility | Reference behavior |
| --- | --- |
| Discover local material | Read only explicitly approved roots through a constrained ingest service. Track source versions and extraction history. |
| Organize knowledge | Append Episodes; propose Notes, State and Procedure candidates. Keep promotion and publication separately authorized. |
| Recruit evidence | Prefer eligible local knowledge, then permit mesh/web/human sources under disclosure, freshness and budget policy. |
| Explain provenance and spending | Show which claim used which evidence, what was purchased, what is reserved and what remains unresolved. |
| Coordinate funded rewards | Allocate existing funds to known beneficiaries or provenance suspense; maintain claim, dispute and payout records. |
| Expose local integration | Authenticated loopback UI and a scoped MCP endpoint; remote service exposure is a distinct deployment profile. |

The packaging target is one installable daemon/CLI plus its local UI. A PostgreSQL profile still requires a database, and model inference, document extraction and OS secret storage are runtime dependencies. An embedded SQLite profile minimizes services. Optional pgvector supports local search; it is not required to boot the application.

Treat the adoption mechanism as a hypothesis: useful local work can create demand for network expertise, and funded balances or RFKs can give creators a reason to participate. A creator may claim through any compatible verified client; installing WWAAA or publishing a corpus is not a condition for releasing an otherwise valid claim.

> **NAMING**
>
> WWAA names the architecture; WWAAA names the edge application. SPINE is its governed memory, WWAP-ROUTE its discovery layer, WWAP its consultation contract, and VOUCH its accounting/settlement contract.

<a id="page-342"></a>

## Host discovery and controlled ingestion

<sub>[PDF page 342](wwaa-master-specification-v5.6.1.pdf#page=358) · section key `edge_ingest`</sub>

**Proposed v5.6.1 application** · [102a / Withdrawal races with promotion](02-memory-and-provenance.md#page-102a) · [105a / Repair a derivative without erasing history](02-memory-and-provenance.md#page-105a)

Filesystem events identify work to inspect; they do not authorize access, establish source truth or guarantee complete capture.

<a id="figure-22"></a>

**[View figure in the PDF](wwaa-master-specification-v5.6.1.pdf#page=358)** · Figure 22. Capture and organization are automated within approved scope. Promotion and publication have separate policy checkpoints.

Start with a root allowlist and least-privilege OS identity. Evaluate path exclusions before opening; enforce containment again at open time, including symlink, mount and path-replacement behavior. Secret and PII content scanning necessarily happens after a bounded safe read, before durable parsed content, embeddings or outbound use. A denylist and regex scan cannot prove that every secret was detected. \[[74](references.md#ref-74), [75](references.md#ref-75)\]

Extract untrusted PDF, Office, email, code and archive formats in constrained workers with type, size, recursion, memory and time limits. Disable active content and external resource retrieval. Stable-snapshot reads and parser/version records distinguish a completed extraction from a partial write or a changed file.

Watcher queues are advisory. Linux inotify can overflow and is not recursive by itself; Apple exposes rescan requirements for coalesced or dropped events. Keep a durable inventory/cursor and schedule reconciliation after overflow, restart and periodic audit. Deletion or lost access updates source availability and triggers dependent revalidation. \[[74](references.md#ref-74), [75](references.md#ref-75)\]

On supported Linux systems, openat2 resolution constraints are one implementation option; other platforms need their own containment strategy. Parser output remains untrusted evidence, even when the original file belongs to the user. \[[81](references.md#ref-81)\]

SPINE-ORIGIN extraction uses the captured bytes, runs outside a long database transaction and attaches a fenced immutable sidecar/outbox event. Failure leaves explicit pending/failed evidence; it cannot block all capture or silently certify no overlap. See Appendix L.

<a id="page-343"></a>

## Self-organization without authority drift

<sub>[PDF page 343](wwaa-master-specification-v5.6.1.pdf#page=359) · section key `edge_organization`</sub>

Automation creates useful candidates while the five memory classes retain their existing admission rules.

| SPINE class | WWAAA input and write rule |
| --- | --- |
| Episodes | Capture events, extracted content references, tool observations and imported messages enter as immutable attributed records. Preserve source location, content digest, extractor and compartment. |
| Notes | Cluster or summarize approved inputs into auto/\* draft branches. Record input revisions, model/prompt profile and evaluation. A draft is not a main-branch merge. |
| State | Parse configuration, inventories and parameters into typed candidates. Apply schema, authority, conflict and expected-head checks before a human or authorized deterministic rule promotes them. |
| Procedures | Propose recipes from opted-in tool traces. Remove secrets from arguments/output and retain trace provenance; require declared tests and canary policy before operational use. |
| Invariants | A trusted administrator activates a validated configuration/policy revision. Discovered documents and model output cannot rewrite the governing configuration or weaken its enforcement. |

A pinned content-digest profile commits to exact represented bytes. The older SHA-256 example remains legacy; v5.3 PQ uses its qualified suite. Near-duplicate fingerprints such as SimHash are heuristics for finding similar content, not proof of identity, authorship or succession. Record NEAR_DUPLICATE candidates; create SUPERSEDES only from a stable source/version relationship or explicit adjudication. Moving a file changes its location history without necessarily changing its content revision. \[[76](references.md#ref-76)\]

| Time field | Meaning preserved |
| --- | --- |
| Captured / ingested at | When this daemon actually obtained the bytes or observation. |
| Filesystem mtime | Mutable source metadata; not proof of when the underlying event happened. |
| Observation / valid time | The source's asserted observation and applicability times, with extraction provenance. Keep unknown values unknown. |
| Record time | When the authority committed the Episode or derived revision. |

An ingestion Episode may itself assert that the daemon observed certain bytes at capture time. That statement does not assign the same observation time to every claim inside the document. Clustering also does not justify merging contradictory claims or erasing earlier versions.

> Crypto scope: legacy remains legacy; Chapters 36/38 govern selected assurance and migration.

<a id="page-344"></a>

## Compartments and explicit egress

<sub>[PDF page 344](wwaa-master-specification-v5.6.1.pdf#page=360) · section key `edge_publication`</sub>

**Proposed v5.6.1 application** · [391a / Keep authority current across a handoff](32-continuous-mesh-and-streets.md#page-391a)

Control file access, inference, discovery metadata and published answers as separate permissions.

| Compartment | Local behavior | External behavior |
| --- | --- | --- |
| Private | Local capture, search and draft reasoning under owner policy. | No synopsis or answer publication by default; external query text also requires a separate disclosure decision. |
| Mesh | Local source material stays within its configured boundary. | Only approved peer audiences receive approved synopses or consultation results; membership authentication alone does not grant every capability. |
| Public-advisory | Publish a bounded knowledge service while retaining private source storage. | Export only approved topic descriptions, synopses and answer content. Public metadata and answers are disclosures even when raw files are sealed. |

A local-only inference profile prohibits all remote model, embedding, OCR, reranking and classification calls, including fallbacks. Enforce it through adapters and process/network policy; fail closed if a local dependency is unavailable. Logs, telemetry, crash reports and backups have separate egress controls. A redacted web search or mesh consultation needs its own destination, payload and cost permission.

Generate topic synopses as drafts from export-approved metadata. Preview the exact outgoing topic names, vectors, sizes and audience before first publication. Later automatic refresh may operate only within a previously approved bounded rule. Public vectors, rare topics and update patterns can disclose information; the ZeroRAG/Semord discussion does not establish zero leakage. \[[58](references.md#ref-58), [59](references.md#ref-59)\]

Summaries, embeddings, answers and synopses retain required dependency rights. Local declassification cannot enlarge an upstream grant. Recheck active policy and exact outgoing bytes at dispatch, including queued work. Stopping service and withdrawing metadata cannot erase delivered plaintext or silently cancel surviving output rights.

> **PROTECTED POLICY ROOT**
>
> Treat wwaaa.toml as administrator-controlled input. Validate it, produce a policy diff, activate a new revision and apply the corresponding capability/egress changes atomically where possible. A filename, folder annotation or imported document cannot confer administrator authority.

Publishing a root, simprint, model capability or derived compute payload is a separate release decision. A public-advisory folder does not automatically authorize every extracted feature or all future remote processors.

<a id="page-345"></a>

## Four workspaces, one accountable workflow

<sub>[PDF page 345](wwaa-master-specification-v5.6.1.pdf#page=361) · section key `edge_ui`</sub>

The user interface makes evidence, approvals and financial exposure inspectable at the point of use.

| Workspace | What the user sees | What an action means |
| --- | --- | --- |
| Ask &amp; Recruit | Claim-level source map, confidence/limits, freshness, permitted use and spend waterfall: estimated, held, booked, suspense and paid. | Ask within a named budget; review a precise Notes merge or State candidate. Approval invokes the existing privileged transaction. |
| Knowledge Map | Configured roots, source revisions, auto/\* branches, clusters, conflicts, exclusions and quarantined items. | Change a root or compartment through a policy diff. Similarity navigation does not merge objects or publish material. |
| Balances &amp; Claims | Per-asset balances, backing/custodian, pending/reversible value, funded suspense, claim states and payout observations. | Submit evidence or approve an eligible allocation. A displayed balance is not automatically withdrawable cash. |
| Demand Radar | Opted-in RFK feeds matched against permitted local topics; reward terms, evidence requirements and deadlines. | Draft a response or offer an expertise service. Matching stays local unless a publication/response is explicitly authorized. |

The initial UI and MCP HTTP listener bind only to loopback and require authentication. Validate browser Origin/Host as applicable, protect state-changing UI calls from cross-site requests, and use narrowly scoped capabilities for tools. Loopback is a network boundary, not proof that a browser tab or local process is authorized. The cited MCP transport profile specifies Origin validation and recommends local binding/authentication. \[[77](references.md#ref-77)\]

Use separate capabilities for ask/read, ingest administration, promotion, publication, spending and payout. Keep signing/promotion/ledger authority behind controlled services or brokers; one process with every secret cannot contain its own compromise. WWAAA-CLIENT makes IPC, intent and reservation checks explicit. Store credentials in a protected secret store rather than directly in the human-readable configuration.

A one-click review action still displays the target revision, expected head, changes, supporting sources and consequences. Tool-execution traces are opt-in and filtered before persistence. Answers may be retained without promotion; receiving money or a signed response never authorizes an action. STREETS also isolates untrusted terminal controls and keeps its evidence card separate from approval.

An optional care interface supports assisted access, private case scope, chosen support persons and separate clinical/financial mandates. Approval of care or a delivery tap is not consent to train a model on private health or recipient data.

An enterprise view distinguishes observed work, appraised outcomes and the effective allocation policy. A personal export preview shows the permitted claims, audience, issuer/status, corrections and retained confidentiality; it cannot silently publish source material.

<a id="page-346"></a>

## Four-tier evidence recruitment

<sub>[PDF page 346](wwaa-master-specification-v5.6.1.pdf#page=362) · section key `edge_recruitment`</sub>

Use local-first sourcing as a planning preference among eligible evidence, not an automatic trust ranking.

| Tier | How a gap is filled | Required control |
| --- | --- | --- |
| 1. Local SPINE | Read applicable approved State and Notes, plus permitted supporting evidence. | Check version, freshness, compartment and suitability. Local retrieval may have compute cost even when no external fee is charged. |
| 2. Active mesh | WWAP-ROUTE finds eligible publishers for unresolved subclaims; WWAP negotiates consultation. | Bind scope, proof, rights and budget. Reuse cache only under its license/status profile; preserve economic operation identity. |
| 3. Legacy web / papers | Approved adapters search indexes and retrieve allowed content when mesh coverage is insufficient. | Minimize outbound query disclosure; enforce fetch/content rights and quarantine evidence. Search metadata may identify a work without providing full-text access. |
| 4. Expertise RFK | Prepare a bounded question, acceptance criteria and a funded request for expertise. | Approve publication audience and funding first. A threshold can create a draft; it does not itself authorize a public message or charge. |

Decompose a question into claims and record which remain unresolved. Stop when the specified evidence/quality requirement is met, not merely when a cheaper source returns fluent text. Conflicts, stale local material or a required authoritative source can justify a different order. Report uncertainty when the current budget or disclosure policy blocks further recruitment.

Legacy pages, PDFs and emails enter as external Episodes with fetched URI, retrieval/capture time, content digest, extractor and available rights metadata. A DOI, URL or citation is a locator and attribution record; it does not make scraped content approved State or establish a payout beneficiary. Crossref and DataCite metadata help identify contributors and works under their respective schemas. \[[71](references.md#ref-71), [72](references.md#ref-72)\]

Set a task-wide maximum covering consultation charges, probes, possible duplicate-execution exposure, source-support grants and any RFK commitment. A max-spend number is permission up to a ceiling, not a funded account. Unused authority is not a charge and uncertain effects remain reserved until reconciled.

> **OUTBOUND HUMAN CONTACT**
>
> Default to signed RFKs in an opted-in mesh feed and local notification. External email, mailing-list or discussion publication requires a supported adapter and a specific approved audience/template policy. Do not assume ORCID exposes a general solicitation channel. \[[78](references.md#ref-78)\]

Legacy onboarding requires actual access and rights. Direct merchant offers bind fresh terms; domain control does not import historical reviews, copyright, balances or customer consent. Platform migration follows the exit controls in this master.

<a id="page-347"></a>

## Funded provenance suspense

<sub>[PDF page 347](wwaa-master-specification-v5.6.1.pdf#page=363) · section key `edge_funding`</sub>

Reserve an existing creator allocation while its beneficiary is unresolved; never mint value from a citation count.

<a id="figure-23"></a>

**[View figure in the PDF](wwaa-master-specification-v5.6.1.pdf#page=363)** · Figure 23. One funded value is allocated once. An unresolved beneficiary changes the destination of a liability, not the total money available.

| Funding source | Permitted accrual |
| --- | --- |
| Funded consultation | Allocate the accepted finite creator share across declared upstream sources; move an unresolved portion to a source-specific suspense account. |
| Sponsor source-support pool | Reserve an explicitly accepted grant from funded sponsor balance, with its own allocation and expiry terms. It need not use the 70/28/2 tariff. |
| Internal quota | Record a grant in its noncash asset. It becomes cash only through a separately authorized and funded conversion. |
| Unfunded local question | Record provenance and optional demand. Cash accrual is zero until a sponsor or purchase supplies funds. |

Use the existing VOUCH ledger for backing, holds, receipts, adjustments and settlement. SQL can account for cash-backed obligations as well as noncash quotas; the asset and backing determine redeemability. A local reserve entry is not proof that a custodian holds or segregates external funds. Display the custodian, backing profile, finality/reversal exposure and payout conditions.

For G = 15,000 micro-USD, the 70/28/2 allocation is 10,500 publisher, 4,200 creators and 300 audit. If 60% of the creator pool is assigned and 40% unresolved, known creators receive 2,520 and provenance suspense receives 1,680. The total remains 15,000; later claim settlement reclassifies the 1,680 instead of charging the caller again.

Use the term funded suspense for the generic accounting feature. A legally or cryptographically segregated escrow requires a defined custody/contract profile. Stripe explicitly distinguishes delayed payouts from escrow and imposes country-dependent holding periods. A 365-730-day target cannot override the selected rail's limits. \[[80](references.md#ref-80)\] Future royalties need eligible use and beneficiary terms. Funded suspense remains owed; idleness cannot cancel the claim. Indexed private backing requires separately funded carry and continuation under Chapter 39, preserving the creator entitlement.

<a id="page-348"></a>

## Creator claims and beneficiary evidence

<sub>[PDF page 348](wwaa-master-specification-v5.6.1.pdf#page=364) · section key `edge_claims`</sub>

Prove the relevant identity or control, then separately establish which historical allocation that party may receive.

| Origin / evidence profile | What can be established | What still needs a rule |
| --- | --- | --- |
| Domain control \[[68](references.md#ref-68), [15](references.md#ref-15)\] | A fresh DNS/HTTP challenge can show present control under a defined issuer-bound protocol. | Past control, content rights and beneficiary succession. CT records certificates; it cannot prove continuous beneficial ownership. |
| Mailbox / DKIM \[[69](references.md#ref-69)\] | A fresh private challenge can support current mailbox access; DKIM authenticates the signing domain's responsibility for a message. | Recycled/forwarded accounts, recipient identity, historic authorship and entitlement. ZK can hide chosen fields, not strengthen an undefined predicate. |
| DOI / ORCID \[[70](references.md#ref-70)-[72](references.md#ref-72)\] | Authenticated ORCID establishes control of that ORCID account; work metadata supplies attribution/affiliation evidence. | Real-world contributor identity, recipient mandate, disputed metadata and agreed shares. A corresponding author or name count cannot decide payouts alone. |
| Repository / signing key \[[73](references.md#ref-73), [79](references.md#ref-79)\] | Historical signature evidence plus a fresh challenge can link an accepted key to a claimant and repository history. | Maintainer changes, compromise, project/author rights and payout mandate. A FUNDING file or signed tag alone is not a revenue-allocation contract. |

Bind a claim to issuer/mesh, claim ID, exact origin/work revision and accrual vintage, asset, allocation IDs, beneficiary destination, proof profile, nonce and expiry. The authenticated beneficiary authorizes the exact payout instruction and satisfies rail-specific destination verification; key possession applies where relevant. Prevent replay and retain decision versions. Current control alone does not resolve historical entitlements.

The proposed \_wwaa-claim TXT record or signed manifest challenge is a WWAA profile, not RFC 8555 ACME DNS-01. ACME has its own account-key binding, token construction and validation. Reuse its control-proof principle or implement its exact protocol; do not call an arbitrary nonce-plus-DID hash ACME-compatible. \[[68](references.md#ref-68)\]

Equal co-author shares are an optional published allocation rule, not an authenticated fact implied by a DOI. Require an agreed beneficiary mandate or a predefined sponsor rule, allow independent partial claims, and retain unresolved shares. A seven-day review window is a configurable proposal; it cannot prove ownership or prevent every contested claim.

Git tag dates can be backdated: retain independently observed object hashes and prior key/role bindings for historical claims. Publish the deciding authority, contest process and maximum claim scope. Multiple issuers/custodians do not remove beneficiary ambiguity. \[[73](references.md#ref-73)\]

SPINE-ORIGIN can supply reviewed evidence about a beneficiary claim. Domain/account control, similarity and chronology remain distinct facts. Any hold or reassignment names the affected funded slice, terms, decision authority and appeal path.

<a id="page-349"></a>

## Demand radar and funded expertise requests

<sub>[PDF page 349](wwaa-master-specification-v5.6.1.pdf#page=365) · section key `edge_rfk`</sub>

**Proposed v5.6.1 application** · [294a / Separate the booking from its effects](22-commerce-and-merchant-evidence.md#page-294a) · [391a / Keep authority current across a handoff](32-continuous-mesh-and-streets.md#page-391a)

A Request for Knowledge buys a defined contribution under explicit terms; an identity badge is not the answer-quality test.

| RFK state | Required record and transition |
| --- | --- |
| DRAFT | Redacted question, topic/profile, intended audience, evidence requirements, response rights, evaluation criteria and expiry. No public post or spending effect yet. |
| FUNDED / OPEN | Reserve the accepted bounty and disclose fees, award count, partial-award rules, adjudicator and refund conditions; publish only to approved channels. |
| SUBMITTED / REVIEW | Record signed submissions as Episodes; enforce confidentiality and duplicate rules. Evaluate the stated deliverable and evidence independently of identity. |
| AWARDED / PAYOUT_PENDING | Commit the accepted award, beneficiary and bounded allocation under a stable operation key. Keep payout uncertainty reserved. |
| PAID / CLOSED / EXPIRED | Reconcile external settlement or return eligible uncommitted value under the original terms. A disputed or uncertain award is not automatically refundable. |

The default recurrence threshold, such as three unresolved high-priority questions, creates a local RFK draft. Require a human approval or a previously authorized narrow posting rule before publication. A signed topic digest can still disclose sensitive research interest; run export review on the question, metadata and matching synopsis.

Demand Radar matches opted-in feeds against export-approved or privately retained local topics. Prefer local matching where possible. Replies disclose only their approved scope; matching an RFK does not make the caller a publisher or grant access to its corpus. Keep bounty funding separate from unresolved creator liabilities unless their original terms explicitly permit that later reassignment.

ORCID authentication, Crossref/DataCite lookup and GitHub/community adapters have different purposes and permissions. ORCID's documented notification/permission workflow is not a generic RFK broadcast service. Implement only supported interfaces; retain drafts when an approved delivery mechanism is unavailable. \[[70](references.md#ref-70)-[72](references.md#ref-72), [78](references.md#ref-78)\]

> **BOUNTY CONSERVATION**
>
> Count disjoint positions: available pool, committed award liability, payout in flight, settled awards, fees and refunds. Their total cannot exceed funded value after adjustments; moving an award between positions does not create another obligation. Track solicitation, submission and award states separately.

<a id="page-350"></a>

## Claims, expiry and the adoption loop

<sub>[PDF page 350](wwaa-master-specification-v5.6.1.pdf#page=366) · section key `edge_lifecycle`</sub>

Preserve per-allocation history so partial claims, reversals and later accrual remain auditable.

| Lifecycle issue | Reference rule |
| --- | --- |
| Origin normalization | Separate domain, work, mailbox and repository identifiers. Record aliases and work/content versions under a versioned resolver; do not deduplicate beneficiaries merely by hostname. |
| Accrual and backing | Every allocation references a funded event, journal transaction, asset and terms version. Derive displayed totals from the ledger; citation count is telemetry. |
| Partial or contested claims | Reserve identified allocation slices; retain other shares. Current control and historical entitlement decisions are separately recorded. |
| Expiry or source correction | Apply original terms and rail limits. Timely claims retain their review/challenge window; expire only eligible uncommitted amounts. Post explicit refunds, reversals or permitted reallocations. |
| Public discovery beacon | Publish only opted-in, policy-approved aggregates with signed provenance and clear pending/available status. Hashes of domains/DOIs are enumerable, not confidential. |
| Publisher onboarding | After identity and publication approval, register capabilities and routes. Claiming funds and exposing a new service are independent operations. |

The sample balance needs an explicit tariff: 94,700 uses of a $0.015 service with the entire 28% creator share assigned to one source produce $397.74. A $1,420.50 pool instead requires $0.015 allocated directly per use or another stated funding schedule. Never infer payable money from a citation counter.

### Practical release sequence

First ship local read-only ingestion, draft Notes, an authenticated Ask UI and visible source history. Next add configured mesh routing and budgeted web fallback, then sponsor-funded suspense and reviewed claims. Add external payout and opted-in RFKs after recovery, disputes and rail-specific terms are implemented. ZK-email claims and automatic public recruitment remain optional later profiles.

Measure time to a useful verified local answer, stale-source detection, unauthorized egress attempts, cost per resolved gap, funded value actually redeemable, claim completion/dispute rates and publisher participation. The adoption loop is successful when it produces useful maintained expertise and satisfied contributors, not merely large unclaimed balances.

The document specifies a proposed product and implementation path. No watcher, local service, external account, claim, payout or human solicitation has been deployed as part of creating this whitepaper.

[← Chapter 27 — Planetary stewardship and resources](27-planetary-stewardship-and-resources.md) · [Contents](README.md) · [Chapter 29 — Voluntary adoption and transition →](29-voluntary-adoption-and-transition.md)
