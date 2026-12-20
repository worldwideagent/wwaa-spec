# Appendix P — Implementation audit

WWAA Master Specification v5.6 · Engineering Draft 0.1 · 20 December 2026 · PDF pages 553–564 of 748

> The [PDF](wwaa-master-specification-v5.6.pdf#page=553) is authoritative.
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Appendix O — Commerce and logistics contracts](appendix-o-commerce-and-logistics-contracts.md) · [Contents](README.md) · [Appendix Q — Rights contracts →](appendix-q-rights-contracts.md)

<a id="page-553"></a>

## Appendix P.1 / implementation review

<sub>[PDF page 553](wwaa-master-specification-v5.6.pdf#page=553) · section key `agent_handoff`</sub>

Start with a declared capability and the actual owners needed to implement it. Keep each claim traceable to a rule, an observable outcome and a recovery path.

| Scope | Required behavior |
| --- | --- |
| Scope | Name the edition, wire profiles, authoritative owner and permitted effects. Mark every example, measurement and research result with its scope. |
| Contracts | Map stable Section keys and normative IDs to modules, records, versioned schemas and compatibility tests. Retain original signed terms across upgrades. |
| Boundaries | Draw the calls between independent journals. Mark the point where a worker may have sent an irreversible command and lost the response. |
| Accounting | Reconcile quantities per asset, reservations, funding and surviving liabilities. Include disputed amounts and partial reversals. |
| Recovery | Record who may query, repeat, cancel, compensate and replace. Test restarts and failover with old messages still in transit. |
| Evidence | Return reproducible fixtures and unresolved blockers. Keep private information and signing material out of public examples. |

> **REVIEW OUTPUT**
>
> Maintain a requirements matrix, owner map, decision log and staged rollout. Treat missing evidence as a release blocker for the affected capability.

Use CORE-01–100, DEC-01–226 and the applicable profile rules. Chapter 40 adds the closure evidence and successor tests.

<a id="page-554"></a>

## Appendix P.2 / extraction and ownership map

<sub>[PDF page 554](wwaa-master-specification-v5.6.pdf#page=554) · section key `agent_partition`</sub>

The module map names canonical owners; source chapters can contribute evidence to several modules through explicit links.

| Target file | Primary source anchors / responsibility |
| --- | --- |
| 00-charter-v5.md | Charter, economic/social/enterprise openings, master\_\* contracts and decisions. Preserve provider/beneficiary and evidence/policy distinctions, versions, graph types and prior rights. |
| 01-spine-v2.md | memory, temporal, promotion, consistency, authority storage, withdrawal; origin\_\*; checkpoints/branches and Appendix L. |
| 02-wwap-v2.md | Exchange; rights\_\*, scarcity\_\*; pricing/cohorts/abuse; manifest, quote, answer/receipt, errors; execution\_\* and per\_\*; Appendices Q/R/AC–AE. Owns export/presentation formats. SPINE evidence, EigenVouch appraisal and VOUCH money retain authority. |
| 03-route-v1.md | route\_\* and Appendix H. Retain capability eligibility, scoped AAS/PCT, path budgets, authority and replay semantics. |
| 04-compute-v1.md | compute\_\* and Appendix K; coop\_\* economics reference VOUCH asset and tariff definitions. |
| 05-eigenvouch-v2.md | Evidence/trust, consensus\_\* and finance\_\*; Appendices N/S/AF. Admit PER evidence under local metric/conflict policy; no inherited validator weight. Finance action authority remains WWAAA; payments and cover remain VOUCH. |
| 06-vouch-v2.md | Money, royalties, CLEAR, Commons, systemic\_\*, hce\_\* and boundary/guarantor reservations; Appendices V/Z/AB/AF. Preserve finite protected funds and original operations; retain model\_\* scenarios as comparisons. |
| 07-commerce-v1.md | Commerce, labor/care/continuity/ecology/migration/enclave\_\*; Appendices O/T/U/W/X/Y/AA. Border service admission composes distinct SPINE, RIGHTS, LOGISTICS, VOUCH and reviewer authorities. |
| 08-logistics-v1.md | logistics\_\* and logistics portions of Appendix O; carriage, capacity, custody and physical exceptions. |
| 09-wwaaa-v1.md | edge\_\* and Appendix I; approved capture, local UI, contributor claims, RFK and delegated agent workflows. |

Retain manifesto, why-care and NANDA/partner context as an informative overview. Retain all economic examples as a reproducible model annex; they are not cash-flow forecasts or default tariffs. Keep source URLs and source-claim qualifications with the modules that use them. Appendices P.7–P.10 assign mesh, attestation, fork and v5.3 additions to these ten owners.

> **LOSSLESS SECTION ACCOUNTING**
>
> Create a source-to-target crosswalk for every Section key and every reference entry. A shared paragraph can map to one owner plus references, but no source may disappear. If a chapter combines authorities, split its statements and retain the original anchor.

<a id="page-555"></a>

## Appendix P.3 / specification-as-code artifacts

<sub>[PDF page 555](wwaa-master-specification-v5.6.pdf#page=555) · section key `agent_artifacts`</sub>

The proposed repository structure defines the artifacts an implementation should provide.

| Artifact family | Required content and control |
| --- | --- |
| specs/ and registry/ | Ten canonical module sources; requirements, capabilities, assets, error codes, event/profile versions and source crosswalk. Build the master PDF/HTML from these sources. |
| schemas/ | Retain core/service, care cases/decisions, supported mandates, care plan/binding, funding authorization and program budget/shortfall. Add enclave/border records, execution assertions and PER epoch, witness, presentation, metric and guarantee bindings. |
| sql/ | Ordered owner-scoped migrations for memory, rights, editions, money, routing, claims, compute, CLEAR, commerce and evaluations. Specify constraints, privileges, concurrent guards and upgrades. |
| vectors/ | Retain assisted care, enduring-status/key recovery, conflicts, full-cohort bonuses and cash stress; policy fences, shared reserves, protected payables, 40/10 scope and holder/issuer replay-status cases. Add PER delivery/recovery, exact metrics, hidden issuer, corrections, padded graphs and guarantee reuse. |
| tests/ and fixtures/ | Meaningful state-machine, authorization, crash, race and conservation fixtures mapped to requirement IDs. Record simulators versus real providers explicitly. |
| adapters/ | Pinned external protocol/runtime mappings with capability declarations and provider operation IDs. No alias can silently expand proof or spending authority. |
| models/ and benchmarks/ | Reproducible economic inputs, cycle/usage accounting and end-to-end measurements; distinguish scenario assumptions from observations. |
| decisions/ and reviews/ | Accepted ADRs, unresolved questions, audit findings, implementation evidence and profile-conformance reports. |
| institutional/ | Proposed charter/bylaw requirements and decision questions. An engineering draft is not an adopted legal instrument or a universal incorporation template. |

Choose JSON Schema 2020-12 only with declared vocabularies and format-validation policy. Validate the exact signed representation separately from query projections. SQL samples must be completed with composite foreign keys, concurrency guards, row-level privileges and posting routines; they are not production migrations merely because they parse. \[[170](references.md#ref-170)\] Include AH–AL action, term, origin, archive, partition and case records; retain acyclic digest dependencies. AM–AP add scoped statements, private presentations, admission, warranty offers and owner-reserved reliance. AQ–AX add fork, physical/continuity, crypto, workflow, model and integration records.

Use PostgreSQL 17 as the named reference profile while supporting an explicitly tested SQLite local profile. A newer database version is a separate compatibility target, not an automatic reason to rewrite every schema. Document minimum versions per feature.

<a id="page-556"></a>

## Appendix P.4 / dependencies and parallel work

<sub>[PDF page 556](wwaa-master-specification-v5.6.pdf#page=556) · section key `agent_dependency`</sub>

Parallelize independent modules after freezing the shared meanings that their interfaces require.

| Workstream | Can begin after | Must demonstrate before enabling effects |
| --- | --- | --- |
| A / Shared contract freeze | Source extraction, owner map and reconciled decisions. | Stable identifiers, asset registry, envelope/signature vectors, authority and requirement matrix. |
| B / Local core and recovery | A's required contracts. | SPINE CAS, ledger/holds, inbox/outbox, denied authority paths and crash-safe operation recovery. |
| C / Discovery and WWAAA | A plus bounded core APIs. | Scoped routes, replay/dedup, approved capture; owner-visible delegation, no hidden data egress and CLIENT qualification/recovery. |
| C2 / Rights and scarce offers | B/C plus exact grants, pool authority and pricing contract. | Complete closure/dispatch; separate seats/capacity/funds; uncertain issuance, expiry and auction recovery. |
| D / Compute and outcome evaluation | B/C/C2 interfaces; model and evaluation policy. | Input/worker rights, lease/meter bounds, registered outcomes, finite audit budgets and missing-result coverage. |
| E / CLEAR | B plus matured obligation ownership, consent and decision durability. | Exact circulation verification, prepared recovery, per-asset settlement and residual failure handling. |
| F / Physical and care services | B/C/C2; work, evidence, rights, support decisions and funding. | No oversell; labor supersession; custody/material conservation; private care/eligibility and funded handover/remedies; stewardship/migration. |
| G / Economics and care funds | B; instrument, carrying/admission, HCE and enclave/border terms. | Protected funds, exact accrual, finite cover, N/R, lawful closing, HCE liquidity/commitments, policy fences, border reserves and original-op recovery. |

Source ranges (weeks 1–3, 3–10, 8–14 and 6–16) depend on staffing and gates; they are not delivery commitments. Parallel work must preserve authority and recovery.

Cash-free clearing depends on the actual graph: 70% is not a release requirement, and zero cycles can be correct. Model throughput and evaluation coverage must justify each optional optimization.

> **FIRST DEMONSTRATION**
>
> One authority database, three tenants, local WWAAA capture/Ask, bounded HTTPS consultation, prefix discovery and a simulated settlement driver. Demonstrate one correction and one crash/retry. Add a single optional service only when its state and failure fixtures pass.

<a id="page-557"></a>

## Appendix P.5 / cohesion audit matrix

<sub>[PDF page 557](wwaa-master-specification-v5.6.pdf#page=557) · section key `agent_audit`</sub>

Each finding must identify the conflicting requirements or missing transition, not merely call a chapter unclear.

| Audit question | Evidence the reviewer must produce |
| --- | --- |
| Are the authorities consistent? | Trace read, grant, disclose, buy, promote, post, clear, review and forfeit. Distinguish publisher license authority from local action authority. |
| Do identities and signed meanings agree? | Compare request, exact license, grant, pool/allocation, evaluation and service IDs/digests across prose, JSON, SQL and state transitions. |
| Is all money conserved? | Per-asset postings, finite pools, beneficiary consent, rounding, holds, refunds, grants, collateral and CLEAR effects; no reused fee or absent backing. |
| Are asynchronous outcomes recoverable? | State reachability, crash points, durable decision records, retries, callback order, expiry, partial completion and unknown effects. |
| Is evidence being overclaimed? | Separate observations from physical/data truth, training, control/risk, ecology, law and payment. Test private/public work, PER throughput/SLA/depth, roles, denominators and proof relation; no broader claim follows from cryptographic validity. |
| Are privacy boundaries preserved? | Trace closure, grant intersection/missing rights, derived data, synopses, workers/verifiers, canaries, trips and exports. Preserve private care case scope, assisted consent and no inferred training license. Test PER witness/debug leaks, hidden-issuer authority, metadata and repeated queries. |
| Do incentives count the right population? | Separate use from budgets, wages/deferred pay, CLEAR cycles, wash use and graph registration. Distinguish recipient policy/provider merit; test bonus selection, concentration, exit, exclusion and interrupted care. |
| Are profiles actually composable? | Preserve grant/epoch survival, material graphs, protected funds and title; reject unsupported assurance. Check policy pools, border reserves, PER delivery/status and funded guarantees. Exit preserves pending liabilities and confidentiality. |
| Can someone reproduce the examples? | Run exact monetary and mathematical fixtures; pin source inputs and distinguish a correct computation from a market or security claim. |

**AUDIT OUTPUT SHAPE**

```
finding = {
  "id": "AUD-0001", "severity": "blocking|material|editorial",
  "source_sections": ["<stable-key>", "<stable-key>"],
  "requirement_ids": ["CORE-09", "<profile-rule>"],
  "contradiction_or_gap": "<specific incompatible behavior>",
  "impact": "<lost authority, money, evidence or liveness>",
  "proposed_resolution": "<bounded change and tradeoff>",
  "acceptance_evidence": "<test/vector/decision>",
  "status": "open|accepted|rejected|verified"
}
```

<a id="page-558"></a>

## Appendix P.6 / acceptance and unresolved decisions

<sub>[PDF page 558](wwaa-master-specification-v5.6.pdf#page=558) · section key `agent_release`</sub>

A review should identify outstanding decisions and trace each obligation to its first implementation.

| Deliverable | Acceptance condition |
| --- | --- |
| Normalized specifications | Every source Section key mapped; no contradictory authoritative definitions; references and qualifiers retained. |
| Requirement and capability matrix | Each MUST has an owner, scope, dependent profile and decisive test. Optional research is not a mandatory boot dependency. |
| Schemas and state models | No orphan identifier or undefined transition; examples validate; semantic checks beyond JSON Schema are named. |
| Financial model and ledger plan | All scenario calculations conserve units; no fixed exponent across assets; grants, fees, holds, set-off and residual funding remain distinct. |
| Concurrency and recovery plan | Race/crash fixtures cover duplicate keys, scarce issuance, rights-policy fences, stock/calendar/dispatch, partial streams, clearing, custody and unknown payouts. |
| Implementation backlog | A dependency-ordered P1 slice has measurable done conditions, bounded resources, owners and a declared fault model. |
| Decision register | Blocking policy choices identify who can decide and what evidence is missing; no unresolved guarantee is disguised as working code. |

### Decisions to keep visible

Pin identity/key governance, default asset and exponent registries, signature/hash encodings, clearing decision authority and participant consent, dispute jurisdiction and appeal, collateral/insurance terms, private evidence access, model/evaluation profiles, privacy-preserving statistics, and any Commons instrument rights. The implementation can use simulation profiles while these choices remain open. Care activation additionally needs beneficiary scope, review/appeal authority, private data policy and an actual funded service horizon. PER needs prior export terms, epoch recovery, issuer/status governance, exact metrics and qualified hidden predicates.

Fees, knowledge/compute splits, vesting, licenses, editions/auctions, bonuses, rates, warranties and ecological parameters remain scoped choices. No universal fleet tax, entropy score, biological allowance, guaranteed improvement buyout or total-wealth forfeiture is adopted. Preserve publisher flexibility and the earlier scenarios; recompute new policy outputs before activation. Internal policy weights are not external quality; PER supplies no unfunded credit or inherited validator role.

> **REVIEW COMPLETION CRITERIA**
>
> The next engineer can locate each obligation, determine which component enforces it, run or design the decisive fixture, and see exactly which assumptions remain. A successful split preserves the complete concept while making its implementation boundaries easier to inspect.

<a id="page-559"></a>

## Appendix P.7 / v5.1 ownership and audit extension

<sub>[PDF page 559](wwaa-master-specification-v5.6.pdf#page=559) · section key `agent_streets_partition`</sub>

Keep the existing ten owners. Split the new chapter by actual authority and retain each source Section key.

| Existing owner | New responsibilities and dependency references |
| --- | --- |
| CHARTER-5.5 | STREETS intent, CORE-44–51, DEC-105–120, audit findings, cross-profile release gates and ST fixtures. Preserve the prior charter history and economic profile. |
| SPINE-2.0 | Evidence branches and authorized retained bytes; memory promotion remains local. Reference archive placement/recovery and client journal contracts without acquiring payment authority. |
| WWAP-2.0 | Canonical terms and critical semantics, archive service format, disclosure/retention, active-state export and recovery encodings. Preserve original PER and rights profiles. |
| WWAP-ROUTE-1.0 | net_discovery and routing use of scoped evidence, sponsorship, snapshots, coverage and canary reports. No universal delisting or new charging authority. |
| WWAP-COMPUTE-1.0 | Apply intent/terms to job execution; own compute capacity reservations and partition delegation for its resources. Reference RES fencing and broker validation. |
| EIGENVOUCH-2.0 | net_cost_scope, net_flow_capacity and net_subsidy_origin evidence admission; domain panel qualification and scoped reliance. No capacity diagnostic becomes merit or funded reserve. |
| VOUCH-2.0 | Fee-origin accounting, actual funds/cover, setup holds, economic partition allocations and scoped remedies. Preserve asset-specific finite reserves, original operation IDs and protected obligations. |
| WWAP-COMMERCE-1.0 | CompletionPredicate and dispute case process, standing, selection/appeal and service remedies. Keep evidence reviewers and financial owner decisions separate. |
| WWAP-LOGISTICS-1.0 | Exclusive physical capacity, partition reservation ownership and conflicting fulfillment evidence. A logical merge cannot repair a missed physical service. |
| WWAAA-1.0 | client\_\* broker, terminal and exit profile; STREETS first-contact UX; local identity/recovery policy, authority inventory and canaries. net_identity/infra rules also bind their actual issuer/service owners. |

Add NET/CLI/RES/DSP requirements and NET/CLI/RES/DSP/ST fixtures to the existing matrices. Schemas must preserve exact signed material, dependency acyclicity, typed amounts, scope and critical semantics. The original code sketches remain sketches until validated against implementation and cross-language vectors.

<a id="page-560"></a>

## Appendix P.8 / scoped attestation ownership

<sub>[PDF page 560](wwaa-master-specification-v5.6.pdf#page=560) · section key `agent_attest_partition`</sub>

The new primitive extends existing module owners and preserves one authoritative definition per object.

| Owner | Added responsibility and source boundary |
| --- | --- |
| CHARTER-5.5 | Attestation intent, CORE-52–58, DEC-121–136, core neutrality and cross-profile release/access gates. Layer names do not add a global ledger or person registry. |
| SPINE-2.0 | SPINE-ATTEST statements, source-bound observations, corrections, holder-authorized retained material and evidence admission. Attestation receipt does not bypass fenced promotion. |
| WWAP-2.0 / RIGHTS | Predicate and liability term bindings, permitted presentations, proof profiles, status semantics and access/export grants. Keep the PRV hidden relations distinct from ordinary signed assertions. |
| EIGENVOUCH-2.0 | Observer-specific attestation/issuer evidence admission, conflicts and empirical appraisal. Existing max-flow is optional support diagnostics; neither badge nor stake creates quality. |
| VOUCH-2.0 | BND warranty offers, actual coverage reservations, finite fees/splits, release and claim postings. Retain original operations, typed assets, pool limits and protected obligations. |
| WWAP-COMMERCE-1.0 | Application admission/reliance and attestation-duty dispute cases; real reviewer authority and accepted CompletionPredicate remain separate. Care beneficiary/provider distinctions persist. |
| WWAAA-1.0 | Holder secret custody, canonical application scope/consent, safe presentation UI, broker effects and portable recovery. Other owners retain their signing/reservation privileges. |
| ROUTE / COMPUTE / LOGISTICS | Consume scoped predicates only when the accepted task requires them. No new intrinsic routing rank, hardware monopoly or all-network humanity gate. |

Add ATT/PRV/BND IDs and AT cross-profile fixtures to the existing requirement and dependency registers. Specify shared schemas once, including exact digest/namespace units, calendar/clock conventions, release fences and status-error modes. Retain the original source Section keys and every prior owner-specific conformance gate.

The first deliverable is a coherent specification and test plan. Signer discretion, supported anonymity, one-person enrollment and warranty economics must remain explicit qualifications rather than silently implemented universal defaults.

<a id="page-561"></a>

## Appendix P.9 / branch-profile ownership

<sub>[PDF page 561](wwaa-master-specification-v5.6.pdf#page=561) · section key `agent_fork_partition`</sub>

Integrate the new profiles into the same ten canonical modules and preserve one definition per identifier, authority and monetary effect.

| Owner | Added responsibility and source boundary |
| --- | --- |
| CHARTER-5.5 | Protocol-only scope, CORE-59–66, DEC-137–156, capability/version negotiation and source crosswalk. |
| SPINE-2.0 | Ancestor/checkpoint evidence, source revisions, descriptors, plan references and correction history. An evidence branch is not a money allocator. |
| WWAP-2.0 / RIGHTS | WWAA-SIG-v2 semantics, IBC client/packet contracts, import grants, exact source/destination context, status and permitted proof/disclosure profiles. |
| VOUCH-2.0 | Per-asset ancestor allocation, existing encumbrances, ClaimAndSpend money state, royalty outboxes/receivables, CLEAR fences, settlement and HCE resource accounting. |
| WWAP-COMMERCE-1.0 / LOGISTICS | Accepted physical-right registry and handover, capacity/custody conflict, care-plan continuation and scoped dispute/service recovery. Preserve existing institutional authority. |
| WWAAA-1.0 | Authorized DefaultAnchorPolicy, comprehensible saga status, bounded sponsor/fee policy, credential/key recovery and independent client migration. |
| EIGENVOUCH-2.0 | Contextual evaluation of supported historical PER/source evidence and peer behavior. No global constitutional merit score, badge advantage or intrinsic credit. |
| ROUTE / COMPUTE | Discover accepted capabilities and carry permitted requests/verification workloads. Advertisements and proof generation grant no new financial, physical or legal authority. |

Add FRK/IBC/RLK IDs and FK fixtures to the requirement matrix. Document source snapshot, allocation, packet and handover preimages once, including canonical bytes, clocks, owner fences, channel identity, status and original-operation recovery. Bind every imported obligation to its surviving grant and resource authority.

The first deliverable remains a coherent specification and audit. Optional proof circuits, asset conversion, physical quorum rules and actuarial assumptions require explicit decisions and qualification before implementation claims.

<a id="page-562"></a>

## Appendix P.10 / workflow, crypto and model ownership

<sub>[PDF page 562](wwaa-master-specification-v5.6.pdf#page=562) · section key `agent_v53_partition`</sub>

Use the existing ten-module split; the new profiles refine shared interfaces instead of creating a second authority plane.

| Owner | Added work and retained boundary |
| --- | --- |
| CHARTER-5.5 | CORE-67–76, DEC-157–182, evidence-status labels and crypto precedence. No constitutional amendment or automatic universal fee. |
| SPINE-2.0 | Versioned context and evaluator observations; admitted policy/state and immutable evidence. A learned result cannot promote itself or choose a signing suite. |
| WWAP-2.0 / RIGHTS | AgentFacts extensions, typed manifests, current grant/term bindings and declared crypto/proof profiles. Metadata and signatures do not establish domain entitlement. |
| WWAAA-1.0 / CLIENT | DraftIntent orchestration, deterministic owner gates, bounded evaluator invocation, accessible escalation and original-operation recovery. Keep secret custody outside untrusted reasoning. |
| VOUCH-2.0 / CLEAR | Funded royalty allocation, single-use reserves, channels and liability caps. Apply matrix/flow/ODE models only under actual resource owners and accepted terms. |
| COMMERCE / LOGISTICS | Workflow and PoPE state, current capacity, permitted service actions and review. Preserve care plans, warranties and remedies across crypto migration. |
| ROUTE / COMPUTE / EIGENVOUCH | Discover supported capabilities, execute admitted workloads and evaluate bounded evidence. No default global reputation, authorship from MAC knowledge or implied PQ assurance. |
| Site integration repository | Implement the approved homepage/research brief with its own routing, style, content and deployment rules. Do not silently modify protocol semantics to fit a marketing claim. |

Extract schema and requirement identifiers before implementation. Maintain one registry of canonical encodings, suite and parameter IDs, policy epochs, evidence/proof statements and resource effects. Treat per-language implementations as independently checked consumers of those definitions.

Appendices AU–AX contain the crypto, workflow, model and cross-profile contracts. Preserve all earlier release gates. Record unresolved choices with a responsible owner; do not insert a mock proof or placeholder verifier that accepts success by default.

<a id="page-563"></a>

## Appendix P.11 / cryptographic resilience ownership

<sub>[PDF page 563](wwaa-master-specification-v5.6.pdf#page=563) · section key `agent_v54_partition`</sub>

Apply the new research, signing and channel contracts within the existing ten-module architecture.

| Owner | Implementation responsibility |
| --- | --- |
| CHARTER / suite registry | CORE-77–84 and DEC-183–196; exact source status, suite naming and prospective activation. Keep policy changes separate from external research claims. |
| SPINE / ORIGIN | Versioned advisories, original source bytes, authenticated enrollment evidence and historical assurance labels. No universal deprecation or account-control authority. |
| WWAP / BORDER / CLIENT | Typed suite negotiation, recipient-key admission, confidential objects, stateless session authentication, software-delivery assurance and explicit unsupported paths. |
| COMPUTE / signer service | Qualified custody, exclusive optional stateful allocation, anti-rollback, fresh incarnation fences, bounded verification and complete benchmark results. |
| VOUCH / COMMERCE / LOGISTICS | Preserve original operations, reserves, accepted royalties, physical capacity, care access, warranty claims and recovery across suite changes. |
| PER / ATTEST / EIGENVOUCH | Carry actual source-authentication and time/authority basis. A channel MAC or newly signed wrapper cannot establish old authorship, human identity or real-world execution. |
| HIA research repository | Update Chapter 35 public brief using the revised Chapter 36 selection and Chapter 38 assessment. Keep exact candidate/deployment labels and all prior copy-preservation rules. |

Implementers must map RCH/SIG/CHN and V54 fixtures to the existing owners, retain earlier CRY/FLW/MOD cases, and report every unresolved cryptographic composition or implementation choice. A proposal is not executable merely because its fields parse.

Appendices AY–BB supply evidence, signature, channel and combined fixtures. No new ledger, constitutional amendment, native-token requirement or unbounded proof service is created.

<a id="page-564"></a>

## Appendix P.12 / decay and hold ownership

<sub>[PDF page 564](wwaa-master-specification-v5.6.pdf#page=564) · section key `agent_v55_partition`</sub>

Implement the new accounting within the existing owners; do not create a second money ledger inside a client.

| Owner | Required work and dependencies |
| --- | --- |
| CHARTER / asset policy | CORE-85–94, DEC-197–214, profile versions, temporal/rate convention, precision horizon, exemption type and prospective migration. |
| VOUCH / VOUCH-COMMONS | IDX/HLD/CMS accounting, exact numerator ledger, private share reservations, public conversions, original-operation recovery and receipt-credit consumption. |
| WWAP / CLIENT broker | Typed quote and all-in approval; price versus carry versus fee; reserve through the actual authority, display every commitment and reject unsupported required semantics. |
| BORDER / COMMERCE | Exclusive seller lien and service admission; partial fulfillment, cancellation, refunds and fee waterfall with preserved prior obligations. |
| DISPUTE / LABOR / ATTEST | Funded extensions, fault allocation, warranty continuity and claims/runoff. Keep offer-capacity decay distinct from underlying currency decay. |
| COMMONS / HCE / CARE | Ownership and purpose restrictions; separate carry sponsor; outbound private funding; care continuity; no grant-funded manufactured fee credit or eligibility inference. |
| FORK / PARTITION / rail drivers | One issuer/asset index generation and allocation authority, bounded offline assumptions, idempotent cross-domain release and actual payment finality. |

Implementers must preserve prior CRY/FLW/MOD and all accepted asset rules. Use the Appendix BC examples as a reference, then map each specified fixture to the real implementation. Do not count a passing arithmetic model as a concurrency or solvency proof.

Appendices BC–BF hold the new sketches and fixtures. No universal demurrage rate, constitutional amendment, forced asset migration or real debit is created by this documentation.

[← Appendix O — Commerce and logistics contracts](appendix-o-commerce-and-logistics-contracts.md) · [Contents](README.md) · [Appendix Q — Rights contracts →](appendix-q-rights-contracts.md)
