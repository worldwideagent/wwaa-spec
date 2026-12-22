# Chapter 5 — Publisher rights and use

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Chapter 4 — Exchange and assurance](04-exchange-and-assurance.md) · [Contents](README.md) · [Chapter 6 — Information scarcity and supply →](06-information-scarcity-and-supply.md)

<a id="page-120"></a>

## Rights / choose the contract, not a preset

<sub>[PDF page 120](wwaa-master-specification-v5.6.1.pdf#page=130) · section key `rights_scope`</sub>

Publishers can offer scarce, exclusive, open or specialized access without accepting a fixed ladder of prices or permissions.

WWAP-RIGHTS/1.0 is the proposed rights family within WWAP. It makes offered uses discoverable, pins accepted terms to an exchange and gives conforming nodes an explicit release decision. It uses SPINE for evidence and dependencies, ROUTE for eligible discovery, VOUCH for authorized allocations and the selected review process for disputes. It creates no new global rights authority. \[[202](references.md#ref-202)\]

| Publisher choice | Contract freedom | Boundary |
| --- | --- | --- |
| Internal consultation | Named recipients, defined use, limited copies or no external publication; any accepted price or quota. | Internal-only need not be the cheapest offer. Paying more does not create an unoffered permission. |
| Citation or synthesis | Allow a particular excerpt, claim, derived work or publication audience, with selected duties. | Permission to cite does not imply verbatim redistribution, training, evaluation or sublicensing. |
| Distribution / syndication | Approve named distributors, output forms, channels, downstream audiences and commercial obligations. | A distributor can grant only the authority it actually received. |
| Model or evaluation use | Negotiate training, fine-tuning, distillation, evaluation and publication of evaluation results independently. | No model-use permission or 3% royalty arises merely from a consultation or compute payment. |
| Scarce / exclusive offer | Limit seats, uses, customers, fields, territory or term; require negotiation or withhold an offer. | Specify existing grants, carve-outs and publisher obligations. A label cannot prevent independent discovery or an adversarial copy. |

RGT-001: the initial TERMINAL_INTERNAL, CITABLE_DERIVATIVE, AUTHORIZED_SYNDICATION and MODEL_DISTILLATION names MAY remain optional catalog templates. They MUST NOT be mandatory pricing tiers or implicit permission bundles. The exact resolved action set, constraints and duties govern; publishers may offer fewer templates, custom agreements or no commercial access.

Price and permission are separate axes. A public-interest publisher can allow broad use at zero price; a specialist can sell expensive internal advice while refusing resale; an exclusive grant may cost more, less or use a non-price allocation rule. Scarcity admission and existing entitlement checks remain required before quote acceptance or an auction award becomes binding.

> **ENFORCEMENT CLAIM**
>
> Conforming, controlled runtimes can refuse unauthorized disclosure and record accepted obligations. Once an adversarial recipient obtains plaintext, signatures and local policy cannot force its deletion, prevent all copying or guarantee detection. Contracts and review remain distinct from technical access controls.

<a id="page-121"></a>

## Discover, resolve and pin the terms

<sub>[PDF page 121](wwaa-master-specification-v5.6.1.pdf#page=131) · section key `rights_discovery`</sub>

A catalog advertises negotiable capabilities. The accepted contract and issued grant bind one specific exchange.

| Surface / requirement | Required contract |
| --- | --- |
| Catalog / RGT-002 | GET /wwap/manifest links a versioned rights catalog. Bind issuer, profile, revision, digest, scope and cache validity. Publish only approved metadata; a restricted catalog may require authorization. |
| Resource policy | GET /wwap/v1/policies/rights resolves applicable namespace/resource offers. Match normalized components and explicit scope; record defaults and exceptions without guessing from a label. |
| Request and offer / RGT-003 | The caller supplies usage_intent. A signed quote pins its digest, rights_profile, exact license_digest and royalty_policy_digest with resource/request and price bindings. Auction terms and the authorized bid pin the same rights bindings. |
| Acceptance and grant | accepted_contract selects FIXED_QUOTE or AUCTION_AWARD. Issue grant_id and grant_digest binding issuer, subject, resource, exact terms, the authorized acceptance path and any parent delegation. |
| Answer and receipt | Carry the same license/grant references through the answer and VOUCH receipt. A receipt authenticates its economic assertion; it does not establish the issuer's legal entitlement. |

ROUTE may cache catalog digests and advertised capabilities to avoid unsuitable candidates. Cached availability does not authorize use. Revalidate the exact offer, remaining entitlement, issuer authority and accepted version before work. Catalog changes affect future offers; they do not silently replace previously accepted terms.

For a fixed price, terms precede the quote, acceptance and grant. For an auction, terms precede the authorized conditional bid, conforming award and grant. The bid pins the award, pricing and funding rule; it is not unlimited spending consent. Award bytes exclude future grant, allocation and receipt digests. Appendix Q defines the tagged accepted_contract.

ODRL 2.2 provides a W3C model for permissions, prohibitions, duties and constraints. A WWAP mapping needs an explicit supported profile and conflict rules; ODRL processors must stop on an unrecognized profile. Reading ODRL-shaped JSON alone is not conformance or an enforcement engine. \[[211](references.md#ref-211)\]

The reviewed AIPREF vocabulary-08 and attachment-05 are active Internet-Drafts, not RFC standards. Vocabulary-08 explicitly disclaims working-group consensus. The attachment draft describes Content-Usage transport; the proposed aipref_bridge string is custom syntax. Any bridge must be optional and version-pinned. Preferences, access credentials and accepted licenses remain different records. \[[212](references.md#ref-212), [213](references.md#ref-213), [214](references.md#ref-214)\]

RFC 9309 states that robots rules are not access authorization. A crawler preference cannot replace authentication, a spending mandate or a rights grant; an explicit agreement also needs its own interpretation and authority. \[[215](references.md#ref-215)\]

<a id="page-122"></a>

## Typed permissions / independent dimensions

<sub>[PDF page 122](wwaa-master-specification-v5.6.1.pdf#page=132) · section key `rights_permissions`</sub>

Define the requested action and its context before evaluating whether the available authority is sufficient.

| Dimension | Reference semantics |
| --- | --- |
| Actions / purpose | Separate consume, quote, publish synthesis, redistribute, delegate, remote process, train, evaluate and publish evaluation. Use a versioned vocabulary and purpose predicates; a generic AI-use flag is insufficient. |
| Subject / audience | Identify the authorized consumer and permitted recipients or recipient predicates. A subcontractor, remote model, auditor or public index is a new recipient unless already covered. |
| Resource / disclosure | Bind exact revisions or a defined resource scope; permitted claims, excerpts, fields and output forms. A disclosure ratio needs a precise denominator and metric; no ratio proves absence of semantic leakage. |
| Retention / survival | Distinguish source storage, logs/backups, temporary processing, trained artifacts and continuing rights in already permitted outputs. State deletion/retention duties and any accepted audit exception. |
| Time / exclusivity / quota | Define validity, offline/status freshness, exclusive field/audience/term, reserved seats or event counts. Rights depth and consumable quantity are different resources. |
| Duties / evidence | Bind attribution form, permitted provenance disclosure, reports, payment obligations, review terms and critical extensions. Duties cannot require disclosure prohibited by another controlling term. |

RGT-004: training, fine-tuning and distillation permissions MUST be evaluated separately from evaluation and publication of evaluation outputs. Evaluation can reveal protected examples or create retained artifacts; an evaluation grant need not permit training, benchmark release or public score publication. Purpose and audience checks apply to the actual operation, not only its UI label.

Compartment names such as private, restricted, mesh and public-advisory map to local authorization predicates. They do not form a universal ordered scale. Resolve actual recipients and access rules under the policy version; combining incomparable compartments must not broaden either one.

An explicit denial returns DENY. Missing authority, an unsupported critical condition, unverifiable evidence or unknown semantics returns INDETERMINATE. Both stop the governed action. An absent grant is not implicitly public. An owned, open-license, public-domain or other accepted basis must be recorded explicitly under the deployment's authority policy; that classification is not inferred from a missing row.

> **NOT A LEGAL ORACLE**
>
> The engine answers whether this deployment has verified sufficient authority for this declared action. It does not decide ownership or every legal exception merely from a signature, similarity score or machine-readable preference. Unresolved entitlement remains a review or negotiation question.

<a id="page-123"></a>

## Composition / intersect scope, conserve value

<sub>[PDF page 123](wwaa-master-specification-v5.6.1.pdf#page=133) · section key `rights_composition`</sub>

A synthesis must satisfy every applicable material-input obligation under a compatible selected basis.

RGT-007: across required inputs, permitted uses are constrained by their compatible scopes and duties. Intersect audiences and applicable purposes, respect the relevant time limits, and retain all required obligations. Do not union permissions from unrelated grants to manufacture a broader license. Explicit alternative licenses may be selected only when the selected authority is sufficient for that use; independent owners, privacy conditions or service terms are not interchangeable alternatives.

| Composition question | Required decision |
| --- | --- |
| Can this recipient receive the result? | Check the root's local policy and every applicable material-input basis. A permit for one source cannot override another source's audience restriction. |
| Can required credit be disclosed? | Check attribution and dependency metadata against confidentiality. If mandatory naming conflicts with protected identity, negotiate an authorized redacted-credit form or decline. |
| Is the commercial graph feasible? | Bind the obligation ID, beneficiary, event type, calculation base, exact asset/exponent, floor and allocation rule. Fund every accepted obligation once. |
| Can several assets be paid? | Verify each asset-specific source and total separately. A conversion requires an accepted conversion quote and recovery path; unrelated units are not added. |
| Does lineage itself create a fee? | No. Material provenance, ownership assertions, licensed entitlement and the commercial allocation graph are linked but distinct. |

RGT-008: DERIVED_FROM and ORIGIN matches MUST NOT create a payment right or a legal finding. RGT-009: compile only accepted license obligations into the VOUCH allocation graph. Keep the existing knowledge 70/28/2 and compute 95/3/2 tariffs as optional accepted templates. Neither a source's 28% upstream allocation nor a model's 3% allocation is duplicated at every dependency or hop.

An obligation must state whether a percentage applies to gross, a named upstream pool, received value or another defined base. Deduplicate the same obligation/event by its stable identity; do not collapse distinct claims merely because beneficiary and amount match. Recursive routing distributes an already funded finite allocation, using the master's rounding and replay rules.

> **INFEASIBLE IS A RESULT**
>
> Example: an accepted 100-unit tariff reserves 28 units for upstream rights, but applicable floors total 35. That offer is infeasible under its current allocation. Renegotiate scope, price, funding or the tariff with consent. A free downstream offer still needs a valid waiver, prepaid entitlement or funded subsidy for any nonzero floor.

<a id="page-124"></a>

## Delegation / attenuate each issued edge

<sub>[PDF page 124](wwaa-master-specification-v5.6.1.pdf#page=134) · section key `rights_delegation`</sub>

A child grant receives a subset of authority. Issuing it does not mutate the permission depth of every other branch.

RGT-005: a child grant MUST bind its parent grant/digest, issuing principal, recipient, exact resource and allowed actions. Verify that the parent permits this delegator and recipient, the child's scope is no broader, expiry respects the authorized child term, required duties survive and any downstream license is compatible. Parent identity and historical terms remain immutable.

| Parent / child rule | Example or consequence |
| --- | --- |
| Depth is per branch | A parent with remaining delegation depth 2 may issue authorized children A and B at depth 1. A may issue a child at 0. Creating A does not decrement B's inherited depth or rewrite the parent. |
| Depth is not quantity | A separate grant quota may allow only two issued children or ten paid uses. Reserve that finite entitlement atomically through its actual authority. Depth 2 does not mean two total sales. |
| Publication is a separate action | A non-delegable grant may still permit a specified public quotation or output. Depth 0 prohibits further delegation, not every expressly authorized publication. |
| Every edge is checked | Shared dependencies can be visited once for graph traversal, but all distinct grant/obligation contexts on their incoming edges still require evaluation. |
| Delegation requires authority | A reseller cannot replace the original issuer, discard required obligations or confer a permission that the parent never granted. |

RGT-006: counter-based issuance, seats, use quotas and exclusive capacity MUST have stable entitlement IDs, idempotent reservation/effect keys and a single declared consumption authority. Concurrent child issuance or consultations cannot consume the same allowance twice. A delegation signature is not evidence that a global quota remains available during a partition.

A direct sublicense and a service that produces an allowed derivative are different contractual acts. Declare which event creates a royalty, consumes quota or requires a live upstream consultation. Do not charge another royalty merely because a packet crosses a router or because an answer cites the same source twice.

Local policy may be stricter than a grant but cannot expand it. Key rotation, delegation revocation and grant expiry follow their own versioned evidence. An unavailable parent/status service produces the profile's explicit stale or indeterminate outcome; it does not renew authority by inference.

A profile must define the maximum child term and whether existing grants survive expiry of the authority to issue more children, or a permitted parent revocation. Those consequences belong in accepted terms and status rules, not an undocumented global update to remaining_downstream_hops.

<a id="page-125"></a>

## Egress / check the actual outgoing artifact

<sub>[PDF page 125](wwaa-master-specification-v5.6.1.pdf#page=135) · section key `rights_egress`</sub>

**Proposed v5.6.1 application** · [93a / One consultation, several decisions](00-shared-contracts.md#page-93a) · [131a / Who may use the input?](06-information-scarcity-and-supply.md#page-131a)

Permission checks must cover every governed release path and the complete material-input context of the artifact being released.

RGT-010: the release decision MUST bind the exact output revision/digest, the root's own policy and a complete, immutable material-input manifest. Capture the actual inputs and transformations through the controlled builder. Traversing all stored DERIVED_FROM edges is insufficient if the builder omitted a source. A citation or similarity candidate is not automatically a material input or a legal obligation.

| Channel / RGT-011 | Required guard coverage |
| --- | --- |
| Answers and derivatives | Publications, syndication, streamed chunks, downloads, notifications and accessible UI exports use the intended audience, action and exact outgoing bytes. |
| Routing and discovery | EFIB topic synopses, embeddings, fingerprints, examples and capability metadata have explicit release approval. Derived features can reveal protected material. |
| Tools and remote compute | Prompts, retrieved context, model uploads, evaluation datasets and third-party tool arguments are disclosures to their actual processors. No-egress work has no silent remote fallback. |
| Operations and evidence | Logs, traces, support bundles, metrics, caches, backups, audit proofs and canary maps follow their own access/retention scope. A public commitment does not authorize private openings. |

RGT-012: evaluation MUST return an explicit complete ALLOW, DENY or INDETERMINATE result. Include the root even when it has no dependencies; require an explicit basis for each governed scope; bound nodes, edges, bytes and work; reject missing records, hidden/incomplete adjacency, cycles and an exhausted traversal limit. Shared nodes may be visited once while every distinct edge context is checked.

RGT-013: bind the decision to the request, payload, manifest, selected grant/terms versions, obligation graph, status evidence, local policy epoch and operation fence. Evaluate expensive evidence outside a short database transaction, then compare current fences and persist the decision/outbox atomically. Recheck before dispatch; stale decisions require re-evaluation. Streaming profiles bound and recheck unsent segments.

> **COMPLETENESS IS AN IMPLEMENTATION CLAIM**
>
> The controlled capture/build path must attest to all material inputs under a specified profile. Missing or untrusted capture is not repaired by a SQL query. Stop the governed release or obtain an explicitly sufficient alternative authority; never let an empty join or truncated graph become permission.

A local release decision has a documented authorization point. A remote revocation can remain unseen within an accepted status-age window; a network partition cannot provide instant global status. Previously delivered bytes cannot be recalled by the outbox.

<a id="page-126"></a>

## Accepted rights / expiry, revocation and cure

<sub>[PDF page 126](wwaa-master-specification-v5.6.1.pdf#page=136) · section key `rights_lifecycle`</sub>

**Proposed v5.6.1 application** · [105a / Repair a derivative without erasing history](02-memory-and-provenance.md#page-105a)

A policy update, access revocation, scientific withdrawal and monetary adjustment have different effects.

| Event / RGT-014 | Required interpretation |
| --- | --- |
| Catalog update | Offers and future quotes use the new catalog revision. Preserve immutable terms and evidence for accepted grants; no silent retroactive rewrite. |
| Token or key event | Stop or revalidate the affected access credential/key according to its authority and history. Do not infer that every previously accepted license or delivered result vanished. |
| Grant expiry / revocation | Apply only the termination, survival and downstream rules accepted for that grant. A publisher can stop a new access attempt without claiming universal recall of lawful prior outputs. |
| Retention deadline | Apply source, cache, log, backup and derived-artifact duties separately. Retain only permitted audit references and unresolved-liability evidence; do not promise automatic erasure from trained weights or uncontrolled recipients. |
| Corpus correction / withdrawal | Update epistemic status and action freshness under SPINE policy. A corrected claim is not automatically copyright infringement or a license termination. |
| Commercial remedy / cure | Use authorized review and a new linked agreement/allocation. Money recovery, restored access, lineage correction and trust reassessment remain separate outcomes. |

Status records bind grant identity, issuer, sequence/epoch, effective time, event kind and the relevant accepted authority. Reject rollback. A cached status record has an explicit maximum age for the requested action. If required freshness cannot be verified, return INDETERMINATE and stop that action; do not label an unavailable grant as revoked.

RGT-019: a cure MUST identify the affected use, parties, original terms, agreed effective period, revised rights, financial disposition and unresolved duties. Obtain every required authority: one publisher cannot waive another right holder's obligation or a separate privacy restriction. Link any factual provenance correction to its own evidence; payment must not force a false DERIVED_FROM claim.

A cure can authorize a previously unlicensed commercial arrangement when the relevant parties agree, but it does not delete the historical event or guarantee a particular EigenVouch score. Reviewers record the resolution and observers update their own policies. Recovery from a bond or held allocation needs an agreed, funded and reviewable disposition; finalized external payments require a new authorized adjustment.

RGT-015: implementations MUST state their enforcement boundary. Controlled nodes can disable future serving and apply managed retention policies. They cannot certify deletion, unlearning or continuing compliance on arbitrary modified plaintext recipients.

<a id="page-127"></a>

## Sentinels / gather evidence, avoid verdicts

<sub>[PDF page 127](wwaa-master-specification-v5.6.1.pdf#page=137) · section key `rights_detection`</sub>

Resale investigations are bounded evidence collection. Topic overlap and watermark matches cannot supply automatic liability or a network-wide ban.

| Mechanism | Useful observation | Limits retained |
| --- | --- | --- |
| Routing-topic comparison | Find an advertised service worth examining under an authorized investigation. | Many legitimate publishers share a topic. Private resellers can trade through existing relationships or other channels. |
| ORIGIN comparison | Identify related text, expressions or factual patterns under pinned extraction profiles. | Similarity and an earlier commitment do not prove copying, authorship, entitlement or infringement; rewriting may evade comparison. |
| Receipt-linked variation | Associate a captured variant with a protected issuance record when the signal survives. | Collusion, stripping, common patterns, framing and false matches remain possible. A match does not identify the person or causal leak path. |
| Signed suspect response | Preserve what the responding key asserted, with the request and relevant commercial context. | An output signature does not alone prove a paid sale, lack of a valid alternative license or a breach. |

RGT-016: sentinel work MUST have an approved purpose, target scope, request/byte/rate/spend limits, evidence audience and retention policy. Probe content itself must be authorized for disclosure. Funding comes only from an actual accepted audit allocation or separate budget; the presence of a 2% field elsewhere does not create spendable audit money.

RGT-017: receipt-linked canaries are an optional experimental profile. Precommit the permitted variant scheme and preserve the exact issued bytes, content digest and protected mapping. Do not alter scientific quantities or assume clause/order changes are harmless without validation. Keep identifiers and mappings private; a public marker can reveal customer relationships. Variant identity must participate in result/cache bindings where it changes content.

RGT-018: an investigation MUST separate intake, authenticated evidence, contested allegation, review decision and authorized remedy. Evaluate alternative licenses, independent work, common sources, capture integrity and false-match rates. Any temporary containment is local, scoped and reviewable; a report cannot zero every observer's routes or seize funds automatically.

> **NO GUARANTEED ATTRIBUTION**
>
> A surviving canary may corroborate that a particular delivered variant appeared elsewhere. It does not prove which account holder caused the disclosure. No fixed query count guarantees reconstruction, and no match or absence of a match establishes universal compliance.

<a id="page-128"></a>

## Rights engine / explicit decisions and gates

<sub>[PDF page 128](wwaa-master-specification-v5.6.1.pdf#page=138) · section key `rights_execution`</sub>

Start with a closed, typed contract and a controlled release path. Add federation and forensic experiments after the core decisions are auditable.

| Original guard defect | Required correction |
| --- | --- |
| Root excluded; missing licenses inner-joined away | Seed the root explicitly and require a verified basis for every governed scope. Owned/open material uses an explicit basis, never an absent license row. |
| NULL or empty boolean aggregates | Require a complete typed decision. A result that is neither known true nor known false is not permission. |
| UNION ALL, cycles and depth &lt; 16 | Track visited revisions, inspect every edge and reject cyclic material graphs. Bound graph/work size; a cut frontier is INDETERMINATE, not a completed check. |
| One license row; global hop decrement | Keep immutable terms, grants and usage/basis bindings as separate records. Attenuate each child edge; consume finite quota through its own authority. |
| DISTINCT beneficiary/amount royalty tuples | Use stable obligation/event identities and exact accepted calculation bases. Preserve separate claims and deduplicate only the same entitlement. |

PostgreSQL documents no-input aggregate results and deliberate recursive-cycle handling. Merely adding COALESCE or changing UNION ALL does not establish complete authorization. This SQL example is illustrative and has no production authority. \[[217](references.md#ref-217), [218](references.md#ref-218)\]

RGT-020: the first conformance profile MUST support one canonical terms vocabulary, explicit grant selection, bounded complete traversal, all enabled egress adapters, stable operation keys, current local fences and a mock VOUCH allocation sink. Record unsupported actions or critical extensions. A catalog parser alone is not conformance.

| Decision | External behavior |
| --- | --- |
| ALLOW | Issue a one-operation decision bound to the exact payload, audience, terms and duties; release only after required quota/funding and dispatch checks. |
| DENY | Use the existing 403 GRANT_RESTRICTED family with a non-sensitive reason. Payment cannot override an unoffered permission. |
| INDETERMINATE / conflict | Use typed RIGHTS_UNVERIFIABLE, RIGHTS_INCOMPATIBLE or UNSUPPORTED_RIGHTS_PROFILE with the appropriate existing HTTP semantics. A status outage can be retryable; changed terms require a new decision. |

Qualify native consume/publish actions first, then compatible downstream grants and allocation floors, then remote processing/evaluation, and finally optional sentinel studies. Keep field/term exclusivity and scarce entitlement admission with the publisher's declared capacity authority. Appendix Q supplies record bindings, a bounded traversal sketch and failure fixtures.

CLIENT term_cid supplements existing accepted rights; unknown critical terms fail without stripping. HTTP signatures protect selected components under an application profile; content digests must be covered and checked. Reuse the master's canonical envelope, algorithm allowlist and key-history rules. Signatures alone provide neither confidentiality nor rights authority. \[[216](references.md#ref-216)\]

[← Chapter 4 — Exchange and assurance](04-exchange-and-assurance.md) · [Contents](README.md) · [Chapter 6 — Information scarcity and supply →](06-information-scarcity-and-supply.md)
