# Manuscript baseline before the composition proposal

Checked 21 December 2026 against public tree `af4baeabf8513842edb4bbfb9ea3acb21a863a7b`.
Every one of the 111 entries in the [v5.6 manifest](../v5.6/SHA256SUMS)
matched its file. The manifest itself has SHA-256
`7f55d1a92a8c58512b5c8cc9f171874b2a2d61f4af1728a02fb709ba231e87a7`.
The [authoritative PDF](../v5.6/wwaa-master-specification-v5.6.pdf) has
748 pages. Each has a unique stable key and historical Markdown anchor.
This inventory checks the public sources. It makes no finding about a deployment.

## Authority and collisions

The [contribution policy](../../CONTRIBUTING.md) reserves incorporation for
the publisher. The original editable manuscript and its build system are
absent. The public conversion utility targets v5.3. The root version table
includes v5.6 even though the document index still stops at v5.3. Work from the
v5.6 release and preserve both published directories. A composite reading copy
requires publisher review and regeneration before it can become authoritative.

The reading contract on [p. 37](../v5.6/00-shared-contracts.md#page-37)
distinguishes publication labels from versioned wire profiles and applies
BCP 14 to identified proposed requirements. No general patch-version rule
was found in the public contribution or reading contracts. Treat v5.6.1 as
a proposed publication label. Negotiate any additional reliance explicitly.
Preserve accepted grants, terms, liabilities, signed bytes and pending work.
The last allocated numbers are CORE-100, DEC-226 and CLS-T16. No published
CORE-COMPOSITION, CORE-101, DEC-227 through DEC-230 or CLS-T17 was found.

## Baseline matrix

Page numbers and section keys below refer to the unmodified public edition.
A gap is a question for the proposed implementation audit. It does not cancel
an existing obligation.

| Transition or boundary | Existing authority and protection | Gap to resolve or test |
|---|---|---|
| Claim to operate, pp. 37–39, master_charter, master_ownership, master_profiles | One contract owner per meaning. P0–P4 negotiate capabilities independently. | Require the supported combination, each relying assumption and its current evidence. Avoid a new global authority. |
| Dispatch and replay, pp. 42, 51, 93, CORE-07, CORE-09, CORE-10, CORE-12 | Local atomicity, durable intent, separate decisions and protected earlier claims. | Trace a mixed operation through failures at its actual commit and recovery points. |
| Admission, pp. 102 and 105, promotion, withdrawal | Distinct promotion and downstream repair. | Order retraction with admission and later use. Test missing history, restart, replay and stale backup. |
| Economic rights, pp. 120–180 and 231–247 | Rights, capacity, price, use, settlement, reputation and recovery have separate owners. | Show that no evidence substitution or repeated event changes another obligation. |
| Border and portable evidence, pp. 181–219 | Scoped exports and reconciliation on uncertainty. | Test revocation, local retention and partitioned recovery without creating a new external effect. |
| Merchant and physical actions, pp. 286–340 | Terms, fulfilment, payment and custody have distinct effects. | Audit physical handoff, stale reservations and unperformed work separately. |
| Clients, pp. 341–399, CLI-001 to CLI-024 | Broker separation, accepted terms and exit evidence. | Revalidate current ability to act after transfer. A snapshot does not grant a writer lease. |
| Optional capabilities, Chapters 33–35 and Appendices AM–AT | Scoped claims, fork conservation and bounded workflows. | Check exclusivity, old writer fencing and recovery through activation, handoff and merge. |
| Assurance, Chapters 36–38 and Appendices AU–BB | Scope and versions constrain qualification. | Component verification or a finite trace alone cannot qualify actual dependencies, operators or recovery. |
| Indexed backing, Chapter 39 and Appendices BC–BF | Protected claims, carry and restitution have separate backing. | Exercise horizon exhaustion, frozen exposure, bounded remedy and credit reuse under replay. |
| CORE-95–100, DEC-215–220, CLS-001–012, pp. 728–734 | Original identity, durable non-use, no automatic release on absence, owner serialization. | Identify the last effective writer on each path, including delegated children and aliases. |
| DEC-221–224, CLS-013–018, pp. 730, 735–736 | All owners, distinct money state, one successor and funded exposure. | Race charge and void independently of inventory. Race two clients when both can afford a successor and when both stays are free. |
| DEC-225–226, CLS-019–024, pp. 730, 737–738 | One writer, conflict handling, remedies and shared ordering. | Preserve contradictions across generations. Verify action before dispatch and again at the owner. |
| CLS-025–030, pp. 739–742 | Binding, complete evidence, semantics and response integrity. | Test a valid signature carrying insufficient authority, missing children, stale epochs and contradictory histories. |
| CLS-T01–T16, pp. 744–747 | Existing examples, structural checks and constrained model. | Keep their IDs and scope. Add one interacting recovery family covering all four independent commit domains. |
| Implementation sign-off, Appendix P and integrated assurance appendices | Existing handoff, dependency map and release gates. | Record positive, adverse, restart and recovery evidence for each claim. Block affected releases until independent human review. |

## Wording review

- Pages 155 and 503 use “exactly once” for retirement or allocation. Each
  concerns the corresponding owner's durable disposition. A transport can
  duplicate a message even when the economic posting is unique.
- DEC-142 on p. 72 and the HTTP discussion on p. 192 already bound atomicity
  and retries. Keep their restrictions on work spanning multiple authorities.
- The display states on p. 349 and printed deadlines on pp. 732–738 never
  resolve unknown effects by themselves. Distinguish local expiry from the
  owner's enforced closure.
- The earlier broker exercise on p. 727 and constrained exploration on p. 746
  are historical evidence for those specific workloads. Do not extrapolate
  either result to an adapter or a mixed deployment.

## Public source inventory

This index records the exact chapter boundaries and key range before editing.

| Original source | Pages | First and last section key |
|---|---|---|
| [Opening and orientation](../v5.6/00-opening-and-orientation.md) | 1–36 | `cover` … `summary` |
| [Master v5.6 shared contracts](../v5.6/00-shared-contracts.md) | 37–94 | `master_charter` … `edge_picture` |
| [Chapter 1 — Concept and architecture](../v5.6/01-concept-and-architecture.md) | 95–99 | `problem` … `scope` |
| [Chapter 2 — Memory and provenance](../v5.6/02-memory-and-provenance.md) | 100–105 | `memory` … `withdrawal` |
| [Chapter 3 — Origin evidence and attribution](../v5.6/03-origin-evidence-and-attribution.md) | 106–114 | `origin_overview` … `origin_example` |
| [Chapter 4 — Exchange and assurance](../v5.6/04-exchange-and-assurance.md) | 115–119 | `wire_flow` … `commitments` |
| [Chapter 5 — Publisher rights and use](../v5.6/05-publisher-rights-and-use.md) | 120–128 | `rights_scope` … `rights_execution` |
| [Chapter 6 — Information scarcity and supply](../v5.6/06-information-scarcity-and-supply.md) | 129–137 | `scarcity_scope` … `scarcity_build` |
| [Chapter 7 — Value and royalty clearing](../v5.6/07-value-and-royalty-clearing.md) | 138–143 | `clearing` … `economics` |
| [Chapter 8 — Multilateral obligation clearing](../v5.6/08-multilateral-obligation-clearing.md) | 144–152 | `clear_scope` … `clear_execution` |
| [Chapter 9 — Commons research profile](../v5.6/09-commons-research-profile.md) | 153–160 | `commons_balance` … `commons_gates` |
| [Chapter 10 — Human Continuity Endowment](../v5.6/10-human-continuity-endowment.md) | 161–169 | `hce_scope` … `hce_execution` |
| [Chapter 11 — Utilization and systemic economics](../v5.6/11-utilization-and-systemic-economics.md) | 170–180 | `systemic_scope` … `systemic_release` |
| [Chapter 12 — Sovereign enterprise enclaves](../v5.6/12-sovereign-enterprise-enclaves.md) | 181–188 | `enclave_scope` … `enclave_adoption` |
| [Chapter 13 — Border duties and recovery](../v5.6/13-border-duties-and-recovery.md) | 189–196 | `border_scope` … `border_release` |
| [Chapter 14 — Portable execution evidence](../v5.6/14-portable-execution-evidence.md) | 197–219 | `execution_scope` … `per_unified_ecosystem` |
| [Chapter 15 — Economic models and examples](../v5.6/15-economic-models-and-examples.md) | 220–230 | `model_precedents` … `model_experiments` |
| [Chapter 16 — Pricing and abuse controls](../v5.6/16-pricing-and-abuse-controls.md) | 231–236 | `pricing` … `abuse` |
| [Chapter 17 — Trust and outcome evidence](../v5.6/17-trust-and-outcome-evidence.md) | 237–247 | `vouch_admission` … `consensus_remedies` |
| [Chapter 18 — Finance evaluation profile](../v5.6/18-finance-evaluation-profile.md) | 248–254 | `finance_scope` … `finance_trust` |
| [Chapter 19 — Multiple ledgers and compartments](../v5.6/19-multiple-ledgers-and-compartments.md) | 255–261 | `weigh` … `passports` |
| [Chapter 20 — Routing and discovery](../v5.6/20-routing-and-discovery.md) | 262–273 | `route_overview` … `route_release` |
| [Chapter 21 — Cooperative compute](../v5.6/21-cooperative-compute.md) | 274–285 | `compute_scope` … `coop_governance` |
| [Chapter 22 — Commerce and merchant evidence](../v5.6/22-commerce-and-merchant-evidence.md) | 286–296 | `commerce_scope` … `commerce_execution` |
| [Chapter 23 — Labor and physical execution](../v5.6/23-labor-and-physical-execution.md) | 297–306 | `labor_scope` … `labor_execution` |
| [Chapter 24 — Care delivery and accountability](../v5.6/24-care-delivery-and-accountability.md) | 307–316 | `care_scope` … `care_release` |
| [Chapter 25 — Eligibility and enduring support](../v5.6/25-eligibility-and-enduring-support.md) | 317–325 | `continuity_scope` … `continuity_execution` |
| [Chapter 26 — Logistics and custody](../v5.6/26-logistics-and-custody.md) | 326–327 | `logistics_plan` … `logistics_custody` |
| [Chapter 27 — Planetary stewardship and resources](../v5.6/27-planetary-stewardship-and-resources.md) | 328–340 | `ecology_scope` … `ecology_execution` |
| [Chapter 28 — WWAAA edge application](../v5.6/28-wwaaa-edge-application.md) | 341–350 | `edge_product` … `edge_lifecycle` |
| [Chapter 29 — Voluntary adoption and transition](../v5.6/29-voluntary-adoption-and-transition.md) | 351–355 | `migration_scope` … `migration_pilot` |
| [Chapter 30 — Technical execution](../v5.6/30-technical-execution.md) | 356–364 | `deployment` … `decisions` |
| [Chapter 31 — Lean Core and hyperscale work](../v5.6/31-lean-core-and-hyperscale-work.md) | 365–371 | `lean_comparison` … `scale_benchmarks` |
| [Chapter 32 — Continuous mesh and STREETS](../v5.6/32-continuous-mesh-and-streets.md) | 372–399 | `streets_scope` … `streets_release` |
| [Chapter 33 — Scoped attestations and community policy](../v5.6/33-scoped-attestations-and-community-policy.md) | 400–419 | `attest_ecosystem_scope` … `attest_release` |
| [Chapter 34 — Fork conservation and inter-branch continuity](../v5.6/34-fork-conservation-and-inter-branch-continuity.md) | 420–442 | `fork_ecosystem_scope` … `fork_release` |
| [Chapter 35 — From a bounded workflow to the mesh](../v5.6/35-from-a-bounded-workflow-to-the-mesh.md) | 443–453 | `hia_scope` … `hia_release_path` |
| [Chapter 36 — Post-quantum security and cryptographic continuity](../v5.6/36-post-quantum-security-and-cryptographic-continuity.md) | 454–467 | `pq_crypto_scope` … `pq_crypto_sources` |
| [Chapter 37 — Mathematical models and verification](../v5.6/37-mathematical-models-and-verification.md) | 468–475 | `pq_models_scope` … `v53_release` |
| [Chapter 38 — Cryptanalytic resilience and v5.4 migration](../v5.6/38-cryptanalytic-resilience-and-v5-4-migration.md) | 476–492 | `v54_research_scope` … `v54_migration` |
| [Chapter 39 — Conserved decay and protected commitments](../v5.6/39-conserved-decay-and-protected-commitments.md) | 493–513 | `v55_protected_path` … `v55_release` |
| [Appendices A–G — Concrete contracts](../v5.6/appendices-a-g-concrete-contracts.md) | 514–523 | `manifest` … `errors` |
| [Appendix H — Routing implementation](../v5.6/appendix-h-routing-implementation.md) | 524–528 | `route_envelope` … `route_algorithm` |
| [Appendix I — WWAAA runtime profile](../v5.6/appendix-i-wwaaa-runtime-profile.md) | 529–530 | `edge_config` … `edge_algorithm` |
| [Appendix J — Commons and interoperability contracts](../v5.6/appendix-j-commons-and-interoperability-contracts.md) | 531–534 | `commons_records` … `model_reproduction` |
| [Appendix K — Compute contracts](../v5.6/appendix-k-compute-contracts.md) | 535–537 | `compute_wire` … `compute_config` |
| [Appendix L — Origin evidence contracts](../v5.6/appendix-l-origin-evidence-contracts.md) | 538–542 | `origin_contract` … `origin_capture` |
| [Appendix M — Clearing contracts](../v5.6/appendix-m-clearing-contracts.md) | 543–546 | `clear_wire` … `clear_fixtures` |
| [Appendix N — Outcome-trust contracts](../v5.6/appendix-n-outcome-trust-contracts.md) | 547–548 | `consensus_records` … `consensus_fixtures` |
| [Appendix O — Commerce and logistics contracts](../v5.6/appendix-o-commerce-and-logistics-contracts.md) | 549–552 | `commerce_contracts` … `commerce_service_contracts` |
| [Appendix P — Implementation audit](../v5.6/appendix-p-implementation-audit.md) | 553–564 | `agent_handoff` … `agent_v55_partition` |
| [Appendix Q — Rights contracts](../v5.6/appendix-q-rights-contracts.md) | 565–567 | `rights_contracts` … `rights_fixtures` |
| [Appendix R — Scarcity contracts](../v5.6/appendix-r-scarcity-contracts.md) | 568–570 | `scarcity_wire` … `scarcity_fixtures` |
| [Appendix S — Financial-research contracts](../v5.6/appendix-s-financial-research-contracts.md) | 571–572 | `finance_records` … `finance_fixtures` |
| [Appendix T — Labor and physical execution contracts](../v5.6/appendix-t-labor-and-physical-execution-contracts.md) | 573–575 | `labor_contracts` … `labor_fixtures` |
| [Appendix U — Stewardship and resource contracts](../v5.6/appendix-u-stewardship-and-resource-contracts.md) | 576–578 | `ecology_records` … `ecology_fixtures` |
| [Appendix V — Utilization and systemic-risk contracts](../v5.6/appendix-v-utilization-and-systemic-risk-contracts.md) | 579–581 | `systemic_records` … `systemic_fixtures` |
| [Appendix W — Voluntary migration contracts](../v5.6/appendix-w-voluntary-migration-contracts.md) | 582–584 | `migration_contracts` … `migration_workflow` |
| [Appendix X — Care delivery contracts](../v5.6/appendix-x-care-delivery-contracts.md) | 585–588 | `care_contracts` … `care_authority_flow` |
| [Appendix Y — Care eligibility and continuity contracts](../v5.6/appendix-y-care-eligibility-and-continuity-contracts.md) | 589–590 | `continuity_records` … `continuity_fixtures` |
| [Appendix Z — Human Continuity funding contracts](../v5.6/appendix-z-human-continuity-funding-contracts.md) | 591–592 | `hce_records` … `hce_fixtures` |
| [Appendix AA — Enclave policy contracts](../v5.6/appendix-aa-enclave-policy-contracts.md) | 593–595 | `enclave_records` … `enclave_boundary_flow` |
| [Appendix AB — Border contracts](../v5.6/appendix-ab-border-contracts.md) | 596–597 | `border_records` … `border_atomicity` |
| [Appendix AC — Portable execution contracts](../v5.6/appendix-ac-portable-execution-contracts.md) | 598–600 | `execution_records` … `execution_fixtures` |
| [Appendix AD — Portable-receipt lifecycle](../v5.6/appendix-ad-portable-receipt-lifecycle.md) | 601–602 | `per_epoch_records` … `per_witness_atomicity` |
| [Appendix AE — ZK-PER verification and privacy](../v5.6/appendix-ae-zk-per-verification-and-privacy.md) | 603–604 | `per_relation_contract` … `per_privacy_fixtures` |
| [Appendix AF — Portable metrics and underwriting](../v5.6/appendix-af-portable-metrics-and-underwriting.md) | 605–606 | `per_metric_records` … `per_metric_fixtures` |
| [Appendix AG — Portable receipt integration](../v5.6/appendix-ag-portable-receipt-integration.md) | 607–607 | `per_lifecycle_flow` … `per_lifecycle_flow` |
| [Appendix AH — Network trust and infrastructure](../v5.6/appendix-ah-network-trust-and-infrastructure.md) | 608–609 | `net_records` … `net_fixtures` |
| [Appendix AI — Client authority and portable state](../v5.6/appendix-ai-client-authority-and-portable-state.md) | 610–611 | `client_action_records` … `client_exit_fixtures` |
| [Appendix AJ — Archive and partition contracts](../v5.6/appendix-aj-archive-and-partition-contracts.md) | 612–613 | `streets_archive_records` … `streets_partition_records` |
| [Appendix AK — Completion and dispute contracts](../v5.6/appendix-ak-completion-and-dispute-contracts.md) | 614–615 | `streets_dispute_records` … `streets_dispute_ballots` |
| [Appendix AL — Continuous mesh integration](../v5.6/appendix-al-continuous-mesh-integration.md) | 616–616 | `streets_integration_fixtures` … `streets_integration_fixtures` |
| [Appendix AM — Scoped attestation contracts](../v5.6/appendix-am-scoped-attestation-contracts.md) | 617–618 | `attest_records` … `attest_fixtures` |
| [Appendix AN — Attestation privacy and admission](../v5.6/appendix-an-attestation-privacy-and-admission.md) | 619–620 | `attest_privacy_records` … `attest_privacy_fixtures` |
| [Appendix AO — Attestation warranty and fees](../v5.6/appendix-ao-attestation-warranty-and-fees.md) | 621–622 | `attest_warranty_records` … `attest_warranty_fixtures` |
| [Appendix AP — Attestation integration](../v5.6/appendix-ap-attestation-integration.md) | 623–623 | `attest_cross_fixtures` … `attest_cross_fixtures` |
| [Appendix AQ — Fork conservation contracts](../v5.6/appendix-aq-fork-conservation-contracts.md) | 624–625 | `fork_allocation_records` … `fork_conservation_fixtures` |
| [Appendix AR — Inter-branch exchange](../v5.6/appendix-ar-inter-branch-exchange.md) | 626–627 | `fork_ibc_records` … `fork_ibc_fixtures` |
| [Appendix AS — Physical and care continuity](../v5.6/appendix-as-physical-and-care-continuity.md) | 628–629 | `fork_continuity_records` … `fork_continuity_fixtures` |
| [Appendix AT — Fork integration](../v5.6/appendix-at-fork-integration.md) | 630–630 | `fork_cross_fixtures` … `fork_cross_fixtures` |
| [Appendix AU — Cryptographic profiles and fixtures](../v5.6/appendix-au-cryptographic-profiles-and-fixtures.md) | 631–633 | `pq_crypto_records` … `pq_crypto_fixtures_b` |
| [Appendix AV — Workflow contracts and website brief](../v5.6/appendix-av-workflow-contracts-and-website-brief.md) | 634–636 | `hia_records` … `hia_site_agent_brief` |
| [Appendix AW — Models and proof obligations](../v5.6/appendix-aw-models-and-proof-obligations.md) | 637–638 | `pq_models_records` … `pq_models_fixtures` |
| [Appendix AX — Integrated v5.3 assurance](../v5.6/appendix-ax-integrated-v5-3-assurance.md) | 639–639 | `v53_cross_fixtures` … `v53_cross_fixtures` |
| [Appendix AY — Cryptanalytic evidence and response](../v5.6/appendix-ay-cryptanalytic-evidence-and-response.md) | 640–640 | `v54_research_fixtures` … `v54_research_fixtures` |
| [Appendix AZ — Confidential channel contracts](../v5.6/appendix-az-confidential-channel-contracts.md) | 641–642 | `v54_channel_records` … `v54_channel_fixtures` |
| [Appendix BA — Signing and device continuity](../v5.6/appendix-ba-signing-and-device-continuity.md) | 643–644 | `v54_signing_records` … `v54_signing_fixtures` |
| [Appendix BB — Integrated resilience](../v5.6/appendix-bb-integrated-resilience.md) | 645–645 | `v54_cross_fixtures` … `v54_cross_fixtures` |
| [Appendix BC — Index and conservation contracts](../v5.6/appendix-bc-index-and-conservation-contracts.md) | 646–647 | `v55_index_records` … `v55_index_fixtures` |
| [Appendix BD — Hold contracts and lifecycle](../v5.6/appendix-bd-hold-contracts-and-lifecycle.md) | 648–650 | `v55_hold_records` … `v55_hold_fixtures` |
| [Appendix BE — Commons exemptions and fee credits](../v5.6/appendix-be-commons-exemptions-and-fee-credits.md) | 651–652 | `v55_commons_records` … `v55_commons_fixtures` |
| [Appendix BF — Integrated decay fixtures](../v5.6/appendix-bf-integrated-decay-fixtures.md) | 653–653 | `v55_cross_fixtures` … `v55_cross_fixtures` |
| [Reading reference and glossaries](../v5.6/glossary.md) | 654–668 | `glossary` … `glossary_master` |
| [Reference register](../v5.6/references.md) | 669–722 | `refs_1` … `refs_54` |
| [Chapter 40 — Commerce closure and replacement](../v5.6/40-commerce-closure-and-replacement.md) | 723–748 | `close_start` … `close_sources` |
