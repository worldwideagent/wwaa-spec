# WWAA Master Specification v5.6 — Markdown edition

Engineering Draft 0.1 · 20 December 2026 · 748 pages

[Authoritative PDF](wwaa-master-specification-v5.6.pdf) · [Single-file Markdown](wwaa-master-specification-v5.6.md)

© 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

**Booking recovery.** Start with [Chapter 40](40-commerce-closure-and-replacement.md#page-723) for the rules governing a lost acknowledgement, payment reconciliation and replacement. The earlier commerce chapter starts on [page 286](22-commerce-and-merchant-evidence.md#page-286).

[Recovery checks and receipt schema](conformance/README.md) · [File checksums](SHA256SUMS) · [Previous public edition](../v5.3/README.md)

## Changes since the v5.3 public edition

- Chapter 38 covers revised assurance profiles and migration. Chapter 39 covers indexed balances, funded holds, restitution and fee credits.
- [Chapter 40](40-commerce-closure-and-replacement.md#page-723) defines when an uncertain purchase can be replaced. Its [crosswalk](40-commerce-closure-and-replacement.md#page-726) maps the earlier page references. Its [decision register](40-commerce-closure-and-replacement.md#page-729) adds DEC-215 through DEC-226.
- The update also revises the shared requirements, commerce, border recovery, mandates, pricing, funding, client portability and workflow tests. The public PDF omits private editorial materials and embedded source archives.

This is a proposed profile. The [broker exercise](40-commerce-closure-and-replacement.md#page-727) describes a specific earlier implementation. Availability of this edition makes no deployment claim for the SDK, the public protocol node or any payment provider.

## Reading the edition

Each PDF page has a `#page-N` anchor. Citations link to `#ref-N`. The Markdown preserves manuscript code before PDF line wrapping. Figures link to their PDF pages. Where a diagram includes selectable text, its labels follow the caption.

<a id="contents"></a>

## Table of contents

| Part | PDF pages |
| --- | --- |
| [Opening and orientation](00-opening-and-orientation.md) | [1–36](00-opening-and-orientation.md#page-1) |
| [Master v5.6 shared contracts](00-shared-contracts.md) | [37–94](00-shared-contracts.md#page-37) |
| [Chapter 1 — Concept and architecture](01-concept-and-architecture.md) | [95–99](01-concept-and-architecture.md#page-95) |
| [Chapter 2 — Memory and provenance](02-memory-and-provenance.md) | [100–105](02-memory-and-provenance.md#page-100) |
| [Chapter 3 — Origin evidence and attribution](03-origin-evidence-and-attribution.md) | [106–114](03-origin-evidence-and-attribution.md#page-106) |
| [Chapter 4 — Exchange and assurance](04-exchange-and-assurance.md) | [115–119](04-exchange-and-assurance.md#page-115) |
| [Chapter 5 — Publisher rights and use](05-publisher-rights-and-use.md) | [120–128](05-publisher-rights-and-use.md#page-120) |
| [Chapter 6 — Information scarcity and supply](06-information-scarcity-and-supply.md) | [129–137](06-information-scarcity-and-supply.md#page-129) |
| [Chapter 7 — Value and royalty clearing](07-value-and-royalty-clearing.md) | [138–143](07-value-and-royalty-clearing.md#page-138) |
| [Chapter 8 — Multilateral obligation clearing](08-multilateral-obligation-clearing.md) | [144–152](08-multilateral-obligation-clearing.md#page-144) |
| [Chapter 9 — Commons research profile](09-commons-research-profile.md) | [153–160](09-commons-research-profile.md#page-153) |
| [Chapter 10 — Human Continuity Endowment](10-human-continuity-endowment.md) | [161–169](10-human-continuity-endowment.md#page-161) |
| [Chapter 11 — Utilization and systemic economics](11-utilization-and-systemic-economics.md) | [170–180](11-utilization-and-systemic-economics.md#page-170) |
| [Chapter 12 — Sovereign enterprise enclaves](12-sovereign-enterprise-enclaves.md) | [181–188](12-sovereign-enterprise-enclaves.md#page-181) |
| [Chapter 13 — Border duties and recovery](13-border-duties-and-recovery.md) | [189–196](13-border-duties-and-recovery.md#page-189) |
| [Chapter 14 — Portable execution evidence](14-portable-execution-evidence.md) | [197–219](14-portable-execution-evidence.md#page-197) |
| [Chapter 15 — Economic models and examples](15-economic-models-and-examples.md) | [220–230](15-economic-models-and-examples.md#page-220) |
| [Chapter 16 — Pricing and abuse controls](16-pricing-and-abuse-controls.md) | [231–236](16-pricing-and-abuse-controls.md#page-231) |
| [Chapter 17 — Trust and outcome evidence](17-trust-and-outcome-evidence.md) | [237–247](17-trust-and-outcome-evidence.md#page-237) |
| [Chapter 18 — Finance evaluation profile](18-finance-evaluation-profile.md) | [248–254](18-finance-evaluation-profile.md#page-248) |
| [Chapter 19 — Multiple ledgers and compartments](19-multiple-ledgers-and-compartments.md) | [255–261](19-multiple-ledgers-and-compartments.md#page-255) |
| [Chapter 20 — Routing and discovery](20-routing-and-discovery.md) | [262–273](20-routing-and-discovery.md#page-262) |
| [Chapter 21 — Cooperative compute](21-cooperative-compute.md) | [274–285](21-cooperative-compute.md#page-274) |
| [Chapter 22 — Commerce and merchant evidence](22-commerce-and-merchant-evidence.md) | [286–296](22-commerce-and-merchant-evidence.md#page-286) |
| [Chapter 23 — Labor and physical execution](23-labor-and-physical-execution.md) | [297–306](23-labor-and-physical-execution.md#page-297) |
| [Chapter 24 — Care delivery and accountability](24-care-delivery-and-accountability.md) | [307–316](24-care-delivery-and-accountability.md#page-307) |
| [Chapter 25 — Eligibility and enduring support](25-eligibility-and-enduring-support.md) | [317–325](25-eligibility-and-enduring-support.md#page-317) |
| [Chapter 26 — Logistics and custody](26-logistics-and-custody.md) | [326–327](26-logistics-and-custody.md#page-326) |
| [Chapter 27 — Planetary stewardship and resources](27-planetary-stewardship-and-resources.md) | [328–340](27-planetary-stewardship-and-resources.md#page-328) |
| [Chapter 28 — WWAAA edge application](28-wwaaa-edge-application.md) | [341–350](28-wwaaa-edge-application.md#page-341) |
| [Chapter 29 — Voluntary adoption and transition](29-voluntary-adoption-and-transition.md) | [351–355](29-voluntary-adoption-and-transition.md#page-351) |
| [Chapter 30 — Technical execution](30-technical-execution.md) | [356–364](30-technical-execution.md#page-356) |
| [Chapter 31 — Lean Core and hyperscale work](31-lean-core-and-hyperscale-work.md) | [365–371](31-lean-core-and-hyperscale-work.md#page-365) |
| [Chapter 32 — Continuous mesh and STREETS](32-continuous-mesh-and-streets.md) | [372–399](32-continuous-mesh-and-streets.md#page-372) |
| [Chapter 33 — Scoped attestations and community policy](33-scoped-attestations-and-community-policy.md) | [400–419](33-scoped-attestations-and-community-policy.md#page-400) |
| [Chapter 34 — Fork conservation and inter-branch continuity](34-fork-conservation-and-inter-branch-continuity.md) | [420–442](34-fork-conservation-and-inter-branch-continuity.md#page-420) |
| [Chapter 35 — From a bounded workflow to the mesh](35-from-a-bounded-workflow-to-the-mesh.md) | [443–453](35-from-a-bounded-workflow-to-the-mesh.md#page-443) |
| [Chapter 36 — Post-quantum security and cryptographic continuity](36-post-quantum-security-and-cryptographic-continuity.md) | [454–467](36-post-quantum-security-and-cryptographic-continuity.md#page-454) |
| [Chapter 37 — Mathematical models and verification](37-mathematical-models-and-verification.md) | [468–475](37-mathematical-models-and-verification.md#page-468) |
| [Chapter 38 — Cryptanalytic resilience and v5.4 migration](38-cryptanalytic-resilience-and-v5-4-migration.md) | [476–492](38-cryptanalytic-resilience-and-v5-4-migration.md#page-476) |
| [Chapter 39 — Conserved decay and protected commitments](39-conserved-decay-and-protected-commitments.md) | [493–513](39-conserved-decay-and-protected-commitments.md#page-493) |
| [Appendices A–G — Concrete contracts](appendices-a-g-concrete-contracts.md) | [514–523](appendices-a-g-concrete-contracts.md#page-514) |
| [Appendix H — Routing implementation](appendix-h-routing-implementation.md) | [524–528](appendix-h-routing-implementation.md#page-524) |
| [Appendix I — WWAAA runtime profile](appendix-i-wwaaa-runtime-profile.md) | [529–530](appendix-i-wwaaa-runtime-profile.md#page-529) |
| [Appendix J — Commons and interoperability contracts](appendix-j-commons-and-interoperability-contracts.md) | [531–534](appendix-j-commons-and-interoperability-contracts.md#page-531) |
| [Appendix K — Compute contracts](appendix-k-compute-contracts.md) | [535–537](appendix-k-compute-contracts.md#page-535) |
| [Appendix L — Origin evidence contracts](appendix-l-origin-evidence-contracts.md) | [538–542](appendix-l-origin-evidence-contracts.md#page-538) |
| [Appendix M — Clearing contracts](appendix-m-clearing-contracts.md) | [543–546](appendix-m-clearing-contracts.md#page-543) |
| [Appendix N — Outcome-trust contracts](appendix-n-outcome-trust-contracts.md) | [547–548](appendix-n-outcome-trust-contracts.md#page-547) |
| [Appendix O — Commerce and logistics contracts](appendix-o-commerce-and-logistics-contracts.md) | [549–552](appendix-o-commerce-and-logistics-contracts.md#page-549) |
| [Appendix P — Implementation audit](appendix-p-implementation-audit.md) | [553–564](appendix-p-implementation-audit.md#page-553) |
| [Appendix Q — Rights contracts](appendix-q-rights-contracts.md) | [565–567](appendix-q-rights-contracts.md#page-565) |
| [Appendix R — Scarcity contracts](appendix-r-scarcity-contracts.md) | [568–570](appendix-r-scarcity-contracts.md#page-568) |
| [Appendix S — Financial-research contracts](appendix-s-financial-research-contracts.md) | [571–572](appendix-s-financial-research-contracts.md#page-571) |
| [Appendix T — Labor and physical execution contracts](appendix-t-labor-and-physical-execution-contracts.md) | [573–575](appendix-t-labor-and-physical-execution-contracts.md#page-573) |
| [Appendix U — Stewardship and resource contracts](appendix-u-stewardship-and-resource-contracts.md) | [576–578](appendix-u-stewardship-and-resource-contracts.md#page-576) |
| [Appendix V — Utilization and systemic-risk contracts](appendix-v-utilization-and-systemic-risk-contracts.md) | [579–581](appendix-v-utilization-and-systemic-risk-contracts.md#page-579) |
| [Appendix W — Voluntary migration contracts](appendix-w-voluntary-migration-contracts.md) | [582–584](appendix-w-voluntary-migration-contracts.md#page-582) |
| [Appendix X — Care delivery contracts](appendix-x-care-delivery-contracts.md) | [585–588](appendix-x-care-delivery-contracts.md#page-585) |
| [Appendix Y — Care eligibility and continuity contracts](appendix-y-care-eligibility-and-continuity-contracts.md) | [589–590](appendix-y-care-eligibility-and-continuity-contracts.md#page-589) |
| [Appendix Z — Human Continuity funding contracts](appendix-z-human-continuity-funding-contracts.md) | [591–592](appendix-z-human-continuity-funding-contracts.md#page-591) |
| [Appendix AA — Enclave policy contracts](appendix-aa-enclave-policy-contracts.md) | [593–595](appendix-aa-enclave-policy-contracts.md#page-593) |
| [Appendix AB — Border contracts](appendix-ab-border-contracts.md) | [596–597](appendix-ab-border-contracts.md#page-596) |
| [Appendix AC — Portable execution contracts](appendix-ac-portable-execution-contracts.md) | [598–600](appendix-ac-portable-execution-contracts.md#page-598) |
| [Appendix AD — Portable-receipt lifecycle](appendix-ad-portable-receipt-lifecycle.md) | [601–602](appendix-ad-portable-receipt-lifecycle.md#page-601) |
| [Appendix AE — ZK-PER verification and privacy](appendix-ae-zk-per-verification-and-privacy.md) | [603–604](appendix-ae-zk-per-verification-and-privacy.md#page-603) |
| [Appendix AF — Portable metrics and underwriting](appendix-af-portable-metrics-and-underwriting.md) | [605–606](appendix-af-portable-metrics-and-underwriting.md#page-605) |
| [Appendix AG — Portable receipt integration](appendix-ag-portable-receipt-integration.md) | [607](appendix-ag-portable-receipt-integration.md#page-607) |
| [Appendix AH — Network trust and infrastructure](appendix-ah-network-trust-and-infrastructure.md) | [608–609](appendix-ah-network-trust-and-infrastructure.md#page-608) |
| [Appendix AI — Client authority and portable state](appendix-ai-client-authority-and-portable-state.md) | [610–611](appendix-ai-client-authority-and-portable-state.md#page-610) |
| [Appendix AJ — Archive and partition contracts](appendix-aj-archive-and-partition-contracts.md) | [612–613](appendix-aj-archive-and-partition-contracts.md#page-612) |
| [Appendix AK — Completion and dispute contracts](appendix-ak-completion-and-dispute-contracts.md) | [614–615](appendix-ak-completion-and-dispute-contracts.md#page-614) |
| [Appendix AL — Continuous mesh integration](appendix-al-continuous-mesh-integration.md) | [616](appendix-al-continuous-mesh-integration.md#page-616) |
| [Appendix AM — Scoped attestation contracts](appendix-am-scoped-attestation-contracts.md) | [617–618](appendix-am-scoped-attestation-contracts.md#page-617) |
| [Appendix AN — Attestation privacy and admission](appendix-an-attestation-privacy-and-admission.md) | [619–620](appendix-an-attestation-privacy-and-admission.md#page-619) |
| [Appendix AO — Attestation warranty and fees](appendix-ao-attestation-warranty-and-fees.md) | [621–622](appendix-ao-attestation-warranty-and-fees.md#page-621) |
| [Appendix AP — Attestation integration](appendix-ap-attestation-integration.md) | [623](appendix-ap-attestation-integration.md#page-623) |
| [Appendix AQ — Fork conservation contracts](appendix-aq-fork-conservation-contracts.md) | [624–625](appendix-aq-fork-conservation-contracts.md#page-624) |
| [Appendix AR — Inter-branch exchange](appendix-ar-inter-branch-exchange.md) | [626–627](appendix-ar-inter-branch-exchange.md#page-626) |
| [Appendix AS — Physical and care continuity](appendix-as-physical-and-care-continuity.md) | [628–629](appendix-as-physical-and-care-continuity.md#page-628) |
| [Appendix AT — Fork integration](appendix-at-fork-integration.md) | [630](appendix-at-fork-integration.md#page-630) |
| [Appendix AU — Cryptographic profiles and fixtures](appendix-au-cryptographic-profiles-and-fixtures.md) | [631–633](appendix-au-cryptographic-profiles-and-fixtures.md#page-631) |
| [Appendix AV — Workflow contracts and website brief](appendix-av-workflow-contracts-and-website-brief.md) | [634–636](appendix-av-workflow-contracts-and-website-brief.md#page-634) |
| [Appendix AW — Models and proof obligations](appendix-aw-models-and-proof-obligations.md) | [637–638](appendix-aw-models-and-proof-obligations.md#page-637) |
| [Appendix AX — Integrated v5.3 assurance](appendix-ax-integrated-v5-3-assurance.md) | [639](appendix-ax-integrated-v5-3-assurance.md#page-639) |
| [Appendix AY — Cryptanalytic evidence and response](appendix-ay-cryptanalytic-evidence-and-response.md) | [640](appendix-ay-cryptanalytic-evidence-and-response.md#page-640) |
| [Appendix AZ — Confidential channel contracts](appendix-az-confidential-channel-contracts.md) | [641–642](appendix-az-confidential-channel-contracts.md#page-641) |
| [Appendix BA — Signing and device continuity](appendix-ba-signing-and-device-continuity.md) | [643–644](appendix-ba-signing-and-device-continuity.md#page-643) |
| [Appendix BB — Integrated resilience](appendix-bb-integrated-resilience.md) | [645](appendix-bb-integrated-resilience.md#page-645) |
| [Appendix BC — Index and conservation contracts](appendix-bc-index-and-conservation-contracts.md) | [646–647](appendix-bc-index-and-conservation-contracts.md#page-646) |
| [Appendix BD — Hold contracts and lifecycle](appendix-bd-hold-contracts-and-lifecycle.md) | [648–650](appendix-bd-hold-contracts-and-lifecycle.md#page-648) |
| [Appendix BE — Commons exemptions and fee credits](appendix-be-commons-exemptions-and-fee-credits.md) | [651–652](appendix-be-commons-exemptions-and-fee-credits.md#page-651) |
| [Appendix BF — Integrated decay fixtures](appendix-bf-integrated-decay-fixtures.md) | [653](appendix-bf-integrated-decay-fixtures.md#page-653) |
| [Reading reference and glossaries](glossary.md) | [654–668](glossary.md#page-654) |
| [Reference register](references.md) | [669–722](references.md#page-669) |
| [Chapter 40 — Commerce closure and replacement](40-commerce-closure-and-replacement.md) | [723–748](40-commerce-closure-and-replacement.md#page-723) |

### Chapter 40 page index

- [723 · 40 / When can a guest book again?](40-commerce-closure-and-replacement.md#page-723)
- [724 · An empty lookup can be accurate](40-commerce-closure-and-replacement.md#page-724)
- [725 · What the public draft establishes](40-commerce-closure-and-replacement.md#page-725)
- [726 · Reading the earlier requirements](40-commerce-closure-and-replacement.md#page-726)
- [727 · Reproducing the broker decision](40-commerce-closure-and-replacement.md#page-727)
- [728 · The closure contract](40-commerce-closure-and-replacement.md#page-728)
- [729 · Reconciliation / intent and execution](40-commerce-closure-and-replacement.md#page-729)
- [730 · Reconciliation / release and rebooking](40-commerce-closure-and-replacement.md#page-730)
- [731 · WWAP-COMMERCE-CLOSE/1.0](40-commerce-closure-and-replacement.md#page-731)
- [732 · Before signing and after a lost reply](40-commerce-closure-and-replacement.md#page-732)
- [733 · Close before the first arrival](40-commerce-closure-and-replacement.md#page-733)
- [734 · Every execution path must agree](40-commerce-closure-and-replacement.md#page-734)
- [735 · Close the payment path separately](40-commerce-closure-and-replacement.md#page-735)
- [736 · Only one replacement may proceed](40-commerce-closure-and-replacement.md#page-736)
- [737 · What travels with the signer](40-commerce-closure-and-replacement.md#page-737)
- [738 · What to do when an owner is silent](40-commerce-closure-and-replacement.md#page-738)
- [739 · The owner receipt](40-commerce-closure-and-replacement.md#page-739)
- [740 · Read the disposition before the reason](40-commerce-closure-and-replacement.md#page-740)
- [741 · Example / no booking number exists](40-commerce-closure-and-replacement.md#page-741)
- [742 · From receipts to a new authorization](40-commerce-closure-and-replacement.md#page-742)
- [743 · A ten-unit budget, four outcomes](40-commerce-closure-and-replacement.md#page-743)
- [744 · Acceptance tests / ordering and timing](40-commerce-closure-and-replacement.md#page-744)
- [745 · Acceptance tests / money and custody](40-commerce-closure-and-replacement.md#page-745)
- [746 · Checking the decision under reordering](40-commerce-closure-and-replacement.md#page-746)
- [747 · Adoption and release criteria](40-commerce-closure-and-replacement.md#page-747)
- [748 · Sources / recovery and implementation](40-commerce-closure-and-replacement.md#page-748)
