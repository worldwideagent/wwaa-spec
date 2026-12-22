# Composition coverage

All 748 baseline pages, 40 chapters, 58 appendices and 10 charter owners are indexed. Of 1013 numbered requirement candidates, 89 have direct challenge links. The other 924 have family routing only. The [trace index](REQUIREMENTS.md) distinguishes 7 fixture-only keys and all 226 prior decisions.

Public static analysis flagged 2386 function locations. The reviewed register lists 28 interactions and 401 directed resource links. 21 narrow subsets have a local result. 7 have finite models only and lack adapters. 0 have neither result. See [the 20 new model checks](BOUNDARIES.md) for prefix counts and omitted checks. Zero production combinations are qualified. No completeness claim follows from source scanning.

| Earliest bundle or scope | Local subset | Model only | Neither | Total |
|---|---:|---:|---:|---:|
| P0 | 4 | 0 | 0 | 4 |
| P1 | 11 | 3 | 0 | 14 |
| P2 | 2 | 1 | 0 | 3 |
| P3 | 4 | 1 | 0 | 5 |
| P4 | 0 | 2 | 0 | 2 |
| critical | 16 | 6 | 0 | 22 |
| high | 5 | 1 | 0 | 6 |
| v5.6.1 composition retained in v5.6.2 review on v5.6 | 21 | 7 | 0 | 28 |
| local-subset | 21 | 0 | 0 | 21 |
| no-adapter | 0 | 7 | 0 | 7 |

## Challenges and limits

| Interaction | Direct clauses | Authority and commit | Adverse result to prevent | Recovery | Evidence and residual limits |
|---|---|---|---|---|---|
| CMP-COMMERCE-001 | CORE-09, CORE-95, CORE-96, CORE-97, CORE-98, CORE-99, CORE-100, CLS-018, CORE-101 | order, inventory, payment, choice_writer · Serialize capture or fence at payment slot, commit adjustments, successor and outbox under generation check, recheck before sending | Two paid or free successors or a later capture after a definitive void | Keep original exposure, retain conflicting reports and reconcile the missing owner | local-pass · Three local owners, one authoritative budget, no independently executable downstream. Historical credits rechecked at cutover. Live decision time requires a trusted clock. |
| CMP-SPINE-001 | CORE-02, CORE-03, CORE-101 | adjudicator, indexer · Lock writer, compare head and parents, append decision with cascading invalidation | Withdrawing A1 before promotion leaves B1 current after stale projection restore | Retain history, mark stale projection uncertain, replay contiguous events and promote corrected source | local-pass · One tenant and trusted writer file, restoration of index only. No authority rollback or cross-owner merge. |
| CMP-ROYALTY-001 | CORE-19, CORE-20, CORE-25, SYS-001, CORE-101 | rights_owner, utilization_meter · Pin the use graph and issue a unique allocation for earned shares | Shared parent counted twice or revocation erases an earned payable | Quarantine cyclic use, deduplicate ancestors and settle accepted use only | local-pass · Fixed tariff. Shared DAG and supersession during use have model evidence only. |
| CMP-RIGHTS-001 | CORE-12, CORE-47, RGT-001, SCA-001, CORE-101 | publisher, grant_issuer · Consume seat with grant and exact accepted quote | Cached answer or quote replay obtains another seat after revocation | Preserve prior issued right, deny new delivery until terms and supply revalidated | local-pass · Local consent only. No racing last-seat adapter or remote publisher. |
| CMP-ROUTE-001 | CORE-01, CORE-50, CORE-73, NET-001, CORE-101 | route_observer, destination · Recheck the endpoint before sending. At receipt check channel, audience, domain, active writer and policy before consuming the nonce | New endpoint inherits cross-tenant sponsored request or disclosure | Keep local results, isolate cache by tenant and request fresh consent | local-pass · Separate local send and receive tests with simulated ledger status. No live federation, per-account inclusion proof, NANDA, MCP or A2A. |
| CMP-WORKFLOW-001 | CORE-45, CORE-72, FLW-001, CORE-101 | principal, privileged_broker · Check authorized spend, rights and disclosure at each tool launch and fallback | Model output or verifier silently upgrades a rejected intent | Retain draft, refuse side effect, ask operator for scoped approval | local-pass · Local drafted proposals and synthetic peer. No live workflow or model gateway. |
| CMP-COMPUTE-001 | CORE-04, CORE-09, CORE-101 | scheduler, worker, verifier · Fence old worker and meter only verified units at acceptance | Cancelled job or partial stream pays a late reassigned worker twice | Freeze disputed units, preserve prior work and reconcile job ID | local-pass · Synthetic scheduler and payout. No live cancellation, metering or egress authority. |
| CMP-CLEAR-001 | CORE-07, CLR-001, DSP-001, CORE-101 | obligation_owner, clearing_operator · Reserve obligation before external prepare and settle each event once | Retry spends a prepared debt or rounds away residual funding | Keep prepared principal locked, reconcile per-asset postings and adjudicate disputed residue | local-pass · Caller binds obligations and authorizes actions. No external prepare, multi-asset netting or cross-book commit. |
| CMP-HOLD-001 | CORE-85, CORE-86, CORE-88, CORE-89, CORE-92, CORE-94, IDX-001, HLD-001, CMS-001, CORE-101 | asset_issuer, lien_holder · Bind integer lots and fee intervals at accrual and continuation | Index migration privately shelters shares or reuses a fee lot | Record coverage breach, retain senior claim and seek independently funded continuation | local-pass · Local funding observer. No independent liens, extension market or complete share-time and fee allocation. |
| CMP-TRUST-001 | CORE-11, CORE-19, TRU-001, FEV-001, CORE-101 | observer, evaluator · Deduplicate aliases, collateral and cycles before applying scoped ranking | Sponsored loop becomes adjudication, payout or additional collateral | Exclude linked outcomes, retain origin and escalate to independent authority | local-pass · Observer supplies canonical identity and policy. No calibrated forecasts, adjudication or trading authority. |
| CMP-BORDER-001 | CORE-34, ENCL-001, BDR-001, CORE-101 | enterprise, external_creditor · Carry public payable through export, netting and insolvency | Changing employer erases upstream liability or discloses private graph | Keep external reserve intact and disclose only authorized settlement proof | local-pass · Local policy rotation and signed settlement only. No enterprise exit, insolvency operator or independent settlement. |
| CMP-EXIT-001 | CORE-46, CORE-74, EXP-001, PER-001, CORE-101 | issuer, archive_custodian · Pin export scope and verify bytes before granting reliance | Expired grant or missing replica is reported as a valid current right | Preserve receipt, stop disclosure and obtain another authorized copy | local-pass · Synthetic public export and optional exact block comparison. No complete history, independent witness service or private disclosure adapter. |
| CMP-ATTEST-001 | CORE-53, CORE-54, CORE-55, CORE-57, ATT-001, PRV-001, BND-001, CORE-101 | credential_issuer, warranty_reviewer · Separate grant admission from event, fault and claim determinations | Renewal erases accrued liability or extends expired signer cover | Withhold fresh reliance, preserve timely claim and limit disclosure | model-pass · No independent credential or warranty operator. Unlinkability not evaluated. |
| CMP-CLIENT-001 | CORE-48, CORE-51, CLI-001, CORE-101 | client_writer, delegate · Resolve delegate use and fence the prior writer before new spend | Copied journal restores a previously used right | Keep conflicting branches, reconcile offline slots and activate only provably free authority | local-pass · Caller supplies final writer lease checks. No distributed lease authority. |
| CMP-BRANCH-001 | CORE-60, CORE-61, CORE-62, FRK-001, IBC-001, CORE-101 | source_branch, destination_branch · Consume the exact transfer identity once under both branch contexts | A proof of absence frees a claim that another branch can still spend | Retain source lock, preserve branches and await definitive destination evidence | model-pass · No cross-branch redemption or compartment provider. |
| CMP-CUSTODY-001 | CORE-24, LOG-001, RLK-001, CORE-101 | carrier, condition_reviewer · Record authorized handoff independently of adjudication and refund | Offline duplicate handoff settles late damage claim | Preserve both claims, stop dependent release, request authorized inspection | model-pass · No physical carrier or condition authority. |
| CMP-PHYSICAL-001 | CORE-23, CORE-64, LAB-001, CORE-101 | installer, usage_meter · Advance installation epoch while retaining the prior warranty and accrued use | Superseded installation accrues usage or loses its valid claim | Pin old meter evidence, stop old accrual, adjudicate survives replacement | model-pass · No physical worker or PoPE verifier. |
| CMP-CARE-001 | CORE-27, CORE-28, CORE-29, CORE-30, CARE-001, ELG-001, HCE-001, CORE-101 | eligibility_officer, dispatcher, disburser · Pay one authorized unit while preserving assisted continuity | Appeal, substitution or duplicate receipt creates a second payment or abandons support | Protect case data and open assisted funding review for new units | model-pass · Synthetic cases only. No care provider, eligibility authority or endowment adapter. |
| CMP-STEWARDSHIP-001 | CORE-23, CORE-24, ECO-001, CORE-101 | lot_custodian, independent_reviewer · Consume split inputs once and retain lien lineage through recovery | Sensor anomaly transfers liability or duplicates recovered mass | Preserve lots and claims, quarantine discrepancy, require authorized review | model-pass · No material custody, sensor or recovery-bond operator. |
| CMP-ARCHIVE-001 | CORE-46, CORE-49, RES-001, DSP-001, CORE-101 | archive_operator, appeal_panel · Reserve evidence and adjustment identity across replica loss | Missing evidence becomes affirmation or repeated appeal pays twice | Record unavailable evidence, recover a permitted replica and resume authorized remedy | model-pass · No independent appeal panel or archival continuity service. |
| CMP-IDENTITY-001 | CORE-66, CORE-71, CORE-83, SIG-001, CHN-001, CRY-001, CORE-101 | policy_owner, signing_service · Check negotiated suite, device and recipient at handoff | Offline return downgrades an unavailable signer or revives revoked authority | Preserve history and recovery rights, require authorized reissue for new effect | local-pass · Two disposable issuance epochs. No independent rollover service or channel migration. |
| CMP-MIGRATION-001 | CORE-12, CORE-26, CORE-84, MIG-001, MOD-001, CORE-101 | writer, status_authority · Gate activation on reconciled positions and supported terms | Stale restored replica authorizes a new effect with a gap | Keep old terms, expose uncertainty, catch up authoritative history before activation | local-pass · One local writer across checkpoints. The trusted reconciler authenticates provider decisions. No independent lease service or fleet cutover. |
| CMP-GATEWAY-001 | CORE-01, CORE-04, CORE-73, CORE-101 | principal, gateway · Recheck pinned origin and genesis before signing and preserve lookup handle before send | Changing endpoint inherits an old approval or losing a reply loses the only recovery handle | Reject mismatched authority, retain read handle and obtain fresh scoped approval | local-pass · Synthetic direct origin and local persistence checks only. Proxied funding requires independently trusted external listener metadata. |
| CMP-OPENSTAY-001 | CORE-09, CLS-018, CORE-101 | local_fixture_operator · Commit the local decision and refusal history before display | Uncertain command or lost delivery releases funds or authorizes replacement | Retain the journal, use status and close before confirming a new stay | local-pass · Local test credits under a nondecreasing clock. A restored wall clock can reopen expiry. No Compose settlement adapter. |
| CMP-RECONCILE-001 | CORE-04, CORE-09, CORE-101 | agent_node, original_order_owner · Poll only the original account and operation at recovery | A missing submission silently reissues payment or quote acceptance | Keep exposure pending and resolve original delivery or seek assistance | local-pass · Existing PoC agent tests only. No cross-provider replacement. |
| CMP-RACE-001 | CORE-09, CLS-018, CORE-101 | payment_owner, order_owner, inventory_owner, broker · Deliver owner decision separately from the generation claim and require a new dispatch decision | A free substitute uses missing evidence or a replay posts twice | Restore the channel, replay the same evidence and inspect the committed generation | local-pass · Fresh adapter processes and separate SQLite files under one operator. No independent services. |
| CMP-TENANT-001 | CORE-01, CORE-02, CORE-03, CORE-101 | memory_authority, account_operator · Bind an empty file once under the writer lock and require an independent account checkpoint for legacy adoption | A restored journal presents another account's revisions as current | Keep the original journal intact, recover the owner and trusted digest and recheck the signed decision context | local-pass · Local trusted storage and operator checkpoint only. No defense against an administrator replacing the complete file. |
| CMP-LOCAL-001 | CORE-07, CORE-09, CORE-101 | principal, provider · Serialize the first verified final results with the budget and retain contradictory outcomes under review | A second authentic decision contradicts rejection but the budget stays free | Count the original exposure and preserve both records for supervised review | local-pass · In-memory accounting only. No durable inbox, restart guarantee, independent owner closure or automatic replacement. |

## Candidate change review

The [change ledger](changed.json) includes additions, edits and deletions. All candidate changes trigger review of the whole supported set. Grouped entries are review assignments, not endorsements.

* sdk has 39 changed paths among 61 tracked candidate inputs.
* poc has 26 changed paths among 966 tracked candidate inputs.

## Source leads without a direct code link

These candidates require human classification. Even linked files can contain unreviewed handoffs.

* `poc:apps/nomad_client/nomad_client/__main__.py` · disclosure
* `poc:apps/nomad_client/nomad_client/app.py` · accounting, authority, disclosure, external, identity, persistence, recovery
* `poc:apps/nomad_client/nomad_client/fixture_port.py` · accounting, authority, disclosure, external, identity, persistence, recovery
* `poc:apps/nomad_client/nomad_client/formatting.py` · persistence
* `poc:apps/nomad_client/nomad_client/port.py` · accounting, authority, disclosure, external, identity, recovery
* `poc:apps/nomad_client/nomad_client/sdk_port.py` · accounting, authority, disclosure, external, identity, persistence, recovery
* `poc:apps/nomad_client/nomad_client/sdk_translate.py` · accounting, authority, identity, persistence
* `poc:apps/nomad_client/nomad_client/security.py` · authority, external, identity
* `poc:apps/openstay_host/openstay_host/__main__.py` · disclosure
* `poc:apps/openstay_host/openstay_host/app.py` · accounting, authority, disclosure, external, identity, persistence, recovery
* `poc:apps/openstay_host/openstay_host/fixture.py` · accounting, authority, external, persistence, recovery
* `poc:apps/openstay_host/openstay_host/ids.py` · identity
* `poc:apps/openstay_host/openstay_host/inbox.py` · accounting, disclosure, identity, persistence
* `poc:apps/openstay_host/openstay_host/models.py` · accounting
* `poc:apps/openstay_host/openstay_host/modules.py` · accounting, authority, disclosure, persistence
* `poc:apps/openstay_host/openstay_host/ports.py` · accounting, authority, external, recovery
* `poc:apps/openstay_host/openstay_host/sdk_adapter.py` · accounting, authority, disclosure, external, identity, persistence, recovery
* `poc:apps/openstay_host/openstay_host/sdk_translation.py` · accounting
* `poc:apps/turnover_oracle/turnover_oracle/app.py` · authority, disclosure, external, recovery
* `poc:apps/turnover_oracle/turnover_oracle/config.py` · disclosure
* `poc:apps/turnover_oracle/turnover_oracle/fixtures.py` · accounting, external, identity, persistence, recovery
* `poc:apps/turnover_oracle/turnover_oracle/formatting.py` · disclosure, persistence
* `poc:apps/turnover_oracle/turnover_oracle/handler.py` · disclosure, external, identity, persistence
* `poc:apps/turnover_oracle/turnover_oracle/models.py` · identity
* `poc:apps/turnover_oracle/turnover_oracle/port.py` · accounting, external, identity, recovery
* `poc:apps/turnover_oracle/turnover_oracle/predicate.py` · disclosure, identity
* `poc:apps/turnover_oracle/turnover_oracle/sdk_port.py` · accounting, authority, disclosure, external, identity, persistence, recovery
* `poc:apps/wwaaa_client/wwaaa_client/app.py` · disclosure, external, persistence, recovery
* `poc:apps/wwaaa_client/wwaaa_client/context.py` · persistence
* `poc:apps/wwaaa_client/wwaaa_client/fixture.py` · accounting, authority, disclosure, external, identity, persistence, recovery
* `poc:apps/wwaaa_client/wwaaa_client/port.py` · accounting, authority, external, identity, recovery
* `poc:apps/wwaaa_client/wwaaa_client/proposer/hidden_text.py` · disclosure
* `poc:apps/wwaaa_client/wwaaa_client/proposer/live.py` · identity
* `poc:apps/wwaaa_client/wwaaa_client/proposer/scripted.py` · disclosure
* `poc:apps/wwaaa_client/wwaaa_client/sdk_port.py` · accounting, authority, disclosure, external, identity, persistence, recovery
* `poc:apps/wwaaa_client/wwaaa_client/settings.py` · disclosure
* `poc:apps/wwaaa_client/wwaaa_client/web/account.py` · accounting, authority, disclosure, external, identity
* `poc:apps/wwaaa_client/wwaaa_client/web/browse.py` · disclosure, external, identity, persistence
* `poc:apps/wwaaa_client/wwaaa_client/web/flow.py` · disclosure, external, persistence
* `poc:apps/wwaaa_client/wwaaa_client/web/guards.py` · identity
* `poc:apps/wwaaa_client/wwaaa_client/web/journey.py` · accounting, disclosure, external, identity, persistence, recovery
* `poc:apps/wwaaa_client/wwaaa_client/web/render.py` · disclosure, persistence
* `poc:deploy/base/selftest_oqs.py` · authority, disclosure, identity, persistence
* `poc:deploy/edge/profiles.py` · disclosure, persistence
* `poc:deploy/edge/relay.py` · disclosure, persistence, recovery
* `poc:deploy/images/build.py` · disclosure, persistence
* `poc:deploy/smoke/topo_smoke.py` · disclosure, external, identity, persistence
* `poc:deploy/stub/probe.py` · disclosure, external, identity, persistence, recovery
* `poc:deploy/stub/stub.py` · disclosure, external, identity, persistence, recovery
* `poc:deploy/vol-init/volinit.py` · disclosure, persistence
* `poc:protocol/wwaa_core/broker/_pending_contract.py` · authority, external, identity
* `poc:protocol/wwaa_core/broker/budget.py` · accounting, external, identity
* `poc:protocol/wwaa_core/broker/effects.py` · authority, persistence
* `poc:protocol/wwaa_core/broker/stateless.py` · authority, external, identity, persistence
* `poc:protocol/wwaa_core/canonical.py` · disclosure, identity
* `poc:protocol/wwaa_core/crypto_pq/public.py` · authority, identity
* `poc:protocol/wwaa_core/crypto_pq/sealed.py` · identity, persistence
* `poc:protocol/wwaa_core/crypto_pq/secret.py` · disclosure, identity
* `poc:protocol/wwaa_core/crypto_pq/selftest.py` · authority, disclosure, identity, persistence
* `poc:protocol/wwaa_core/demurrage_q64.py` · external
* `poc:protocol/wwaa_core/dst.py` · persistence
* `poc:protocol/wwaa_core/mandates/_pending_contract.py` · external
* `poc:protocol/wwaa_core/mandates/builder.py` · authority, identity, persistence
* `poc:protocol/wwaa_core/mandates/models.py` · identity
* `poc:protocol/wwaa_core/mandates/verify.py` · authority, identity, persistence
* `poc:protocol/wwaa_core/merkle.py` · authority, persistence
* `poc:protocol/wwaa_core/spine/_crypto.py` · authority, identity
* `poc:protocol/wwaa_core/spine/model.py` · external
* `poc:protocol/wwaa_core/spine_bom/manifest.py` · authority, persistence
* `poc:protocol/wwaa_core/types/auth.py` · authority
* `poc:protocol/wwaa_core/types/bundle.py` · disclosure
* `poc:protocol/wwaa_core/types/commerce.py` · authority, persistence
* `poc:protocol/wwaa_core/types/export.py` · persistence
* `poc:protocol/wwaa_core/types/ledger.py` · identity, persistence
* `poc:protocol/wwaa_core/types/model.py` · persistence
* `poc:protocol/wwaa_core/types/signing.py` · authority, identity, persistence
* `poc:protocol/wwaa_core/types/spine.py` · persistence
* `poc:protocol/wwaa_core/vouch/bond.py` · external, identity
* `poc:protocol/wwaa_core/vouch/dispute.py` · external
* `poc:protocol/wwaa_core/vouch/holds.py` · accounting, external, identity
* `poc:protocol/wwaa_core/vouch/royalty.py` · external, persistence
* `poc:protocol/wwaa_core/wwap/cosign.py` · authority, identity, persistence
* `poc:protocol/wwaa_core/wwap/messages.py` · accounting, identity
* `poc:protocol/wwaa_core/wwap/operation.py` · authority, recovery
* `poc:protocol/wwaa_core/wwap/sealed_delivery.py` · authority, identity, persistence
* `poc:protocol/wwaa_ledger/apply.py` · external, persistence, recovery
* `poc:protocol/wwaa_ledger/checkpoint.py` · authority, persistence
* `poc:protocol/wwaa_ledger/evidence.py` · authority, identity
* `poc:protocol/wwaa_ledger/handlers/bond.py` · accounting, authority, disclosure, external, identity, persistence
* `poc:protocol/wwaa_ledger/handlers/books.py` · accounting, external, persistence
* `poc:protocol/wwaa_ledger/handlers/clock.py` · accounting
* `poc:protocol/wwaa_ledger/handlers/context.py` · persistence
* `poc:protocol/wwaa_ledger/handlers/decision.py` · authority, persistence
* `poc:protocol/wwaa_ledger/handlers/hold.py` · accounting, authority, disclosure, external, identity, persistence
* `poc:protocol/wwaa_ledger/handlers/issue.py` · external
* `poc:protocol/wwaa_ledger/handlers/policy.py` · accounting, authority, identity, persistence
* `poc:protocol/wwaa_ledger/handlers/supplements.py` · accounting, authority, disclosure, external, persistence
* `poc:protocol/wwaa_ledger/handlers/sweep.py` · authority, disclosure, external, persistence
* `poc:protocol/wwaa_ledger/journal.py` · accounting, authority, disclosure, external, identity, persistence, recovery
* `poc:protocol/wwaa_ledger/quorum.py` · authority, identity, persistence
* `poc:protocol/wwaa_ledger/state.py` · accounting, disclosure
* `poc:protocol/wwaa_ledger/txtypes.py` · external, recovery
* `poc:protocol/wwaa_services/agent_node/__main__.py` · disclosure, identity, persistence, recovery
* `poc:protocol/wwaa_services/agent_node/api_contract.py` · accounting, authority, disclosure, external, identity, persistence, recovery
* `poc:protocol/wwaa_services/agent_node/app.py` · authority, disclosure, external, persistence
* `poc:protocol/wwaa_services/agent_node/backends/api_backend.py` · accounting, authority, disclosure, external, identity, recovery
* `poc:protocol/wwaa_services/agent_node/backends/border_backend.py` · external
* `poc:protocol/wwaa_services/agent_node/backends/hooks_backend.py` · authority, disclosure
* `poc:protocol/wwaa_services/agent_node/backends/mesh_backend.py` · authority, disclosure, external
* `poc:protocol/wwaa_services/agent_node/border_contract.py` · disclosure, external, persistence, recovery
* `poc:protocol/wwaa_services/agent_node/close_service.py` · external
* `poc:protocol/wwaa_services/agent_node/config.py` · disclosure, external, persistence
* `poc:protocol/wwaa_services/agent_node/hooks_contract.py` · authority, disclosure, external, identity, persistence, recovery
* `poc:protocol/wwaa_services/agent_node/mesh_contract.py` · authority, disclosure, external, identity, persistence, recovery
* `poc:protocol/wwaa_services/agent_node/runtime/approvals.py` · authority, external, identity, persistence
* `poc:protocol/wwaa_services/agent_node/runtime/bundle_checks.py` · authority, external, identity, persistence
* `poc:protocol/wwaa_services/agent_node/runtime/display.py` · disclosure
* `poc:protocol/wwaa_services/agent_node/runtime/disputes.py` · accounting
* `poc:protocol/wwaa_services/agent_node/runtime/engine.py` · accounting, authority, disclosure, external, identity, persistence, recovery
* `poc:protocol/wwaa_services/agent_node/runtime/memory.py` · authority, disclosure, external, identity, persistence
* `poc:protocol/wwaa_services/agent_node/runtime/rights.py` · authority, disclosure, persistence
* `poc:protocol/wwaa_services/agent_node/runtime/sealed.py` · accounting, authority, disclosure, external, identity, persistence
* `poc:protocol/wwaa_services/agent_node/runtime/transfer.py` · accounting, authority, external, identity, persistence, recovery
* `poc:protocol/wwaa_services/agent_node/store/db.py` · accounting, authority, disclosure, identity, persistence, recovery
* `poc:protocol/wwaa_services/bootstrap/__main__.py` · disclosure, external, persistence, recovery
* `poc:protocol/wwaa_services/bootstrap/genesis.py` · accounting, authority, disclosure, external, identity, persistence
* `poc:protocol/wwaa_services/bootstrap/pub_reader.py` · disclosure, identity, persistence, recovery
* `poc:protocol/wwaa_services/bootstrap/seed.py` · accounting, disclosure, external, identity, persistence
* `poc:protocol/wwaa_services/cold_device/__main__.py` · identity
* `poc:protocol/wwaa_services/cold_device/client.py` · authority, external, identity, persistence
* `poc:protocol/wwaa_services/cold_device/daemon/keystore.py` · authority, disclosure, identity, persistence
* `poc:protocol/wwaa_services/cold_device/daemon/server.py` · authority, disclosure, external, identity, persistence, recovery
* `poc:protocol/wwaa_services/cold_device/protocol.py` · authority
* `poc:protocol/wwaa_services/drills/__main__.py` · authority, external
* `poc:protocol/wwaa_services/drills/checks.py` · accounting, authority, external, identity, persistence
* `poc:protocol/wwaa_services/drills/control_pair.py` · accounting, external, identity
* `poc:protocol/wwaa_services/drills/decisions.py` · accounting, authority, disclosure, external, identity, persistence, recovery
* `poc:protocol/wwaa_services/inspector/__main__.py` · disclosure, identity, recovery
* `poc:protocol/wwaa_services/inspector/anchors.py` · identity
* `poc:protocol/wwaa_services/inspector/app.py` · accounting, authority, disclosure, identity, persistence
* `poc:protocol/wwaa_services/inspector/config.py` · external
* `poc:protocol/wwaa_services/inspector/journal.py` · accounting, identity, persistence
* `poc:protocol/wwaa_services/inspector/readers.py` · authority, disclosure, identity, persistence
* `poc:protocol/wwaa_services/inspector/security.py` · disclosure
* `poc:protocol/wwaa_services/inspector/verification.py` · authority, identity, persistence
* `poc:protocol/wwaa_services/isolated_signer/__main__.py` · disclosure, identity
* `poc:protocol/wwaa_services/isolated_signer/client.py` · authority, external, identity, persistence
* `poc:protocol/wwaa_services/isolated_signer/daemon/audit.py` · authority, disclosure, persistence, recovery
* `poc:protocol/wwaa_services/isolated_signer/daemon/keystore.py` · authority, disclosure, identity, persistence, recovery
* `poc:protocol/wwaa_services/isolated_signer/daemon/recheck.py` · authority, external, identity, persistence
* `poc:protocol/wwaa_services/isolated_signer/daemon/server.py` · authority, disclosure, external, identity, persistence, recovery
* `poc:protocol/wwaa_services/isolated_signer/protocol.py` · authority
* `poc:protocol/wwaa_services/ledger_node/__main__.py` · persistence, recovery
* `poc:protocol/wwaa_services/ledger_node/config.py` · disclosure, external, persistence
* `poc:protocol/wwaa_services/ledger_node/contract.py` · accounting, authority, disclosure, external, identity, persistence, recovery
* `poc:protocol/wwaa_services/ledger_node/core.py` · accounting, external, identity, persistence, recovery
* `poc:protocol/wwaa_services/ledger_node/sequencer/service.py` · accounting, authority, disclosure, external, identity, persistence, recovery
* `poc:protocol/wwaa_services/ledger_node/sequencer/store.py` · accounting, authority, disclosure, identity, persistence, recovery
* `poc:protocol/wwaa_services/ledger_node/validator/keystore.py` · authority, disclosure, identity, persistence, recovery
* `poc:protocol/wwaa_services/ledger_node/validator/service.py` · authority, disclosure, external, identity, persistence, recovery
* `poc:protocol/wwaa_services/ledger_node/validator/store.py` · identity, persistence, recovery
* `poc:protocol/wwaa_services/owner_console/__main__.py` · disclosure, recovery
* `poc:protocol/wwaa_services/owner_console/app.py` · authority, disclosure, external, identity, persistence
* `poc:protocol/wwaa_services/owner_console/audit.py` · authority, disclosure, persistence, recovery
* `poc:protocol/wwaa_services/owner_console/cards.py` · authority, disclosure, identity, persistence
* `poc:protocol/wwaa_services/owner_console/config.py` · disclosure, external
* `poc:protocol/wwaa_services/owner_console/directory.py` · identity, persistence
* `poc:protocol/wwaa_services/owner_console/security.py` · authority, disclosure, external, persistence
* `poc:protocol/wwaa_services/owner_console/service.py` · authority, disclosure, external, identity, persistence, recovery
* `poc:protocol/wwaa_services/watchtower/__init__.py` · authority
* `poc:protocol/wwaa_services/watchtower/__main__.py` · authority, disclosure, identity
* `poc:protocol/wwaa_verify2/__main__.py` · authority, disclosure, external
* `poc:protocol/wwaa_verify2/bundle.py` · authority, identity, persistence
* `poc:protocol/wwaa_verify2/checkpoints.py` · authority, identity
* `poc:protocol/wwaa_verify2/digest.py` · persistence
* `poc:protocol/wwaa_verify2/jcs.py` · authority, disclosure, identity, persistence
* `poc:protocol/wwaa_verify2/merkle.py` · authority, external, persistence
* `poc:protocol/wwaa_verify2/report.py` · disclosure, external
* `poc:protocol/wwaa_verify2/slhdsa.py` · authority, identity, persistence
* `poc:protocol/wwaa_verify2/wire.py` · disclosure, identity
* `poc:scenarios/control/app.py` · authority, disclosure, external, identity
* `poc:scenarios/control/config.py` · external
* `poc:scenarios/control/fixture_port.py` · persistence
* `poc:scenarios/control/http_port.py` · disclosure, external, identity, persistence, recovery
* `poc:scenarios/control/security.py` · authority, external
* `poc:scenarios/narrative/_html.py` · persistence, recovery
* `poc:scenarios/narrative/act1.py` · disclosure, persistence
* `poc:scenarios/narrative/approval.py` · external
* `poc:scenarios/narrative/browser.py` · external, identity, persistence, recovery
* `poc:scenarios/narrative/later.py` · disclosure, external, persistence
* `poc:scenarios/narrative/runner.py` · authority, disclosure, external, persistence, recovery
* `poc:sdk/wwaa_app_sdk/__init__.py` · disclosure
* `poc:sdk/wwaa_app_sdk/api.py` · accounting, authority, disclosure, external, identity, recovery
* `poc:sdk/wwaa_app_sdk/client.py` · accounting, authority, disclosure, external, identity, persistence, recovery
* `poc:sdk/wwaa_app_sdk/models.py` · persistence
* `poc:tools/act1_audit.py` · authority, disclosure
* `poc:tools/ast_lint.py` · authority, disclosure, identity, persistence
* `poc:tools/bench_pq.py` · authority, disclosure, external, identity, persistence, recovery
* `poc:tools/boundary_stack.py` · disclosure, external
* `poc:tools/boundary_static.py` · authority, disclosure, persistence
* `poc:tools/checkout_demo.py` · disclosure, external, identity, persistence
* `poc:tools/demo_stack.py` · disclosure, persistence
* `poc:tools/docs_check.py` · disclosure, identity, persistence
* `poc:tools/doctor.py` · disclosure, persistence, recovery
* `poc:tools/gen_compose.py` · disclosure, external, identity, persistence
* `poc:tools/gen_schemas.py` · disclosure, persistence
* `poc:tools/gen_sdk.py` · disclosure, persistence
* `poc:tools/gen_service_openapi.py` · disclosure, persistence
* `poc:tools/golden_numbers.py` · persistence
* `poc:tools/image_check.py` · authority, disclosure, persistence
* `poc:tools/live_acceptance.py` · disclosure, identity, persistence, recovery
* `poc:tools/make_locks.py` · disclosure, persistence
* `poc:tools/manifest_check.py` · disclosure, external, identity, persistence
* `poc:tools/plane_map.py` · disclosure, persistence
* `poc:tools/stack_probe/access.py` · authority, disclosure, persistence
* `poc:tools/stack_probe/amounts.py` · external, persistence
* `poc:tools/stack_probe/contracts.py` · authority, persistence
* `poc:tools/stack_probe/core.py` · disclosure, external, identity, persistence
* `poc:tools/stack_probe/hooks.py` · authority, external, persistence, recovery
* `poc:tools/stack_probe/html.py` · persistence, recovery
* `poc:tools/stack_probe/listeners.py` · authority, external, persistence
* `poc:tools/stack_probe/network.py` · external, persistence
* `poc:tools/stack_probe/pages.py` · authority, disclosure, external, persistence, recovery
* `poc:tools/stack_probe/registry.py` · persistence
* `poc:tools/stack_probe/signer.py` · disclosure, identity, persistence
* `poc:tools/stack_probe/topology.py` · disclosure, external, persistence
* `poc:tools/story_audit.py` · authority, disclosure
* `poc:tools/strings_check.py` · disclosure, persistence
* `poc:tools/t17_demo.py` · disclosure, external, persistence
* `poc:tools/test_all.py` · disclosure, external, persistence
* `poc:tools/tier_measure.py` · disclosure, persistence
* `poc:tools/tier_plan.py` · disclosure, identity, persistence
* `poc:tools/tier_pytest.py` · persistence
* `poc:tools/vectors.py` · disclosure, identity, persistence
* `poc:tools/vocab_lint.py` · disclosure, persistence
* `poc:tools/wp_check.py` · disclosure, persistence
* `sdk:audit_targets/flawed_ack_broker.py` · external
* `sdk:register_0_client/crypto_envelope.py` · authority, identity, persistence
* `sdk:register_0_client/salon_client.py` · accounting, authority, disclosure, external, identity, persistence
* `sdk:register_0_client/tui_salon.py` · disclosure, persistence
* `sdk:wwaa_client/observation_journal.py` · disclosure, persistence, recovery
* `sdk:wwaa_client/observatory.py` · disclosure, persistence
* `sdk:wwaa_client/spec_help.py` · disclosure
* `sdk:wwaa_core/canonical.py` · disclosure
* `sdk:wwaa_core/crypto.py` · authority, disclosure, identity
* `sdk:wwaa_core/liquidity.py` · identity, persistence
* `sdk:wwaa_core/liquidity_book.py` · accounting, disclosure, persistence, recovery
* `sdk:wwaa_core/liquidity_sales.py` · identity, persistence
* `sdk:wwaa_core/signer_client.py` · authority, disclosure, external, identity, persistence
* `sdk:wwaa_core/signer_daemon.py` · authority, disclosure, external, identity, persistence, recovery
* `sdk:wwaa_core/spec_guide.py` · disclosure
* `sdk:wwaa_core/spine.py` · authority, disclosure, persistence
* `sdk:wwaa_core/wwap_wire.py` · disclosure, external

## Unresolved direct links

These baseline identifiers have no explicit challenge in the register.

* ATT-002, ATT-003, ATT-004, ATT-005, ATT-006, ATT-007, ATT-008, ATT-009, ATT-010, ATT-011, ATT-012, ATT-013, ATT-014, ATT-015, ATT-016, ATT-017, ATT-018, ATT-019, ATT-020, ATT-021, ATT-022, ATT-023, ATT-024
* BDR-002, BDR-003, BDR-004, BDR-005, BDR-006, BDR-007, BDR-008, BDR-009, BDR-010, BDR-011, BDR-012, BDR-013, BDR-014, BDR-015, BDR-016, BDR-017, BDR-018, BDR-019, BDR-020, BDR-021, BDR-022, BDR-023, BDR-024
* BND-002, BND-003, BND-004, BND-005, BND-006, BND-007, BND-008, BND-009, BND-010, BND-011, BND-012, BND-013, BND-014, BND-015, BND-016, BND-017, BND-018, BND-019, BND-020, BND-021, BND-022, BND-023, BND-024
* CARE-002, CARE-003, CARE-004, CARE-005, CARE-006, CARE-007, CARE-008, CARE-009, CARE-010, CARE-011, CARE-012, CARE-013, CARE-014, CARE-015, CARE-016, CARE-017, CARE-018, CARE-019, CARE-020, CARE-021, CARE-022, CARE-023, CARE-024, CARE-025, CARE-026
* CHN-002, CHN-003, CHN-004, CHN-005, CHN-006, CHN-007, CHN-008, CHN-009, CHN-010, CHN-011, CHN-012, CHN-013, CHN-014, CHN-015, CHN-016, CHN-017, CHN-018, CHN-019, CHN-020
* CLI-002, CLI-003, CLI-004, CLI-005, CLI-006, CLI-007, CLI-008, CLI-009, CLI-010, CLI-011, CLI-012, CLI-013, CLI-014, CLI-015, CLI-016, CLI-017, CLI-018, CLI-019, CLI-020, CLI-021, CLI-022, CLI-023, CLI-024
* CLR-002, CLR-003, CLR-004, CLR-005, CLR-006, CLR-007, CLR-008, CLR-009, CLR-010, CLR-011, CLR-012, CLR-013, CLR-014, CLR-015, CLR-016, CLR-017, CLR-018
* CLS-001, CLS-002, CLS-003, CLS-004, CLS-005, CLS-006, CLS-007, CLS-008, CLS-009, CLS-010, CLS-011, CLS-012, CLS-013, CLS-014, CLS-015, CLS-016, CLS-017, CLS-019, CLS-020, CLS-021, CLS-022, CLS-023, CLS-024, CLS-025, CLS-026, CLS-027, CLS-028, CLS-029, CLS-030
* CMS-002, CMS-003, CMS-004, CMS-005, CMS-006, CMS-007, CMS-008, CMS-009, CMS-010, CMS-011, CMS-012, CMS-013, CMS-014, CMS-015, CMS-016, CMS-017, CMS-018, CMS-019, CMS-020
* COM-001, COM-002, COM-003, COM-004, COM-005, COM-006, COM-007, COM-008, COM-009, COM-010, COM-011, COM-012, COM-013, COM-014, COM-015, COM-016, COM-017, COM-018, COM-019, COM-020, COM-021
* CORE-05, CORE-06, CORE-08, CORE-10, CORE-13, CORE-14, CORE-15, CORE-16, CORE-17, CORE-18, CORE-21, CORE-22, CORE-31, CORE-32, CORE-33, CORE-35, CORE-36, CORE-37, CORE-38, CORE-39, CORE-40, CORE-41, CORE-42, CORE-43, CORE-44, CORE-52, CORE-56, CORE-58, CORE-59, CORE-63, CORE-65, CORE-67, CORE-68, CORE-69, CORE-70, CORE-75, CORE-76, CORE-77, CORE-78, CORE-79, CORE-80, CORE-81, CORE-82, CORE-87, CORE-90, CORE-91, CORE-93
* CRY-002, CRY-003, CRY-004, CRY-005, CRY-006, CRY-007, CRY-008, CRY-009, CRY-010, CRY-011, CRY-012, CRY-013, CRY-014, CRY-015, CRY-016, CRY-017, CRY-018, CRY-019, CRY-020, CRY-021, CRY-022, CRY-023, CRY-024, CRY-025, CRY-026, CRY-027, CRY-028, CRY-029, CRY-030, CRY-031, CRY-032, CRY-033, CRY-034, CRY-035, CRY-036, CRY-037, CRY-038, CRY-039, CRY-040
* DSP-002, DSP-003, DSP-004, DSP-005, DSP-006, DSP-007, DSP-008, DSP-009, DSP-010, DSP-011, DSP-012, DSP-013, DSP-014, DSP-015, DSP-016, DSP-017, DSP-018
* ECO-002, ECO-003, ECO-004, ECO-005, ECO-006, ECO-007, ECO-008, ECO-009, ECO-010, ECO-011, ECO-012, ECO-013, ECO-014, ECO-015, ECO-016, ECO-017, ECO-018, ECO-019, ECO-020, ECO-021, ECO-022, ECO-023, ECO-024, ECO-025, ECO-026, ECO-027, ECO-028, ECO-029, ECO-030
* ELG-002, ELG-003, ELG-004, ELG-005, ELG-006, ELG-007, ELG-008, ELG-009, ELG-010, ELG-011, ELG-012, ELG-013, ELG-014, ELG-015, ELG-016, ELG-017, ELG-018, ELG-019, ELG-020, ELG-021, ELG-022, ELG-023, ELG-024
* ENCL-002, ENCL-003, ENCL-004, ENCL-005, ENCL-006, ENCL-007, ENCL-008, ENCL-009, ENCL-010, ENCL-011, ENCL-012, ENCL-013, ENCL-014, ENCL-015, ENCL-016, ENCL-017, ENCL-018, ENCL-019, ENCL-020, ENCL-021, ENCL-022, ENCL-023, ENCL-024
* EXP-002, EXP-003, EXP-004, EXP-005, EXP-006, EXP-007, EXP-008, EXP-009, EXP-010, EXP-011, EXP-012, EXP-013, EXP-014, EXP-015, EXP-016, EXP-017, EXP-018, EXP-019, EXP-020, EXP-021, EXP-022, EXP-023, EXP-024, EXP-025, EXP-026
* FEV-002, FEV-003, FEV-004, FEV-005, FEV-006, FEV-007, FEV-008, FEV-009, FEV-010, FEV-011, FEV-012, FEV-013, FEV-014, FEV-015, FEV-016, FEV-017, FEV-018, FEV-019, FEV-020, FEV-021, FEV-022, FEV-023, FEV-024
* FLW-002, FLW-003, FLW-004, FLW-005, FLW-006, FLW-007, FLW-008, FLW-009, FLW-010, FLW-011, FLW-012, FLW-013, FLW-014, FLW-015, FLW-016, FLW-017, FLW-018, FLW-019, FLW-020, FLW-021, FLW-022, FLW-023, FLW-024, FLW-025, FLW-026, FLW-027, FLW-028
* FRK-002, FRK-003, FRK-004, FRK-005, FRK-006, FRK-007, FRK-008, FRK-009, FRK-010, FRK-011, FRK-012, FRK-013, FRK-014, FRK-015, FRK-016, FRK-017, FRK-018, FRK-019, FRK-020, FRK-021, FRK-022, FRK-023, FRK-024, FRK-025, FRK-026, FRK-027, FRK-028
* HCE-002, HCE-003, HCE-004, HCE-005, HCE-006, HCE-007, HCE-008, HCE-009, HCE-010, HCE-011, HCE-012, HCE-013, HCE-014, HCE-015, HCE-016, HCE-017, HCE-018, HCE-019, HCE-020, HCE-021, HCE-022, HCE-023, HCE-024
* HLD-002, HLD-003, HLD-004, HLD-005, HLD-006, HLD-007, HLD-008, HLD-009, HLD-010, HLD-011, HLD-012, HLD-013, HLD-014, HLD-015, HLD-016, HLD-017, HLD-018, HLD-019, HLD-020, HLD-021, HLD-022, HLD-023, HLD-024, HLD-025, HLD-026, HLD-027, HLD-028
* IBC-002, IBC-003, IBC-004, IBC-005, IBC-006, IBC-007, IBC-008, IBC-009, IBC-010, IBC-011, IBC-012, IBC-013, IBC-014, IBC-015, IBC-016, IBC-017, IBC-018, IBC-019, IBC-020, IBC-021, IBC-022, IBC-023, IBC-024, IBC-025, IBC-026, IBC-027, IBC-028
* IDX-002, IDX-003, IDX-004, IDX-005, IDX-006, IDX-007, IDX-008, IDX-009, IDX-010, IDX-011, IDX-012, IDX-013, IDX-014, IDX-015, IDX-016, IDX-017, IDX-018, IDX-019, IDX-020, IDX-021, IDX-022, IDX-023, IDX-024
* LAB-002, LAB-003, LAB-004, LAB-005, LAB-006, LAB-007, LAB-008, LAB-009, LAB-010, LAB-011, LAB-012, LAB-013, LAB-014, LAB-015, LAB-016, LAB-017, LAB-018, LAB-019, LAB-020, LAB-021, LAB-022, LAB-023, LAB-024
* LOG-002, LOG-003, LOG-004, LOG-005, LOG-006, LOG-007, LOG-008
* MIG-002, MIG-003, MIG-004, MIG-005, MIG-006, MIG-007, MIG-008, MIG-009, MIG-010, MIG-011, MIG-012
* MOD-002, MOD-003, MOD-004, MOD-005, MOD-006, MOD-007, MOD-008, MOD-009, MOD-010, MOD-011, MOD-012, MOD-013, MOD-014, MOD-015, MOD-016, MOD-017, MOD-018, MOD-019, MOD-020, MOD-021, MOD-022, MOD-023, MOD-024
* NET-002, NET-003, NET-004, NET-005, NET-006, NET-007, NET-008, NET-009, NET-010, NET-011, NET-012, NET-013, NET-014, NET-015, NET-016, NET-017, NET-018, NET-019, NET-020, NET-021, NET-022, NET-023, NET-024
* PER-002, PER-003, PER-004, PER-005, PER-006, PER-007, PER-008, PER-009, PER-010, PER-011, PER-012, PER-013, PER-014, PER-015, PER-016, PER-017, PER-018, PER-019, PER-020, PER-021, PER-022, PER-023, PER-024, PER-025, PER-026, PER-027, PER-028, PER-029, PER-030, PER-031, PER-032, PER-033, PER-034, PER-035, PER-036, PER-037, PER-038, PER-039, PER-040, PER-041, PER-042, PER-043, PER-044, PER-045, PER-046, PER-047, PER-048, PER-049, PER-050
* PRV-002, PRV-003, PRV-004, PRV-005, PRV-006, PRV-007, PRV-008, PRV-009, PRV-010, PRV-011, PRV-012, PRV-013, PRV-014, PRV-015, PRV-016, PRV-017, PRV-018, PRV-019, PRV-020, PRV-021, PRV-022, PRV-023, PRV-024
* RCH-001, RCH-002, RCH-003, RCH-004, RCH-005, RCH-006, RCH-007, RCH-008, RCH-009, RCH-010, RCH-011, RCH-012, RCH-013, RCH-014, RCH-015, RCH-016
* RES-002, RES-003, RES-004, RES-005, RES-006, RES-007, RES-008, RES-009, RES-010, RES-011, RES-012, RES-013, RES-014, RES-015, RES-016, RES-017, RES-018
* RGT-002, RGT-003, RGT-004, RGT-005, RGT-006, RGT-007, RGT-008, RGT-009, RGT-010, RGT-011, RGT-012, RGT-013, RGT-014, RGT-015, RGT-016, RGT-017, RGT-018, RGT-019, RGT-020
* RLK-002, RLK-003, RLK-004, RLK-005, RLK-006, RLK-007, RLK-008, RLK-009, RLK-010, RLK-011, RLK-012, RLK-013, RLK-014, RLK-015, RLK-016, RLK-017, RLK-018, RLK-019, RLK-020, RLK-021, RLK-022, RLK-023, RLK-024
* SCA-002, SCA-003, SCA-004, SCA-005, SCA-006, SCA-007, SCA-008, SCA-009, SCA-010, SCA-011, SCA-012, SCA-013, SCA-014, SCA-015, SCA-016, SCA-017, SCA-018
* SIG-002, SIG-003, SIG-004, SIG-005, SIG-006, SIG-007, SIG-008, SIG-009, SIG-010, SIG-011, SIG-012, SIG-013, SIG-014, SIG-015, SIG-016, SIG-017, SIG-018, SIG-019, SIG-020, SIG-021, SIG-022, SIG-023, SIG-024
* SYS-002, SYS-003, SYS-004, SYS-005, SYS-006, SYS-007, SYS-008, SYS-009, SYS-010, SYS-011, SYS-012, SYS-013, SYS-014, SYS-015, SYS-016, SYS-017, SYS-018, SYS-019, SYS-020, SYS-021, SYS-022, SYS-023, SYS-024, SYS-025, SYS-026
* TRU-002, TRU-003, TRU-004, TRU-005, TRU-006, TRU-007, TRU-008, TRU-009, TRU-010, TRU-011, TRU-012, TRU-013, TRU-014, TRU-015, TRU-016, TRU-017, TRU-018, TRU-019, TRU-020, TRU-021, TRU-022, TRU-023, TRU-024
